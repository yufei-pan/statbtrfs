"""The mounts: which there are, of which filesystem each is, and whether its mount point leads to it (0.56). All of it is read from
/proc/self/mountinfo; up to 0.55 the first came from /proc/self/mounts, and the last was not asked."""
import os

import pytest

import statbtrfs
from fakes import (MOUNT_LINES_MULTI, NO_ERRORS, SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_RUNNING, CommandMap, FakeKernel,
                   install_command_map, install_mountinfo, install_mounts, mountinfo_line, reply, uuid_for)

read_mountinfo = statbtrfs.read_mountinfo  # the real one: conftest replaces it for the other tests


def _points(lines, hidden=False):
    return [mount.point for mount in statbtrfs.parse_mountinfo(lines) if mount.hidden is hidden]


# --- one line -------------------------------------------------------------------

# Real /proc/self/mountinfo, EL7 (3.10.0-1160.119.1), a filesystem with a subvolume mount.
REAL_EL7 = [
    "85 40 0:39 / /root/sample/a rw,relatime shared:67 - btrfs /dev/mapper/sample rw,seclabel,space_cache,subvolid=5,subvol=/",
    "86 40 0:39 /sv /root/sample/b ro,relatime shared:69 - btrfs /dev/mapper/sample rw,seclabel,space_cache,subvolid=257,subvol=/sv",
]


def test_a_real_table_of_el7():
    assert statbtrfs.parse_mountinfo(REAL_EL7) == [
        statbtrfs.Mount("/root/sample/a", "0:39", "/dev/mapper/sample", True, False, False),
        statbtrfs.Mount("/root/sample/b", "0:39", "/dev/mapper/sample", False, False, False)]


def test_only_btrfs_is_listed_with_its_escapes_undone():
    lines = [
        mountinfo_line("/proc", fstype="proc", n=41),
        mountinfo_line("/mnt/a", n=42),
        mountinfo_line("/boot", fstype="ext4", n=43),
        mountinfo_line(r"/mnt/my\040pool", n=44),
        mountinfo_line(r"/mnt/tab\011and\134slash", n=45),
    ]
    assert _points(lines) == ["/mnt/a", "/mnt/my pool", "/mnt/tab\tand\\slash"]


def test_the_type_is_found_after_the_optional_tags():
    # None, or several, before "-".
    lines = ["40 1 0:40 / /mnt/a rw,relatime - btrfs /dev/x ro,space_cache,subvolid=5,subvol=/",
             "41 1 0:41 /sv /mnt/b rw,relatime shared:4 master:2 - btrfs /dev/x ro,space_cache,subvol=/sv"]
    assert [(mount.point, mount.rw, mount.read_only) for mount in statbtrfs.parse_mountinfo(lines)] == [
        ("/mnt/a", True, True), ("/mnt/b", True, True)]


@pytest.mark.parametrize("line", ["", "garbage", "40 1 0:40 / /mnt/a rw,relatime shared:1", "40 1 0:40 / /mnt/a rw - btrfs"])
def test_a_line_that_is_not_whole_is_passed_over(line):
    assert _points([line, mountinfo_line("/mnt/b", n=41)]) == ["/mnt/b"]


def test_the_file_is_read_and_one_that_cannot_be_is_said(tmp_path, capsys):
    f = tmp_path / "mountinfo"
    f.write_text("one line\nanother\n")
    assert read_mountinfo(str(f)) == ["one line", "another"]
    assert capsys.readouterr().out == ""
    assert read_mountinfo(str(tmp_path / "missing")) == []
    assert "Could not read" in capsys.readouterr().out


