import errno
import os

import pytest

import statbtrfs
from fakes import (SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_RUNNING, SUBVOL_SHOWS, CommandMap, install_command_map,
                   install_mounts, make_show, make_stats, reply, uuid_for)
from test_second_read import KILLED, REFUSED, SHOW_ABORT_REAL


def _show_map(monkeypatch, shows):
    cm = CommandMap({("btrfs", "filesystem", "show", m): show for m, show in shows.items()})
    return install_command_map(monkeypatch, cm, statbtrfs)


def test_discover_groups_mounts_by_uuid(monkeypatch):
    _show_map(monkeypatch, SUBVOL_SHOWS)
    filesystems = statbtrfs.discover_filesystems(["/home", "/mnt/pool", "/", "/var/log"])
    by_uuid = {fs["uuid"]: fs["mounts"] for fs in filesystems}
    assert by_uuid == {
        uuid_for(1): ["/", "/home", "/var/log"],
        uuid_for(2): ["/mnt/pool"],
    }


def test_discover_orders_filesystems_by_first_mountpoint(monkeypatch):
    _show_map(monkeypatch, SUBVOL_SHOWS)
    filesystems = statbtrfs.discover_filesystems(["/mnt/pool", "/var/log", "/home", "/"])
    assert [fs["mounts"][0] for fs in filesystems] == ["/", "/mnt/pool"]


def test_discover_keeps_unparseable_mounts_separate(monkeypatch):
    _show_map(monkeypatch, {})  # every show returns []
    filesystems = statbtrfs.discover_filesystems(["/x", "/y"])
    assert sorted(fs["mounts"] for fs in filesystems) == [["/x"], ["/y"]]
    assert all(fs["uuid"] is None for fs in filesystems)


def test_discover_no_mounts_finds_nothing(monkeypatch):
    _show_map(monkeypatch, {})
    assert statbtrfs.discover_filesystems([]) == []


def test_select_filesystems_matches_any_mountpoint():
    filesystems = [
        {"uuid": uuid_for(1), "mounts": ["/", "/home", "/var/log"]},
        {"uuid": uuid_for(2), "mounts": ["/mnt/pool"]},
    ]
    assert statbtrfs.select_filesystems(filesystems, []) == filesystems
    assert statbtrfs.select_filesystems(filesystems, ["home"]) == filesystems[:1]
    assert statbtrfs.select_filesystems(filesystems, ["pool", "log"]) == filesystems
    assert statbtrfs.select_filesystems(filesystems, ["nothing"]) == []


