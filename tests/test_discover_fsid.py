"""Discovery groups the mounts by the kernel's own fsid (0.52; BTRFS_IOC_FS_INFO, the call `btrfs filesystem show
<mount>` takes its uuid from): no btrfs command for a mount the kernel answers for, so nothing there can abort or be
refused, and `btrfs filesystem show` only for a mount the kernel can't be asked about (it does not open for this user,
or what opens there is not btrfs).

The kernel is faked at the two calls statbtrfs makes (os.open of the mount, the ioctl), with the real kernel_fs_info()
put back where conftest replaces it."""
import errno
import os

import pytest

import statbtrfs
import test_cli  # at collection, so that its copy of the real btrfs_not_found is taken before conftest replaces it
from fakes import (SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_RUNNING, SUBVOL_SHOWS, install_command_map, install_mounts,
                   make_show, make_stats, uuid_for)
from test_filesystems import ALL, GROUPED, Replies
from test_second_read import KILLED, REFUSED, SHOW_ABORT_REAL

real_kernel_fs_info = getattr(statbtrfs, "kernel_fs_info", None)  # conftest replaces it for the other tests
FSIDS = {"/": uuid_for(1), "/home": uuid_for(1), "/var/log": uuid_for(1), "/mnt/pool": uuid_for(2)}


def _kernel(monkeypatch, tmp_path, fsids, closed=(), not_btrfs=()):
    """The kernel answers BTRFS_IOC_FS_INFO with fsids[mount] for each mount of fsids; a mount of closed does not open
    (EACCES, as a mode 700 directory for a user who is not root); one of not_btrfs opens and refuses the ioctl (ENOTTY,
    another filesystem mounted over it). Any other path opens for real."""
    real_open = os.open
    opened = {}

    def fake_open(path, flags, *args, **kwargs):
        if path in closed:
            raise PermissionError(errno.EACCES, os.strerror(errno.EACCES), path)
        if path in fsids or path in not_btrfs:
            fd = real_open(str(tmp_path), flags)
            opened[fd] = path
            return fd
        return real_open(path, flags, *args, **kwargs)

    def ioctl(fd, request, buf):
        assert request == statbtrfs.BTRFS_IOC_FS_INFO and len(buf) == 1024
        if opened[fd] in not_btrfs:
            raise OSError(errno.ENOTTY, os.strerror(errno.ENOTTY))
        buf[8:16] = (1).to_bytes(8, statbtrfs.sys.byteorder)
        buf[16:32] = bytes.fromhex(fsids[opened[fd]].replace("-", ""))

    monkeypatch.setattr(statbtrfs.os, "open", fake_open)
    monkeypatch.setattr(statbtrfs.fcntl, "ioctl", ioctl)
    monkeypatch.setattr(statbtrfs, "kernel_fs_info", real_kernel_fs_info, raising=False)


def _discover(monkeypatch, shows, sudo=False, mounts=ALL):
    monkeypatch.setattr(statbtrfs, "USE_SUDO", sudo)
    replies = install_command_map(monkeypatch, Replies({("btrfs", "filesystem", "show", m): r for m, r in shows.items()}),
                                  statbtrfs)
    filesystems = statbtrfs.discover_filesystems(list(mounts))
    return {fs["uuid"]: fs["mounts"] for fs in filesystems}, replies.show_batches(), replies.calls


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
@pytest.mark.parametrize("reply", [[], SHOW_ABORT_REAL, REFUSED], ids=["empty", "abort", "refused"])
def test_mounts_the_kernel_answers_for_are_grouped_by_its_fsid_and_no_command_is_run(monkeypatch, tmp_path, sudo, reply):
    # Whatever `btrfs filesystem show` would have answered (an abort on EL7 under back-to-back device adds, an empty
    # reply behind the fallback on an EL7 terminal, sudo's refusal): it is not asked.
    _kernel(monkeypatch, tmp_path, FSIDS)
    by_uuid, _batches, calls = _discover(monkeypatch, {m: [reply] for m in ALL}, sudo)
    assert (by_uuid, calls) == (GROUPED, [])


def test_a_mount_the_kernel_cannot_be_asked_about_is_shown_and_grouped_with_the_rest(monkeypatch, tmp_path):
    # /home does not open for this user: its show names the same filesystem as the kernel's fsid of / and /var/log.
    _kernel(monkeypatch, tmp_path, {m: f for m, f in FSIDS.items() if m != "/home"}, closed=["/home"])
    by_uuid, batches, _calls = _discover(monkeypatch, {m: [s] for m, s in SUBVOL_SHOWS.items()}, sudo=True)
    assert (by_uuid, batches) == (GROUPED, [["/home"]])