def test_with_no_mountinfo_nothing_was_checked(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(statbtrfs, "read_mountinfo", lambda: read_mountinfo(str(tmp_path / "missing")))
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    assert "Could not read" in capsys.readouterr().out


def test_a_mount_point_with_white_space_the_kernel_does_not_escape_is_kept(tmp_path):
    # It escapes space, tab, newline and backslash only. Up to 0.54 each of these mounts was left out without a word: no
    # row, no check and no scrub.
    names = ["no\u00a0break", "wide\u3000space", "next\u0085line", "line\u2028separator", "form\x0cfeed", "carriage\rreturn"]
    f = tmp_path / "mountinfo"
    f.write_bytes("".join(mountinfo_line(f"/mnt/{name}", n=n) + "\n" for n, name in enumerate(names, 40)).encode())
    assert _points(read_mountinfo(str(f))) == [os.fsdecode(f"/mnt/{name}".encode()) for name in names]


def test_finding_the_mounts_runs_no_command(monkeypatch):
    cm = install_command_map(monkeypatch, CommandMap(default=[]), statbtrfs)
    install_mounts(monkeypatch, statbtrfs, MOUNT_LINES_MULTI)
    assert [mount.point for mount in statbtrfs.find_btrfs_mounts()] == ["/data", "/mnt/a", "/mnt/b"]
    install_mounts(monkeypatch, statbtrfs, [])
    assert statbtrfs.find_btrfs_mounts() == [] and statbtrfs.first_btrfs_mount() is None
    assert cm.calls == []


# --- which mounts their mount point leads to ------------------------------------------

# Real but for the paths and the type (tmpfs): what a kernel 7.0 listed after these mounts, one after the other. It reached 6 of
# the 11 by their mount points (the mnt_id of an open of each).
STACKED = """\
6262 6261 0:183 / / rw,relatime - btrfs root rw
6641 6262 0:215 / /w/data rw,relatime - btrfs disk1 rw
6642 6641 0:247 / /w/data/below rw,relatime - btrfs disk2 rw
6643 6262 0:257 / /w/plain rw,relatime - btrfs disk3 rw
6644 6262 0:258 / /w/srv/data rw,relatime - btrfs disk4 rw
6645 6641 0:345 / /w/data rw,relatime - btrfs over1 rw
6646 6262 0:378 / /w/srv rw,relatime - btrfs over2 rw
6647 6262 0:412 / /w/over rw,relatime - btrfs under rw
6648 6647 0:413 / /w/over rw,relatime - btrfs top rw
6649 6648 0:414 / /w/over/in rw,relatime - btrfs in rw
6650 6262 0:415 / / rw,relatime - btrfs slash rw
""".splitlines()


@pytest.mark.parametrize("order", [1, -1], ids=["as-listed", "reversed"])
def test_a_mount_that_another_one_covers_is_hidden(order):
    hidden = [mount.source for mount in statbtrfs.parse_mountinfo(STACKED[::order]) if mount.hidden]
    assert sorted(hidden) == ["disk1", "disk2", "disk4", "slash", "under"]


def test_in_a_chroot_to_a_plain_folder_no_line_has_the_root():
    # The mount that the folder lies in is not listed, and is the parent of the others.
    lines = [mountinfo_line("/mnt/a", n=50, parent=7), mountinfo_line("/mnt/a/in", n=51, parent=50),
             mountinfo_line("/mnt/b", n=52, parent=7), mountinfo_line("/mnt", n=53, parent=7, fstype="tmpfs")]
    assert _points(lines[:3]) == ["/mnt/a", "/mnt/a/in", "/mnt/b"]
    assert _points(lines, hidden=True) == ["/mnt/a", "/mnt/a/in", "/mnt/b"]


def test_the_first_root_of_all_is_its_own_parent():
    assert _points([mountinfo_line("/", n=1, parent=1), mountinfo_line("/mnt/a", n=50)]) == ["/", "/mnt/a"]


def test_a_pile_of_mounts_and_a_table_that_changed_while_it_was_read_come_to_an_end():
    pile = [mountinfo_line("/", n=1, parent=0)] + [mountinfo_line("/a", n=n, parent=n - 1) for n in range(2, 8762)]
    assert _points(pile) == ["/", "/a"]
    ring = [mountinfo_line("/", n=1, parent=0), mountinfo_line("/a", n=2), mountinfo_line("/a", n=3, parent=2),
            mountinfo_line("/a", n=2, parent=3)]
    assert _points(ring)[0] == "/"


def test_of_two_mounts_at_one_place_a_path_reaches_the_first():
    # As CentOS 7's kernel lists them where a tree propagates under a mount and its root is itself mounted over: /a/x led to 0:40, and
    # the forced 0:44 read as healthy through it. (Later kernels put the one on the other.)
    lines = [mountinfo_line("/", n=1, parent=0, fstype="xfs"), mountinfo_line("/a/x", n=95, fstype="tmpfs"),
             mountinfo_line("/a/x", n=89, parent=95, device="0:40"), mountinfo_line("/m/x", n=94, device="0:44"),
             mountinfo_line("/a/x", n=96, parent=95, device="0:44")]
    assert [(mount.device, mount.point, mount.hidden) for mount in statbtrfs.parse_mountinfo(lines)] == [
        ("0:40", "/a/x", False), ("0:44", "/m/x", False), ("0:44", "/a/x", True)]


def test_a_mount_point_longer_than_the_kernel_opens_leads_nowhere():
    # PATH_MAX: 4096 bytes with the end. The table lists longer ones; walked folder by folder, 400,000 folders took 28 s.
    points = ["/a" * 2047 + "b", "/\u00e9" * 1365, "/a" * 2048, "/\u00e9" * 1366]
    assert [len(point.encode()) for point in points] == [4095, 4095, 4096, 4098]
    # Each in a table of its own: one that lies in another would be hidden by that.
    assert [statbtrfs.parse_mountinfo([mountinfo_line(point)])[0].hidden for point in points] == [False, False, True, True]


# --- what the operator sees -------------------------------------------------------

POOL, OTHER = uuid_for(1), uuid_for(2)
SICK = (0, 0, 0, 40, 0)
ROOT = mountinfo_line("/", n=1, parent=0, fstype="ext4", source="/dev/sda1")
HIDDEN_POOL = {  # each table: POOL at /mnt/pool, on /dev/sdb1, which no path leads to
    "btrfs-over-it": [mountinfo_line("/mnt/pool", n=40, source="/dev/sdb1"),
                      mountinfo_line("/mnt/pool", n=41, parent=40, source="/dev/sdc1")],
    "btrfs-over-its-folder": [mountinfo_line("/mnt/pool", n=40, source="/dev/sdb1"), mountinfo_line("/mnt", n=41, source="/dev/sdc1")],
    "xfs-over-it": [mountinfo_line("/mnt/pool", n=40, source="/dev/sdb1"),
                    mountinfo_line("/mnt/pool", n=41, parent=40, source="/dev/sdc1", fstype="xfs")],
}
# where the btrfs of /dev/sdc1 is found
OVER = {"btrfs-over-it": ["/mnt/pool"], "btrfs-over-its-folder": ["/mnt"], "xfs-over-it": []}
NOT_CHECKED = "Not checked: another mount hides /mnt/pool (the btrfs on /dev/sdb1)."


def _run(monkeypatch, capsys, tmp_path, lines, kernel, argv=()):
    """main(argv) with lines as mountinfo and kernel ({path: fsid}: what an open of the path reaches). A scrub runs for one look.
    Returns (code, the table's rows, output lines, [path scrubbed], every command)."""
    install_mountinfo(monkeypatch, statbtrfs, lines)
    kernel = FakeKernel(kernel, devices={POOL: {1: ("/dev/sdb1", SICK)}, OTHER: {1: ("/dev/sdc1", NO_ERRORS)}},
                        not_btrfs=["/mnt/pool"] if "/mnt/pool" not in kernel else []).install(monkeypatch, tmp_path)
    tables, commands, scrubbed, records, clock = [], [], [], {}, [1_000_000.0]

    def execute(batch):
        commands.extend(batch)
        return [reply(records.setdefault(kernel.mounts.get(command[-1]), [SCRUB_NEVER] if "-s" in argv else [SCRUB_FINISHED_OK])[0])
                if command[1] == "scrub" else reply(["ERROR: not a valid btrfs filesystem"]) for command in batch]

    def start(command):
        scrubbed.append(command[-1])
        records[kernel.mounts.get(command[-1])] = [SCRUB_RUNNING, SCRUB_FINISHED_OK]
        return 0, ""

    def sleep(seconds):
        clock[0] += seconds
        for record in records.values():
            if len(record) > 1:
                del record[0]

    monkeypatch.setattr(statbtrfs, "execute_commands", execute)
    monkeypatch.setattr(statbtrfs, "run_detached", start)
    monkeypatch.setattr(statbtrfs, "is_read_only", lambda mount: False)
    monkeypatch.setattr(statbtrfs.time, "sleep", sleep)
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, **k: tables.append(rows) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    code = statbtrfs.main()
    return code, tables[-1] if tables else [], capsys.readouterr().out.splitlines(), scrubbed, commands


@pytest.mark.parametrize("table", sorted(HIDDEN_POOL))
def test_a_filesystem_that_another_mount_hides_is_not_healthy(monkeypatch, capsys, tmp_path, table):
    # Up to 0.55, with a btrfs over it: that one's row, and exit 0, however sick the one below.
    if "/mnt/pool" not in OVER[table]:  # an open or a stat of it is of what lies over it, and can hang there
        monkeypatch.setattr(statbtrfs.os.path, "isfile", lambda path: path == "/mnt/pool" and pytest.fail("asked " + path))
    kernel = {path: OTHER for path in ("/mnt", "/mnt/pool") if OVER[table]}  # /mnt/pool is a folder in it, or its mount point
    code, rows, out, _scrubbed, commands = _run(monkeypatch, capsys, tmp_path, [ROOT] + HIDDEN_POOL[table], kernel)
    assert code == statbtrfs.EXIT_FAILURE, out
    assert [row[0] for row in rows] == OVER[table]
    assert out[-1] == NOT_CHECKED and len(out) == (2 if rows else 1)
    assert {command[-1] for command in commands} == set(OVER[table])  # nothing is asked in its name


def test_scrub_starts_none_in_the_name_of_a_hidden_filesystem_and_says_so_first_and_last(monkeypatch, capsys, tmp_path):
    kernel = {"/mnt": OTHER, "/mnt/pool": OTHER}
    code, _rows, out, scrubbed, _commands = _run(monkeypatch, capsys, tmp_path, [ROOT] + HIDDEN_POOL["btrfs-over-its-folder"], kernel,
                                                 ["-s", "-i", "1", "--scrub-command-lockout", "0"])
    assert (code, scrubbed) == (statbtrfs.EXIT_FAILURE, ["/mnt"]), out
    assert (out[0], out[-1]) == (NOT_CHECKED, NOT_CHECKED)
    assert "  /mnt: finished, OK" in out


@pytest.mark.parametrize("pattern, code, note", [("/mnt/pool", 2, True), ("/mnt/pool/", 2, True), ("/data", 0, False)])
def test_a_pattern_selects_a_hidden_filesystem_by_its_mount_point(monkeypatch, capsys, tmp_path, pattern, code, note):
    lines = [ROOT] + HIDDEN_POOL["xfs-over-it"] + [mountinfo_line("/data", n=42)]
    done, rows, out, _scrubbed, _commands = _run(monkeypatch, capsys, tmp_path, lines, {"/data": OTHER}, [pattern])
    assert (done, NOT_CHECKED in out, len(rows)) == (code, note, int(not note)), out


@pytest.mark.parametrize("over", ["xfs", "btrfs"])
def test_a_filesystem_is_read_through_the_mount_that_leads_to_it(monkeypatch, capsys, tmp_path, over):
    # Its first mount by name is covered. Up to 0.55 that one was a filesystem of its own, exit 2 on every run, or under another
    # btrfs a mount of that.
    lines = [ROOT, mountinfo_line("/mnt/pool", n=40, device="0:60"), mountinfo_line("/srv/pool", n=41, device="0:60"),
             mountinfo_line("/mnt/pool", n=42, parent=40, fstype=over)]
    kernel = dict({"/srv/pool": POOL}, **({"/mnt/pool": OTHER} if over == "btrfs" else {}))
    code, rows, out, _scrubbed, commands = _run(monkeypatch, capsys, tmp_path, lines, kernel)
    assert code == statbtrfs.EXIT_PROBLEMS and not any("Not checked" in line for line in out), out
    assert [(row[0], row[6]) for row in rows] == (
        [("/mnt/pool", "0"), ("/srv/pool", "40")] if over == "btrfs" else [("/srv/pool, /mnt/pool", "40")])
    assert commands[-1][-1] == "/srv/pool"
    assert statbtrfs.first_btrfs_mount() == ("/mnt/pool" if over == "btrfs" else "/srv/pool")


@pytest.mark.parametrize("scrub", [False, True], ids=["table", "scrub"])
@pytest.mark.parametrize("over, pattern, found", [
    ("xfs", "/mnt/pool", ["/srv/pool"]), ("xfs", "/mnt/pool/", ["/srv/pool"]), ("xfs", "/mnt/*", ["/mnt/pool2", "/srv/pool"]),
    ("btrfs", "/mnt/pool", ["/mnt/pool"]),
])
def test_a_pattern_that_names_a_covered_mount_means_its_filesystem(monkeypatch, capsys, tmp_path, over, pattern, found, scrub):
    # That one is at /srv/pool too. Were its covered name left out, /mnt/pool would be a pattern that /mnt/pool2 fits: exit 0, and
    # -s would scrub that one. Under another btrfs the path means that btrfs.
    lines = [ROOT, mountinfo_line("/mnt/pool", n=40, device="0:60"), mountinfo_line("/srv/pool", n=41, device="0:60"),
             mountinfo_line("/mnt/pool2", n=42), mountinfo_line("/mnt/pool", n=43, parent=40, fstype=over)]
    kernel = dict({"/srv/pool": POOL, "/mnt/pool2": OTHER}, **({"/mnt/pool": uuid_for(3)} if over == "btrfs" else {}))
    argv = [pattern] + (["-s", "-i", "1", "--scrub-command-lockout", "0"] if scrub else [])
    code, rows, out, scrubbed, _commands = _run(monkeypatch, capsys, tmp_path, lines, kernel, argv)
    assert [row[0].split(", ")[0] for row in rows] == found, out
    assert code == (statbtrfs.EXIT_PROBLEMS if "/srv/pool" in found else statbtrfs.EXIT_OK), out
    assert scrubbed == (found if scrub else []), out


@pytest.mark.parametrize("argv", [[], ["-s", "-i", "1", "--scrub-command-lockout", "0"]], ids=["table", "scrub"])
def test_a_single_file_is_not_the_mount_a_filesystem_is_read_through(monkeypatch, capsys, tmp_path, argv):
    # /etc/machine-id, bind-mounted from a btrfs /persist: `btrfs scrub` takes no file. Up to 0.55 it came first by name, and a
    # healthy filesystem exited 2 on every run, and was never scrubbed.
    monkeypatch.setattr(statbtrfs.os.path, "isfile", lambda path: path == "/etc/machine-id")
    lines = [ROOT, mountinfo_line("/etc/machine-id", n=40, device="0:60"), mountinfo_line("/persist", n=41, device="0:60")]
    code, rows, out, scrubbed, commands = _run(monkeypatch, capsys, tmp_path, lines, {"/persist": OTHER}, argv)
    assert code == statbtrfs.EXIT_OK, out
    assert [row[0] for row in rows] == ["/persist, /etc/machine-id"]
    assert {command[-1] for command in commands} == {"/persist"} and scrubbed == (["/persist"] if argv else [])
    assert statbtrfs.first_btrfs_mount() == "/persist"