@pytest.mark.parametrize("patterns, selected", [
    (["/"], ["/"]),  # up to 0.54 each of them: `-s /` scrubbed every pool
    (["/mnt/pool1"], ["/mnt/pool1"]),
    (["/mnt/pool1/"], ["/mnt/pool1"]),  # as completion writes it; up to 0.54 none
    (["pool1/"], ["/mnt/pool1"]),  # the same of a part of the path
    (["/home"], ["/"]),  # another mount of the same filesystem
    (["pool1"], ["/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),  # no path: a substring, as before
    (["ool1?"], ["/mnt/pool10", "/srv/mnt/pool1-old"]),  # `?` is no slash: not /mnt/pool1, which has nothing after it
    (["ool1[!0]"], ["/srv/mnt/pool1-old"]),
    (["/mnt/*"], ["/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
    (["/mnt"], ["/mnt/pool1", "/mnt/pool10"]),  # a path that is no btrfs mount: what is mounted below it
    (["/mnt/"], ["/mnt/pool1", "/mnt/pool10"]),
    (["/srv/mnt/pool1"], []),  # its folder, nothing mounted there: not its neighbour, which up to 0.54 was scrubbed for it
    (["/srv/mnt/pool1/"], []),
    (["/mnt/pool"], ["/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),  # nothing there: the beginning of names, as ever
    (["/pool1"], ["/mnt/pool1"]),  # a link to a mount point, named as it is: up to 0.54 found as a part of its name
    (["/srv/mnt"], ["/mnt/pool1", "/mnt/pool10"]),  # a link to a folder that holds mounts
    (["/mnt/pool10", "old"], ["/mnt/pool10", "/srv/mnt/pool1-old"]),
    (["*"], ["/", "/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
    ([""], ["/", "/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
], ids=" ".join)
def test_a_pattern_that_is_a_mount_point_selects_its_filesystem_alone(monkeypatch, patterns, selected):
    # What is there beside the mount points, and where a link leads; never what this host has under /mnt. "pool1": the folder
    # statbtrfs runs in can hold one, and a word is no path.
    there = {"/mnt": "/mnt", "/srv/mnt/pool1": "/srv/mnt/pool1", "pool1": "pool1", "/pool1": "/mnt/pool1", "/srv/mnt": "/mnt"}
    monkeypatch.setattr(statbtrfs, "place_named", there.get)
    filesystems = [{"uuid": None, "mounts": mounts} for mounts in
                   (["/", "/home"], ["/mnt/pool1"], ["/mnt/pool10"], ["/srv/mnt/pool1-old"])]
    assert [fs["mounts"][0] for fs in statbtrfs.select_filesystems(filesystems, patterns)] == selected


def test_whether_something_is_there_under_a_path_is_asked_of_the_disk(tmp_path_factory):
    # No fake: the folder a mount that did not come up leaves behind is there, the beginning of several names is not.
    top = tmp_path_factory.mktemp("m")
    (top / "pool1").mkdir()
    (top / "pool3").symlink_to(top / "gone")  # a link with no target is still something there under the name
    filesystems = [{"uuid": None, "mounts": [f"{top}/{name}"]} for name in ("pool10", "pool30")]

    def selected(name):
        chosen = statbtrfs.select_filesystems(filesystems, [f"{top}/{name}"])
        return [fs["mounts"][0].rsplit("/", 1)[1] for fs in chosen]

    assert selected("pool") == ["pool10", "pool30"]
    assert selected("pool1") == selected("pool1/") == []  # up to 0.54 pool10
    assert selected("pool3") == []  # up to 0.54 pool30

    # /data, a link to /mnt/data: the mount's name ends as the link's does, so up to 0.54 its place was found by its name.
    top = os.path.realpath(str(top))
    os.makedirs(f"{top}/mnt{top}/data")
    os.symlink(f"{top}/mnt{top}/data", f"{top}/data")
    filesystems = [{"uuid": None, "mounts": [f"{top}/mnt{top}/{name}"]} for name in ("data", "data2")]
    for pattern in (f"{top}/data", f"{top}/data/"):
        assert statbtrfs.select_filesystems(filesystems, [pattern]) == filesystems[:1]


@pytest.mark.parametrize("error, selected", [
    (errno.ENOENT, ["/srv/closed/pool10"]), (errno.ENOTDIR, ["/srv/closed/pool10"]),
    (errno.EACCES, []),  # mode 700, root's: only root could say that nothing is there, so no neighbour is taken for it
], ids=["ENOENT", "ENOTDIR", "EACCES"])
def test_a_path_this_user_may_not_look_at_is_no_beginning_of_names(monkeypatch, error, selected):
    lstat = os.lstat

    def fails(path, *a, **k):
        if str(path).startswith("/srv/closed/"):
            raise OSError(error, os.strerror(error))
        return lstat(path, *a, **k)
    monkeypatch.setattr(statbtrfs.os, "lstat", fails)
    filesystems = [{"uuid": None, "mounts": ["/srv/closed/pool10"]}]
    assert [fs["mounts"][0] for fs in statbtrfs.select_filesystems(filesystems, ["/srv/closed/pool1"])] == selected
    assert statbtrfs.select_filesystems(filesystems, ["/srv/closed/pool1*"]) == filesystems  # a quoted glob is never a name


def test_the_disk_is_not_asked_about_a_path_that_names_no_btrfs_mount(monkeypatch):
    # A shell's /mnt/* names the mount point of an NFS server that is gone too, and asking about it does not return.
    monkeypatch.setattr(statbtrfs, "place_named", lambda path: pytest.fail("asked about " + path))
    filesystems = [{"uuid": None, "mounts": ["/mnt/pool1"]}]
    assert statbtrfs.select_filesystems(filesystems, ["/mnt/nfs", "/mnt/pool1"]) == filesystems


def test_the_root_selects_nothing_where_it_is_not_btrfs():
    # `-s /` on a host whose root is ext4: up to 0.54 it scrubbed every btrfs pool.
    assert statbtrfs.select_filesystems([{"uuid": None, "mounts": ["/mnt/pool1"]}], ["/"]) == []


# --- a show reply with no filesystem in it at discovery is read again once (0.51) -----------------------------------
# On EL7, btrfs-progs 4.9.1 aborts in some `btrfs filesystem show` while devices are added and removed with no pause
# between; 0.49 and 0.50 then made that mount a filesystem of its own (two rows, two scrubs of one filesystem).

class Replies(CommandMap):
    """CommandMap whose mapping gives each command its replies in turn (the last repeats); the default for any other."""

    def __init__(self, mapping, default=None):
        super().__init__({command: list(replies) for command, replies in mapping.items()}, default)
        self.asked = {}

    def _lookup(self, command):
        key = self._norm(command)
        if key not in self.mapping:
            return reply(self.default)
        n = self.asked[key] = self.asked.get(key, 0) + 1
        replies = self.mapping[key]
        return reply(replies[min(n, len(replies)) - 1])

    def show_batches(self):
        return [[command[-1] for command in commands] for kind, commands in self.calls
                if kind == "cmds" and all(command[-3:-1] == ["filesystem", "show"] for command in commands)]


def _discover(monkeypatch, shows, sudo=False, mounts=("/home", "/mnt/pool", "/", "/var/log")):
    """discover_filesystems() with shows {mount: [reply, ...]} (a mount's replies in turn), as root or behind the
    per-command sudo fallback: ({uuid: mounts}, the batches of shows)."""
    monkeypatch.setattr(statbtrfs, "USE_SUDO", sudo)
    replies = install_command_map(monkeypatch, Replies({("btrfs", "filesystem", "show", m): r for m, r in shows.items()}),
                                  statbtrfs)
    filesystems = statbtrfs.discover_filesystems(list(mounts))
    return {fs["uuid"]: fs["mounts"] for fs in filesystems}, replies.show_batches()


GROUPED = {uuid_for(1): ["/", "/home", "/var/log"], uuid_for(2): ["/mnt/pool"]}
ALL = ["/home", "/mnt/pool", "/", "/var/log"]


def test_a_discovery_with_every_filesystem_in_its_replies_is_one_batch(monkeypatch):
    assert _discover(monkeypatch, {m: [s] for m, s in SUBVOL_SHOWS.items()}) == (GROUPED, [ALL])


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_a_show_abort_at_discovery_is_read_again_and_its_mount_grouped(monkeypatch, sudo):
    # An abort is btrfs's own, with glibc's lines in the reply or, on an EL7 terminal, none: read again as root and behind
    # the per-command sudo fallback alike, the two aborts in one batch.
    shows = {m: [s] for m, s in SUBVOL_SHOWS.items()}
    shows["/home"] = [SHOW_ABORT_REAL, SUBVOL_SHOWS["/home"]]
    shows["/mnt/pool"] = [KILLED, SUBVOL_SHOWS["/mnt/pool"]]
    assert _discover(monkeypatch, shows, sudo) == (GROUPED, [ALL, ["/home", "/mnt/pool"]])


@pytest.mark.parametrize("reply", [[], REFUSED, ["ERROR: not a btrfs filesystem: /home", ""]],
                         ids=["empty", "refused", "btrfs-error"])
def test_run_as_root_any_show_reply_with_no_filesystem_at_discovery_is_read_again(monkeypatch, reply):
    # No sudo to refuse it: the reply is btrfs's, whatever it holds, an empty one too.
    shows = {m: [s] for m, s in SUBVOL_SHOWS.items()}
    shows["/home"] = [reply, SUBVOL_SHOWS["/home"]]
    assert _discover(monkeypatch, shows) == (GROUPED, [ALL, ["/home"]])


@pytest.mark.parametrize("reply", [[], REFUSED, ["ERROR: not a btrfs filesystem: /home", ""]],
                         ids=["empty", "refused", "btrfs-error"])
def test_behind_sudo_a_show_reply_of_sudos_at_discovery_is_not_asked_again(monkeypatch, reply):
    # No filesystem, and btrfs was not killed: such a reply can be sudo's refusal, and each refusal can count as a failed
    # login; btrfs's own "ERROR:" line is btrfs's, but the rule does not match btrfs's error texts. One batch, and the
    # mount on its own, as in 0.50 (for a refused or ERROR reply the poll then says "Could not fetch complete info" for
    # it).
    shows = {m: [s] for m, s in SUBVOL_SHOWS.items()}
    shows["/home"] = [reply, SUBVOL_SHOWS["/home"]]
    by_uuid, batches = _discover(monkeypatch, shows, sudo=True)
    assert (by_uuid, batches) == ({uuid_for(1): ["/", "/var/log"], uuid_for(2): ["/mnt/pool"], None: ["/home"]}, [ALL])


def test_a_show_reply_that_stays_without_its_filesystem_is_read_again_once_only(monkeypatch):
    shows = {m: [s] for m, s in SUBVOL_SHOWS.items()}
    shows["/home"] = [SHOW_ABORT_REAL]
    by_uuid, batches = _discover(monkeypatch, shows)
    assert (by_uuid[None], batches) == (["/home"], [ALL, ["/home"]])


def _main(monkeypatch, capsys, argv, shows, scrubs):
    """main() on /mnt/a, /mnt/b and /mnt/c, three mounts of one filesystem; shows and scrubs: {mount: [reply, ...]} in
    turn. Returns (exit code, table rows, scrubs started, output lines)."""
    install_mounts(monkeypatch, statbtrfs, [f"/dev/sda {m} btrfs rw 0 0" for m in ("/mnt/a", "/mnt/b", "/mnt/c")])
    mapping = {("btrfs", "filesystem", "show", m): r for m, r in shows.items()}
    mapping.update({("btrfs", "scrub", "status", m): r for m, r in scrubs.items()})
    mapping.update({("btrfs", "device", "stats", m): [make_stats("/dev/sda")] for m in ("/mnt/a", "/mnt/b", "/mnt/c")})
    install_command_map(monkeypatch, Replies(mapping), statbtrfs)
    rows, started, clock = [], [], [1_000_000.0]
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs, "start_scrub", lambda mount: started.append(mount) or ("started", ""))
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds))
    monkeypatch.setattr(statbtrfs.time, "time", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    code = statbtrfs.main()
    return code, rows, started, capsys.readouterr().out.splitlines()


SHOW_ONE = make_show(uuid_for(1), "/dev/sda")
# /mnt/b's show aborts at discovery and is whole at every read after.
ABORT_AT_DISCOVERY = {"/mnt/a": [SHOW_ONE], "/mnt/b": [SHOW_ABORT_REAL, SHOW_ONE], "/mnt/c": [SHOW_ONE]}


def test_a_show_abort_at_discovery_leaves_one_row_for_the_filesystem(monkeypatch, capsys):
    code, rows, _started, out = _main(monkeypatch, capsys, [], ABORT_AT_DISCOVERY,
                                      {m: [SCRUB_FINISHED_OK] for m in ("/mnt/a", "/mnt/b", "/mnt/c")})
    assert (code, [row[0] for row in rows]) == (statbtrfs.EXIT_OK, ["/mnt/a, /mnt/b, /mnt/c"]), out


def test_a_show_abort_at_discovery_starts_one_scrub_of_the_filesystem(monkeypatch, capsys):
    # -s -m 1: 0.50 started a second scrub of it, through /mnt/b, once the first had ended.
    scrubs = {m: [SCRUB_NEVER, SCRUB_RUNNING, SCRUB_FINISHED_OK] for m in ("/mnt/a", "/mnt/b", "/mnt/c")}
    code, rows, started, out = _main(monkeypatch, capsys, ["-s", "-m", "1", "-i", "1", "--scrub-command-lockout", "0"],
                                     ABORT_AT_DISCOVERY, scrubs)
    assert (code, started) == (statbtrfs.EXIT_OK, ["/mnt/a"]), out
    assert not any("already running" in line for line in out), out