def test_a_mount_that_opens_but_is_not_btrfs_is_shown_as_before(monkeypatch, tmp_path):
    # Another filesystem mounted over a btrfs mount: the ioctl is refused, show says what it said before.
    _kernel(monkeypatch, tmp_path, {m: f for m, f in FSIDS.items() if m != "/home"}, not_btrfs=["/home"])
    shows = {m: [s] for m, s in SUBVOL_SHOWS.items()}
    shows["/home"] = [["ERROR: not a btrfs filesystem: /home"]]
    by_uuid, batches, _calls = _discover(monkeypatch, shows)
    assert by_uuid == {uuid_for(1): ["/", "/var/log"], uuid_for(2): ["/mnt/pool"], None: ["/home"]}
    assert batches == [["/home"], ["/home"]]  # as root, read again once, as 0.51 reads it


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_the_show_of_a_mount_that_does_not_open_is_read_again_once_as_in_0_51(monkeypatch, tmp_path, sudo):
    # Two mounts do not open (neither the first in the list); only the show that aborted is read again.
    closed = ["/mnt/pool", "/var/log"]
    _kernel(monkeypatch, tmp_path, {m: f for m, f in FSIDS.items() if m not in closed}, closed=closed)
    shows = {"/mnt/pool": [SUBVOL_SHOWS["/mnt/pool"]], "/var/log": [SHOW_ABORT_REAL, SUBVOL_SHOWS["/var/log"]]}
    by_uuid, batches, _calls = _discover(monkeypatch, shows, sudo)
    assert (by_uuid, batches) == (GROUPED, [["/mnt/pool", "/var/log"], ["/var/log"]])


def test_behind_sudo_an_empty_show_that_was_killed_is_read_again_and_its_mount_grouped(monkeypatch, tmp_path):
    # An abort on an EL7 terminal. Up to 0.54 /home stayed a filesystem of its own there: two rows for one filesystem
    # (66 of 2,119 runs under back-to-back device adds).
    _kernel(monkeypatch, tmp_path, {m: f for m, f in FSIDS.items() if m != "/home"}, closed=["/home"])
    by_uuid, batches, _calls = _discover(monkeypatch, {"/home": [KILLED, SUBVOL_SHOWS["/home"]]}, sudo=True)
    assert (by_uuid, batches) == (GROUPED, [["/home"], ["/home"]])


def test_behind_sudo_an_empty_show_of_a_mount_that_does_not_open_is_not_asked_again(monkeypatch, tmp_path):
    # Of a command that was not killed: nothing tells such a reply from sudo's refusal.
    _kernel(monkeypatch, tmp_path, {m: f for m, f in FSIDS.items() if m != "/home"}, closed=["/home"])
    by_uuid, batches, _calls = _discover(monkeypatch, {"/home": [[], SUBVOL_SHOWS["/home"]]}, sudo=True)
    assert by_uuid == {uuid_for(1): ["/", "/var/log"], uuid_for(2): ["/mnt/pool"], None: ["/home"]}
    assert batches == [["/home"]]


