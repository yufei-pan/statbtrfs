"""A filesystem whose `btrfs filesystem show` lists every device as missing (0.51): it has no device path to show, and
0.49 and 0.50 read it as a reply with no filesystem in it ("Could not fetch complete info", exit 2, no row). A device
the show marks missing counts as a device of the filesystem: a row "N missing", exit 1. btrfs-progs 6.x marks each such
row MISSING; 4.9.1 leaves a device whose path does not open out of the rows and ends with "*** Some devices missing".
A reply cut short before its rows (Label and Total devices only) still has no filesystem in it: "Total devices" less
the rows is not a device the show marked.

Real, from EL7 on 2026-11-30 (kernel 3.10.0-1160.119.1, btrfs-progs 4.9.1): a raid1 of two loop devices mounted by
device nodes of its own, whose two nodes were then removed while it was mounted (the kernel still had both open), and
its `device stats` reply (the label and the paths renamed "sample"). Made up from the real rows of
tests/test_kernel_devices.py (a disk removed while mounted, on 6.1): the 6.x reply, each row marked MISSING; and the
reply cut short."""
import pytest

import statbtrfs
from fakes import SCRUB_FINISHED_OK, install_status, make_stats

# EL7: each device whose path does not open is left out of the rows, then the missing line (a raid1; one device).
EL7_EVERY_DEVICE_MISSING = ["Label: 'samplepair'  uuid: d1cccd38-7e49-452a-a7e0-5d2076c487b8",
                            "\tTotal devices 2 FS bytes used 20.28MiB", "\t*** Some devices missing", ""]
EL7_EVERY_DEVICE_MISSING_STATS = make_stats("/tmp/sample/nodes/b", "/tmp/sample/nodes/c")
EL7_THE_ONE_DEVICE_MISSING = ["Label: 'samplesingle'  uuid: 56cab693-8b56-452e-adef-62ba23b8faa6",
                              "\tTotal devices 1 FS bytes used 20.22MiB", "\t*** Some devices missing", ""]
EL7_THE_ONE_DEVICE_MISSING_STATS = make_stats("/tmp/sample/nodes/a")
# 6.x: each row marked MISSING, as 6.1's scsi_debug disk removed while mounted was.
DEB_EVERY_DEVICE_MISSING = ["Label: 'test'  uuid: c55484cd-48ea-487b-a7a4-119fddd91572",
                            "\tTotal devices 2 FS bytes used 20.28MiB",
                            "\tdevid    1 size 0 used 0 path /dev/sdb MISSING",
                            "\tdevid    2 size 0 used 0 path /dev/sdc MISSING", ""]
DEB_EVERY_DEVICE_MISSING_STATS = make_stats("/dev/sdb", "/dev/sdc")
# A reply cut short after its Total devices line: no row, no missing line.
CUT_SHORT = EL7_EVERY_DEVICE_MISSING[:2]

EVERY_DEVICE_MISSING = {
    "4.9.1": (EL7_EVERY_DEVICE_MISSING, EL7_EVERY_DEVICE_MISSING_STATS, "2 missing", "20.28MiB"),
    "4.9.1-one-device": (EL7_THE_ONE_DEVICE_MISSING, EL7_THE_ONE_DEVICE_MISSING_STATS, "1 missing", "20.22MiB"),
    "6.x": (DEB_EVERY_DEVICE_MISSING, DEB_EVERY_DEVICE_MISSING_STATS, "2 missing", "20.28MiB"),
}


def _run(monkeypatch, capsys, show, stats, argv=()):
    """main() on /mnt/a with these replies at every read: (exit code, table rows, output lines, reads)."""
    command_map = install_status(monkeypatch, statbtrfs, {"/mnt/a": (show, stats, SCRUB_FINISHED_OK)})
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    code = statbtrfs.main()
    reads = sum(1 for kind, commands in command_map.calls if kind == "cmds"
                and any(command[-3:-1] == ["device", "stats"] for command in commands))
    return code, rows, capsys.readouterr().out.splitlines(), reads


@pytest.mark.parametrize("progs", sorted(EVERY_DEVICE_MISSING))
def test_a_filesystem_with_every_device_missing_has_its_row_and_exits_1(monkeypatch, capsys, progs):
    show, stats, cell, used = EVERY_DEVICE_MISSING[progs]
    code, rows, out, reads = _run(monkeypatch, capsys, show, stats)
    assert code == statbtrfs.EXIT_PROBLEMS, out
    assert [row[:3] for row in rows] == [["/mnt/a", cell, used]]
    assert not any("Could not" in line for line in out), out
    assert reads == 2  # a missing device is read once more first, as any is


@pytest.mark.parametrize("progs", sorted(EVERY_DEVICE_MISSING))
def test_behind_sudo_a_filesystem_with_every_device_missing_has_its_row_too(monkeypatch, capsys, progs):
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: None)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", True)
    show, stats, cell, used = EVERY_DEVICE_MISSING[progs]
    code, rows, out, reads = _run(monkeypatch, capsys, show, stats)
    assert (code, [row[1] for row in rows], reads) == (statbtrfs.EXIT_PROBLEMS, [cell], 2), out


def test_where_the_kernel_still_has_every_device_open_shows_count_stands(monkeypatch, capsys):
    # EL7's answer beside the real reply: the kernel lists loop1 and loop2 open and counts none missing; the larger
    # count (show's) stands, as for one device missing, with no note of the kernel's.
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: (0, ["loop1", "loop2"], False))
    code, rows, out, reads = _run(monkeypatch, capsys, EL7_EVERY_DEVICE_MISSING, EL7_EVERY_DEVICE_MISSING_STATS)
    assert (code, [row[1] for row in rows], reads) == (statbtrfs.EXIT_PROBLEMS, ["2 missing"], 2), out
    assert out == ["TABLE", "/mnt/a: 2 of its devices missing."]


def test_a_show_cut_short_before_its_rows_has_no_filesystem_in_it(monkeypatch, capsys):
    # "Total devices 2" and no row: not two devices missing, a reply that says nothing of them.
    code, rows, out, reads = _run(monkeypatch, capsys, CUT_SHORT, make_stats("/dev/sdb", "/dev/sdc"))
    assert (code, rows) == (statbtrfs.EXIT_FAILURE, []), out
    assert "Could not fetch complete info for /mnt/a: Total devices 2 FS bytes used 20.28MiB. Skipping..." in out


@pytest.mark.parametrize("show, has", [(EL7_EVERY_DEVICE_MISSING, True), (DEB_EVERY_DEVICE_MISSING, True),
                                       (CUT_SHORT, False), (CUT_SHORT + ["\tdevid    1 size 0 used 0 path  MISSING"], True),
                                       ([line for line in EL7_EVERY_DEVICE_MISSING if "uuid" not in line], False),
                                       ([line for line in EL7_EVERY_DEVICE_MISSING if "Total" not in line], False)],
                         ids=["4.9.1-missing-line", "6.x-missing-rows", "cut-short", "one-empty-path-missing-row",
                              "no-uuid", "no-bytes-used"])
def test_a_device_the_show_marks_missing_is_a_device_of_the_filesystem(show, has):
    assert statbtrfs._has_filesystem(show) is has


def test_the_path_cell_of_a_filesystem_with_no_device_shown_is_its_missing_count():
    assert statbtrfs.format_device_path("", 2) == f"{statbtrfs.RED}2 missing{statbtrfs.RESET}"
    assert statbtrfs.format_device_path("/dev/sda", 1) == f"/dev/sda, {statbtrfs.RED}1 missing{statbtrfs.RESET}"