def _main(monkeypatch, capsys, tmp_path, argv, shows, scrubs, sudo):
    """main() on /mnt/a, /mnt/b and /mnt/c, three mounts of one filesystem the kernel answers for; shows and scrubs:
    {mount: [reply, ...]} in turn. Returns (exit code, table rows, scrubs started, output lines, command batches)."""
    mounts = ("/mnt/a", "/mnt/b", "/mnt/c")
    _kernel(monkeypatch, tmp_path, {m: uuid_for(1) for m in mounts})
    install_mounts(monkeypatch, statbtrfs, [f"/dev/sda {m} btrfs rw 0 0" for m in mounts])
    monkeypatch.setattr(statbtrfs, "USE_SUDO", sudo)
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: None)
    mapping = {("btrfs", "filesystem", "show", m): r for m, r in shows.items()}
    mapping.update({("btrfs", "scrub", "status", m): r for m, r in scrubs.items()})
    mapping.update({("btrfs", "device", "stats", m): [make_stats("/dev/sda")] for m in mounts})
    replies = install_command_map(monkeypatch, Replies(mapping), statbtrfs)
    rows, started, clock = [], [], [1_000_000.0]
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs, "start_scrub", lambda mount: started.append(mount) or ("started", ""))
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds))
    monkeypatch.setattr(statbtrfs.time, "time", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    code = statbtrfs.main()
    return code, rows, started, capsys.readouterr().out.splitlines(), replies.calls


SHOW_ONE = make_show(uuid_for(1), "/dev/sda")
# What /mnt/b's show would answer if it were asked (0.51 asked it at discovery, and its mount split off): an abort that
# stays as root; the empty reply an abort leaves behind the per-command sudo fallback on an EL7 terminal, which 0.51
# does not read again. The kernel answers for all three mounts, so 0.52 asks it for none: these replies are never read.
B_NEVER_SHOWN = {
    False: {"/mnt/a": [SHOW_ONE], "/mnt/b": [SHOW_ABORT_REAL], "/mnt/c": [SHOW_ONE]},
    True: {"/mnt/a": [SHOW_ONE], "/mnt/b": [[]], "/mnt/c": [SHOW_ONE]},
}


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_discovery_asks_no_show_of_mounts_the_kernel_answers_for_so_the_filesystem_has_one_row(monkeypatch, capsys,
                                                                                              tmp_path, sudo):
    code, rows, _started, out, calls = _main(monkeypatch, capsys, tmp_path, [], B_NEVER_SHOWN[sudo],
                                             {m: [SCRUB_FINISHED_OK] for m in ("/mnt/a", "/mnt/b", "/mnt/c")}, sudo)
    assert (code, [row[0] for row in rows]) == (statbtrfs.EXIT_OK, ["/mnt/a, /mnt/b, /mnt/c"]), out
    # The run's only commands are the poll's three, of the filesystem's first mount.
    assert [[c[-1] for c in commands] for _kind, commands in calls] == [["/mnt/a"] * 3]


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_discovery_asks_no_show_of_mounts_the_kernel_answers_for_so_one_scrub_of_the_filesystem_starts(
        monkeypatch, capsys, tmp_path, sudo):
    scrubs = {m: [SCRUB_NEVER, SCRUB_RUNNING, SCRUB_FINISHED_OK] for m in ("/mnt/a", "/mnt/b", "/mnt/c")}
    code, _rows, started, out, _calls = _main(monkeypatch, capsys, tmp_path,
                                              ["-s", "-m", "1", "-i", "1", "--scrub-command-lockout", "0"],
                                              B_NEVER_SHOWN[sudo], scrubs, sudo)
    assert (code, started) == (statbtrfs.EXIT_OK, ["/mnt/a"]), out
    assert not any("already running" in line for line in out), out


def test_where_sudo_refuses_the_poll_of_mounts_the_kernel_grouped_one_note_names_all_of_them(monkeypatch, capsys,
                                                                                            tmp_path):
    # 0.51's refused shows at discovery made each mount a filesystem of its own: a note a mount (and, with -s, a scrub
    # start a mount). Now the kernel groups them, and the one poll (of the first mount) is what sudo refuses.
    mounts = ("/mnt/a", "/mnt/b", "/mnt/c")
    code, rows, _started, out, _calls = _main(monkeypatch, capsys, tmp_path, [], {m: [REFUSED] for m in mounts},
                                              {m: [REFUSED] for m in mounts}, sudo=True)
    assert (code, rows) == (statbtrfs.EXIT_FAILURE, [])
    assert [line for line in out if "Could not fetch" in line] == [
        "Could not fetch complete info for /mnt/a, /mnt/b, /mnt/c: sudo: a password is required. Skipping..."]


@pytest.mark.parametrize("closed", [False, True], ids=["answered", "closed"])
def test_missing_btrfs_is_named_before_any_command_whether_or_not_the_kernel_answers_for_the_mount(
        monkeypatch, capsys, tmp_path, closed):
    # The check no longer waits for every show to come back without a uuid. The kernel answers for /mnt/a, or it does
    # not open for this user and discovery would ask `btrfs filesystem show` for it: no command runs in either case.
    _kernel(monkeypatch, tmp_path, {} if closed else {"/mnt/a": uuid_for(1)}, closed=["/mnt/a"] if closed else [])
    test_cli._only_path(monkeypatch, tmp_path, with_btrfs=False)
    install_mounts(monkeypatch, statbtrfs, ["/dev/sda1 /mnt/a btrfs rw,relatime 0 0"])
    replies = install_command_map(monkeypatch, Replies({}), statbtrfs)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "btrfs not found on PATH: install btrfs-progs" in out
    assert "Could not fetch" not in out
    assert replies.calls == []


def test_with_no_btrfs_mount_a_missing_btrfs_is_not_what_is_said(monkeypatch, capsys, tmp_path):
    # As in 0.51: nothing to check comes first.
    test_cli._only_path(monkeypatch, tmp_path, with_btrfs=False)
    install_mounts(monkeypatch, statbtrfs, [])
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "No Btrfs mounts found." in out and "btrfs not found" not in out


def test_kernel_fs_info_gives_the_fsid_as_show_prints_it_and_the_count(monkeypatch, tmp_path):
    _kernel(monkeypatch, tmp_path, {"/mnt/a": "99efa5b1-66cc-461e-a263-aae144e66c0b"}, closed=["/mnt/b"],
            not_btrfs=["/mnt/c"])
    assert statbtrfs.kernel_fs_info("/mnt/a") == ("99efa5b1-66cc-461e-a263-aae144e66c0b", 1)
    assert statbtrfs.kernel_fs_info("/mnt/b") is None
    assert statbtrfs.kernel_fs_info("/mnt/c") is None
