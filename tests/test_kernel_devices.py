"""A device btrfs does not have open, counted from the kernel (0.48): BTRFS_IOC_FS_INFO's num_devices against
/sys/fs/btrfs/<fsid>/devices/, beside what `btrfs filesystem show` says; a device stats query that failed with ENODEV
(EL7 keeps no counters for a sprout's seed device); and the read again when show, the device stats and the kernel's
count disagree (a device added, removed or replaced as the commands run).

Real, measured on 2026-11-29 on EL7 (kernel 3.10.0-1160.119.1, btrfs-progs 4.9.1) and kernel 6.1 (btrfs-progs 6.2): the
`filesystem show` and `device stats` replies of the hidden states (EL7 and 6.1), the removed disks, the wiped 6.1 disk,
the healthy raid1 and the EL7 sprouts, and what the kernel counted and listed beside each (the answer of
kernel_devices). Made up from them: the replace's show and stats (what was kept from during a replace is statbtrfs's
own table), the stats of the 6.1 detached and sprout cases (EL7's zero counters, which 6.1 gave too), the second
ENODEV line (no state gave two), the "Operation not permitted" and "Input/output error" lines (no state gave them),
the three-device sprout's stats with write errors or a failed query on loop2, an ENODEV reply on a filesystem with no
seed, the replies of a read again (a replace start's, as measured: the kernel's count above its list for a moment, the
target missing from the device stats), and the "FS bytes used" figure (the same in each show). A reply is stdout, then
stderr, as statbtrfs reads it."""
import errno
import os

import pytest

import statbtrfs
from fakes import SCRUB_FINISHED_OK, SCRUB_NEVER, install_mounts

real_kernel_devices = statbtrfs.kernel_devices


def _counters(device, write=0, read=0, flush=0, corruption=0, generation=0):
    return [f"[{device}].write_io_errs    {write}", f"[{device}].read_io_errs     {read}",
            f"[{device}].flush_io_errs    {flush}", f"[{device}].corruption_errs  {corruption}",
            f"[{device}].generation_errs  {generation}"]


def _show(uuid, total, *devid_lines, label="test", tail=("",)):
    return [f"Label: '{label}'  uuid: {uuid}", f"\tTotal devices {total} FS bytes used 30.34MiB",
            *[f"\t{line}" for line in devid_lines], *tail]


# EL7, a raid1 mounted -o degraded after devid 2 was wiped while attached (warm cache): show lists both, the
# kernel counts 2 and has loop0 open.
EL7_HIDDEN_SHOW = _show("07a139b2-f8eb-4804-83cc-84082d6bb89a", 2,
                        "devid    1 size 1.00GiB used 468.75MiB path /dev/loop0",
                        "devid    2 size 1.00GiB used 212.75MiB path /dev/loop1")
EL7_HIDDEN_STATS = _counters("/dev/loop0") + _counters("/dev/loop1")
# 6.1, the same raid1 after devid 2's loop device was detached with its node left (warm cache).
DEB_DETACHED_SHOW = _show("3bc537eb-98a1-47ae-86b8-1995ea88d222", 2,
                          "devid    1 size 1.00GiB used 212.75MiB path /dev/loop0",
                          "devid    2 size 1.00GiB used 212.75MiB path /dev/loop1")
# 6.1, a scsi_debug disk removed while mounted: show marks it MISSING, the kernel still lists it.
DEB_REMOVED_SHOW = _show("89f2f0e8-9736-4cdc-83d4-e03ef6cc8fa0", 2,
                         "devid    1 size 512.00MiB used 123.19MiB path /dev/loop0",
                         "devid    2 size 0 used 0 path /dev/sdb MISSING")
DEB_REMOVED_STATS = _counters("/dev/loop0") + _counters("/dev/sdb", write=6, flush=1)
# EL7, the same: show says some devices are missing, the kernel still lists sdb.
EL7_REMOVED_SHOW = _show("c55484cd-48ea-487b-a7a4-119fddd91572", 2,
                         "devid    1 size 512.00MiB used 123.19MiB path /dev/loop0", "*** Some devices missing")
EL7_REMOVED_STATS = _counters("/dev/loop0") + _counters("/dev/sdb", write=325, flush=1)
# A healthy raid1 (EL7 and 6.1 alike).
HEALTHY_SHOW = _show("6db0f9e7-fe69-4555-a768-9472f99f119b", 2,
                     "devid    1 size 1.00GiB used 212.75MiB path /dev/loop0",
                     "devid    2 size 1.00GiB used 212.75MiB path /dev/loop1")
# EL7, btrfs replace of loop1 by a dm device, while it runs: show lists the target as devid 0 and counts it.
EL7_REPLACING_SHOW = _show("0d553cf1-f04d-49d7-90d6-dbd456401b15", 3,
                           "devid    0 size 1.00GiB used 420.75MiB path /dev/mapper/target",
                           "devid    1 size 1.00GiB used 660.75MiB path /dev/loop0",
                           "devid    2 size 1.00GiB used 660.75MiB path /dev/loop1")
EL7_REPLACING_STATS = _counters("/dev/mapper/target") + _counters("/dev/loop0") + _counters("/dev/loop1")
# EL7, a sprout (seed loop0, its own loop1) mounted again: show counts the seed, the kernel does not and lists loop1
# only, and the seed's device stats query fails with ENODEV.
EL7_SPROUT_SHOW = _show("60d8b966-3fa5-428c-8664-45998d236894", 2,
                        "devid    1 size 1.00GiB used 222.38MiB path /dev/loop0",
                        "devid    2 size 1.00GiB used 288.00MiB path /dev/loop1", label="seed")
SEED_ENODEV = "ERROR: device stats ioctl failed on /dev/loop0: No such device"
EL7_SPROUT_STATS = _counters("/dev/loop1") + [SEED_ENODEV]
# EL7, a sprout whose own device (a dm device switched to the error target) took write errors.
EL7_SPROUT_ERRORS_SHOW = _show("e6df0953-7030-4943-8f18-633dc7aa26e8", 2,
                               "devid    1 size 1.00GiB used 222.38MiB path /dev/loop0",
                               "devid    2 size 1.00GiB used 288.00MiB path /dev/mapper/sprout", label="seed")
EL7_SPROUT_ERRORS_STATS = _counters("/dev/mapper/sprout", write=16, read=2) + [SEED_ENODEV]
# EL7, a sprout with two devices of its own in raid1, mounted -o degraded after loop2 was wiped while attached.
EL7_SPROUT_HIDDEN_SHOW = _show("dba76867-50b3-4c19-b266-2d29851fc719", 3,
                               "devid    1 size 1.00GiB used 0.00B path /dev/loop0",
                               "devid    2 size 1.00GiB used 448.00MiB path /dev/loop1",
                               "devid    3 size 1.00GiB used 656.00MiB path /dev/loop2", label="seed")
EL7_SPROUT_HIDDEN_STATS = _counters("/dev/loop1") + _counters("/dev/loop2") + [SEED_ENODEV]
# 6.1, a sprout mounted again: the kernel lists the seed too, and keeps its counters.
DEB_SPROUT_SHOW = _show("b249bfa1-30a1-4bf3-a58b-023e5ec8e09c", 2,
                        "devid    1 size 1.00GiB used 222.38MiB path /dev/loop0",
                        "devid    2 size 1.00GiB used 400.00MiB path /dev/loop1", label="seed")


# 6.1, a raid1 mounted -o degraded after devid 2's loop device was wiped while attached: btrfs-progs 6.2 marks the
# wiped device MISSING itself, and the kernel counts 2 and lists loop0 only, as show says (the cold case).
DEB_WIPED_SHOW = _show("f4689ec3-4c81-4d1f-ac7a-5b4a56405691", 2,
                       "devid    1 size 1.00GiB used 212.75MiB path /dev/loop0",
                       "devid    2 size 0 used 0 path  MISSING")
DEB_WIPED_STATS = _counters("/dev/loop0") + _counters("devid:2")


def _run_polls(monkeypatch, capsys, polls, color="never", argv=(), scrub=SCRUB_NEVER, events=None):
    """Run statbtrfs (main()) on /mnt/a. polls are (show, stats, kernel_devices() answer) for the filesystem's first
    read, second read and so on; the last repeats. A read is one batch of btrfs commands with device stats in it, and
    the kernel asked right after. Returns (exit code, the table rows, the output's lines, the waits between reads).
    events, a list, gets "read" and "wait" appended in the order they happen."""
    install_mounts(monkeypatch, statbtrfs, ["/dev/sdx /mnt/a btrfs rw 0 0"])
    reads, waits, rows = [0], [], []
    events = [] if events is None else events

    def sleep(seconds):
        waits.append(seconds)
        events.append("wait")

    def poll():
        return polls[min(max(reads[0] - 1, 0), len(polls) - 1)]

    def execute_commands(commands):
        if any(command[1:3] == ["device", "stats"] for command in commands):
            reads[0] += 1
            events.append("read")
        show, stats, _ = poll()
        replies = {("btrfs", "filesystem", "show", "/mnt/a"): show, ("btrfs", "device", "stats", "/mnt/a"): stats,
                   ("btrfs", "scrub", "status", "/mnt/a"): scrub}
        return [list(replies[tuple(command)]) for command in commands]

    monkeypatch.setattr(statbtrfs, "execute_commands", execute_commands)
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: poll()[2])
    monkeypatch.setattr(statbtrfs.time, "sleep", sleep)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", color, *argv])
    return statbtrfs.main(), rows, capsys.readouterr().out.splitlines(), waits


def _run(monkeypatch, capsys, show, stats, kernel, color="never"):
    """_run_polls() with one answer for every read: (exit code, the table rows, the output's lines)."""
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [(show, stats, kernel)], color)
    return code, rows, out


# --- a device the kernel does not have open --------------------------------------------------------------------

@pytest.mark.parametrize("show, stats, kernel, note", [
    (EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, (2, ["loop0"]), "/mnt/a: btrfs has 1 of its 2 devices open: loop0."),
    (DEB_DETACHED_SHOW, EL7_HIDDEN_STATS, (2, ["loop0"]), "/mnt/a: btrfs has 1 of its 2 devices open: loop0."),
    (EL7_SPROUT_HIDDEN_SHOW, EL7_SPROUT_HIDDEN_STATS, (2, ["loop1"]),
     "/mnt/a: btrfs has 1 of its 2 devices open: loop1."),
], ids=["el7-wiped", "6.1-detached", "el7-sprout-wiped"])
def test_a_device_shown_present_that_the_kernel_does_not_have_open_is_missing(monkeypatch, capsys, show, stats,
                                                                              kernel, note):
    code, rows, out = _run(monkeypatch, capsys, show, stats, kernel)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1].endswith(", 1 missing")
    assert note in out
    # device stats has the counters of every device show lists (the one not open among them): no note about them
    assert not any("Could not read the device stats" in line for line in out)


@pytest.mark.parametrize("show, stats, kernel, cell", [
    (DEB_REMOVED_SHOW, DEB_REMOVED_STATS, (2, ["loop0", "sdb"]), "/dev/loop0, 1 missing"),
    (EL7_REMOVED_SHOW, EL7_REMOVED_STATS, (2, ["loop0", "sdb"]), "/dev/loop0, 1 missing"),
], ids=["6.1-marked-missing", "el7-some-devices-missing"])
def test_a_device_that_failed_while_mounted_is_counted_by_show_as_before(monkeypatch, capsys, show, stats, kernel,
                                                                         cell):
    # The kernel still lists it; show's count is the larger, and the kernel adds nothing to say.
    code, rows, out = _run(monkeypatch, capsys, show, stats, kernel)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1] == cell
    assert not any("devices open" in line for line in out)


def test_a_device_that_show_and_the_kernel_agree_is_missing_gets_no_note(monkeypatch, capsys):
    # The cold case: show marks devid 2 MISSING, the kernel counts 2 and lists one. Both say 1 missing: the kernel's
    # note is for a device only the kernel knows is not open.
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [(DEB_WIPED_SHOW, DEB_WIPED_STATS, (2, ["loop0"]))])
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1] == "/dev/loop0, 1 missing"
    assert out == ["TABLE"]
    assert waits == []  # nothing disagrees: no read again


def test_the_note_for_a_device_not_open_is_red_and_the_counters_note_is_plain(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, EL7_SPROUT_HIDDEN_STATS, (2, ["loop1"]),
                           color="always")
    assert f"{statbtrfs.RED}/mnt/a: btrfs has 1 of its 2 devices open: loop1.{statbtrfs.RESET}" in out
    assert "/mnt/a: error counters N/A for /dev/loop0 (btrfs answered \"No such device\")." in out


@pytest.mark.parametrize("show, stats, kernel", [
    (HEALTHY_SHOW, EL7_HIDDEN_STATS, (2, ["loop0", "loop1"])),
    (EL7_REPLACING_SHOW, EL7_REPLACING_STATS, (3, ["dm-0", "loop0", "loop1"])),
    (DEB_SPROUT_SHOW, EL7_HIDDEN_STATS, (1, ["loop0", "loop1"])),
], ids=["healthy", "el7-replace-running", "6.1-sprout"])
def test_every_device_open_says_nothing_new(monkeypatch, capsys, show, stats, kernel):
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [(show, stats, kernel)])
    assert code == statbtrfs.EXIT_OK
    assert "missing" not in rows[0][1]
    assert out == ["TABLE"]
    assert waits == []


def test_where_the_kernel_cannot_be_asked_show_decides_and_nothing_is_said(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, None)
    assert code == statbtrfs.EXIT_OK  # as 0.47: the device is not known to be missing
    assert rows[0][1] == "/dev/loop0, /dev/loop1"
    assert out == ["TABLE"]


def test_the_first_mount_that_answers_is_read(monkeypatch):
    answers = {"/mnt/a": None, "/mnt/b": (2, ["loop0", "loop1"])}
    asked = []
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: asked.append(mount) or answers[mount])
    assert statbtrfs.read_kernel_devices({"mounts": ["/mnt/a", "/mnt/b"]}) == (2, ["loop0", "loop1"])
    assert asked == ["/mnt/a", "/mnt/b"]


def test_a_count_above_the_list_is_read_once_there_and_again_only_by_the_reread(monkeypatch):
    # The read again is reread_unclear's (a wait, then every command): not a second read of the kernel at once.
    asked = []
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: asked.append(mount) or (3, ["loop0", "loop1"]))
    assert statbtrfs.read_kernel_devices({"mounts": ["/mnt/a"]}) == (3, ["loop0", "loop1"])
    assert asked == ["/mnt/a"]


# --- the ioctl and the folder ------------------------------------------------------------------------------------

FSID = "07a139b2-f8eb-4804-83cc-84082d6bb89a"


def _fake_fs_info(monkeypatch, num_devices, fsid=FSID, error=None):
    def ioctl(fd, request, buf):
        assert request == statbtrfs.BTRFS_IOC_FS_INFO and len(buf) == 1024
        if error:
            raise OSError(error, os.strerror(error))
        buf[8:16] = num_devices.to_bytes(8, statbtrfs.sys.byteorder)
        buf[16:32] = bytes.fromhex(fsid.replace("-", ""))
    monkeypatch.setattr(statbtrfs.fcntl, "ioctl", ioctl)


def test_kernel_devices_reads_the_count_and_the_folder_its_fsid_names(monkeypatch, tmp_path):
    for name in ("loop1", "loop0"):
        (tmp_path / "sys" / FSID / "devices" / name).mkdir(parents=True)
    monkeypatch.setattr(statbtrfs, "SYS_FS_BTRFS", str(tmp_path / "sys"))
    _fake_fs_info(monkeypatch, 2)
    assert real_kernel_devices(str(tmp_path)) == (2, ["loop0", "loop1"])


@pytest.mark.parametrize("case", ["no-folder", "ioctl-fails", "mount-does-not-open"])
def test_kernel_devices_is_none_where_either_cannot_be_read(monkeypatch, tmp_path, case):
    (tmp_path / "sys").mkdir()
    monkeypatch.setattr(statbtrfs, "SYS_FS_BTRFS", str(tmp_path / "sys"))
    _fake_fs_info(monkeypatch, 2, error=errno.ENOTTY if case == "ioctl-fails" else None)
    mount = str(tmp_path / "gone") if case == "mount-does-not-open" else str(tmp_path)
    assert real_kernel_devices(mount) is None


def test_the_fs_info_request_is_btrfs_ioctl_31_of_1024_bytes_read():
    # _IOR(BTRFS_IOCTL_MAGIC 0x94, 31, struct btrfs_ioctl_fs_info_args), 1024 bytes
    assert statbtrfs.BTRFS_IOC_FS_INFO == (2 << 30) | (1024 << 16) | (0x94 << 8) | 31


# --- a device stats query that failed with ENODEV ------------------------------------------------------------------
# The kernel answers ENODEV for a device it does not know or keeps no counters of (EL7: a sprout's seed device). Such
# a query is N/A, whether the kernel could be asked for its count or not; any other failed query is a failed read.

SPROUT_NOTE = "/mnt/a: error counters N/A for /dev/loop0 (btrfs answered \"No such device\")."
ENODEV_LOOP2 = "ERROR: device stats ioctl failed on /dev/loop2: No such device"
EPERM_LOOP2 = "ERROR: device stats ioctl failed on /dev/loop2: Operation not permitted"


@pytest.mark.parametrize("kernel", [(1, ["loop1"]), None], ids=["kernel-answers", "kernel-cannot-be-asked"])
def test_a_healthy_el7_sprout_is_not_a_failure_for_its_seeds_stats(monkeypatch, capsys, kernel):
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [(EL7_SPROUT_SHOW, EL7_SPROUT_STATS, kernel)])
    assert code == statbtrfs.EXIT_OK  # 0.47: 2, "Could not read the device stats of 1 of the 2 devices"
    assert rows[0][1] == "/dev/loop0, /dev/loop1"
    assert out == ["TABLE", SPROUT_NOTE]
    assert waits == []  # an excused query is nothing to read again


@pytest.mark.parametrize("kernel", [(1, ["dm-0"]), None], ids=["kernel-answers", "kernel-cannot-be-asked"])
def test_an_el7_sprout_still_shows_its_own_devices_errors(monkeypatch, capsys, kernel):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_ERRORS_SHOW, EL7_SPROUT_ERRORS_STATS, kernel)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][3:5] == [statbtrfs.color_error_count(16), statbtrfs.color_error_count(2)]
    assert "/mnt/a: error counters N/A for /dev/loop0 (btrfs answered \"No such device\")." in out
    assert not any("Could not read the device stats" in line for line in out)


def test_every_device_whose_query_failed_with_enodev_is_named_and_excused(monkeypatch, capsys):
    stats = _counters("/dev/loop1") + [ENODEV_LOOP2, SEED_ENODEV]
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, stats, (2, ["loop1", "loop2"]))
    assert code == statbtrfs.EXIT_OK
    assert out == ["TABLE", "/mnt/a: error counters N/A for /dev/loop2, /dev/loop0 "
                            "(btrfs answered \"No such device\")."]


def test_an_enodev_failure_is_excused_with_no_seed_too(monkeypatch, capsys):
    # Not a seed's: btrfs does not know the device, or keeps no counters of it.
    stats = _counters("/dev/loop0") + ["ERROR: device stats ioctl failed on /dev/loop1: No such device"]
    code, rows, out = _run(monkeypatch, capsys, HEALTHY_SHOW, stats, (2, ["loop0", "loop1"]))
    assert code == statbtrfs.EXIT_OK
    assert out == ["TABLE", "/mnt/a: error counters N/A for /dev/loop1 (btrfs answered \"No such device\")."]


@pytest.mark.parametrize("kernel", [(2, ["loop1", "loop2"]), None], ids=["kernel-answers", "kernel-cannot-be-asked"])
def test_a_failed_query_that_is_not_enodev_is_still_a_failed_read(monkeypatch, capsys, kernel):
    # loop0's counters are N/A (ENODEV), loop2's query failed otherwise: one of the three devices is unread.
    stats = _counters("/dev/loop1") + [EPERM_LOOP2, SEED_ENODEV]
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, stats, kernel)
    assert code == statbtrfs.EXIT_FAILURE
    assert any(line.startswith("Could not read the device stats of 1 of the 3 devices of /mnt/a") for line in out)
    assert SPROUT_NOTE in out


NOT_READ = "Could not read the device stats of 1 of the 3 devices of /mnt/a"


@pytest.mark.parametrize("failed", [[EPERM_LOOP2, SEED_ENODEV], [SEED_ENODEV, EPERM_LOOP2]],
                         ids=["enodev-last", "enodev-first"])
def test_the_reason_is_the_failed_querys_own_line_naming_its_device_not_an_excused_enodev_line(monkeypatch, capsys,
                                                                                               failed):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, _counters("/dev/loop1") + failed, None)
    assert f"{NOT_READ}: ERROR: device stats ioctl failed on /dev/loop2: Operation not permitted." in out


def test_a_failed_query_with_no_line_of_its_own_gives_no_reason_not_a_counter_line(monkeypatch, capsys):
    # A device show lists that the device stats had no counters for yet (added as the commands ran): the reply's last
    # line is a counter.
    stats = _counters("/dev/loop0") + _counters("/dev/loop1")
    code, rows, out = _run(monkeypatch, capsys, EL7_REPLACING_SHOW, stats, (3, ["dm-0", "loop0", "loop1"]))
    assert code == statbtrfs.EXIT_FAILURE
    assert f"{NOT_READ}." in out


def test_an_excused_enodev_line_is_no_reason_either(monkeypatch, capsys):
    stats = _counters("/dev/loop1") + [ENODEV_LOOP2]
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, stats, None)
    assert code == statbtrfs.EXIT_FAILURE
    assert f"{NOT_READ}." in out


def test_a_failed_query_beside_a_device_with_errors_is_a_problem_first(monkeypatch, capsys):
    stats = _counters("/dev/loop1", write=3) + [EPERM_LOOP2, SEED_ENODEV]
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, stats, None)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert any(line.startswith("Could not read the device stats of 1 of the 3 devices of /mnt/a") for line in out)
    assert rows[0][3] == statbtrfs.color_error_count(3)


def test_parse_stats_enodev_names_the_devices_in_order():
    assert statbtrfs.parse_stats_enodev(["[/dev/a].write_io_errs 0", SEED_ENODEV,
                                         "ERROR: device stats ioctl failed on /dev/b c: No such device",
                                         "ERROR: device stats ioctl failed on /dev/d: Input/output error"]) == \
        ["/dev/loop0", "/dev/b c"]


def test_parse_stats_failures_gives_the_lines_of_the_queries_that_failed_otherwise_than_with_enodev():
    failed = "ERROR: device stats ioctl failed on /dev/d: Input/output error"
    assert statbtrfs.parse_stats_failures(["[/dev/a].write_io_errs 0", SEED_ENODEV, failed, EPERM_LOOP2,
                                           "ERROR: something else"]) == [failed, EPERM_LOOP2]


# --- the read again, when show, the device stats and the kernel's count disagree ----------------------------------
# A device added, removed or replaced as the commands run shows in some of them and not in the others. A replace's start
# measured on EL7: the kernel's count has the target and its list not yet (a median 1.2 ms, at most 218 ms with three
# statbtrfs loops beside it: the figures are in statbtrfs.py above REREAD_COUNT), and the device stats can run before
# the target exists, `filesystem show` after.

REPLACE_START_FALSE = (HEALTHY_SHOW, EL7_HIDDEN_STATS, (3, ["loop0", "loop1"]))
REPLACE_START_SETTLED = (EL7_REPLACING_SHOW, EL7_REPLACING_STATS, (3, ["dm-0", "loop0", "loop1"]))
STATS_BEFORE_THE_TARGET = (EL7_REPLACING_SHOW, EL7_HIDDEN_STATS, (3, ["dm-0", "loop0", "loop1"]))


@pytest.mark.parametrize("first", [REPLACE_START_FALSE, STATS_BEFORE_THE_TARGET],
                         ids=["kernel-count-above-its-list", "stats-without-the-target"])
def test_a_disagreement_that_the_second_read_does_not_repeat_is_nothing_missing_and_says_nothing(monkeypatch, capsys,
                                                                                                  first):
    events = []
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [first, REPLACE_START_SETTLED], events=events)
    assert code == statbtrfs.EXIT_OK
    assert "missing" not in rows[0][1]
    assert out == ["TABLE"]
    assert waits == [statbtrfs.REREAD_SECONDS]
    # each wait comes before the read it is for: a read again taken before the wait would see the same disagreement
    assert events == ["read", "wait", "read"]


@pytest.mark.parametrize("poll, expected_code, cell, note", [
    ((EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, (2, ["loop0"])), statbtrfs.EXIT_PROBLEMS,
     "/dev/loop0, /dev/loop1, 1 missing", "/mnt/a: btrfs has 1 of its 2 devices open: loop0."),
    (STATS_BEFORE_THE_TARGET, statbtrfs.EXIT_FAILURE, "/dev/mapper/target, /dev/loop0, /dev/loop1", NOT_READ + "."),
], ids=["kernel-count-above-its-list", "stats-without-the-target"])
def test_a_disagreement_that_stays_after_the_reads_again_is_counted(monkeypatch, capsys, poll, expected_code, cell,
                                                                    note):
    events = []
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [poll], events=events)
    assert code == expected_code
    assert rows[0][1] == cell
    assert note in out
    assert waits == [statbtrfs.REREAD_SECONDS] * statbtrfs.REREAD_COUNT
    assert events == ["read"] + ["wait", "read"] * statbtrfs.REREAD_COUNT


def test_the_second_read_is_the_one_counted_even_when_it_disagrees_otherwise(monkeypatch, capsys):
    # The first read has a count above the list, the second a stats query that failed: the second stands.
    first = (HEALTHY_SHOW, EL7_HIDDEN_STATS, (3, ["loop0", "loop1"]))
    second = (EL7_SPROUT_HIDDEN_SHOW, _counters("/dev/loop1") + [EPERM_LOOP2, SEED_ENODEV], (2, ["loop1", "loop2"]))
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [first, second])
    assert code == statbtrfs.EXIT_FAILURE
    assert not any("devices open" in line for line in out)
    assert any(line.startswith(NOT_READ) for line in out)
    assert waits == [statbtrfs.REREAD_SECONDS] * statbtrfs.REREAD_COUNT


STATS_STOPPED_AT_THE_FIRST = ["ERROR: device stats ioctl failed on /dev/mapper/target: No such device"]


def test_a_reply_with_no_counter_but_an_enodev_line_is_read_again_and_the_second_decides(monkeypatch, capsys):
    # btrfs-progs 6 stops at the first query that fails: the first device's, for a moment (a replace's target, measured
    # on kernel 6.1), and no counter is printed. The repeated read has them.
    stopped = (EL7_REPLACING_SHOW, STATS_STOPPED_AT_THE_FIRST, (3, ["dm-0", "loop0", "loop1"]))
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [stopped, REPLACE_START_SETTLED])
    assert code == statbtrfs.EXIT_OK
    assert out == ["TABLE"]
    assert waits == [statbtrfs.REREAD_SECONDS]


def test_a_reply_with_no_counter_but_an_enodev_line_that_stays_is_a_failed_read_that_quotes_its_last_line(
        monkeypatch, capsys):
    # Exit 2 and the N/A row as in 0.46, which printed no reason. The reply holds no counter line, so its last line is
    # btrfs's own words: here the "No such device" line itself.
    stopped = (EL7_REPLACING_SHOW, STATS_STOPPED_AT_THE_FIRST, (3, ["dm-0", "loop0", "loop1"]))
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [stopped])
    assert code == statbtrfs.EXIT_FAILURE
    assert rows[0][3:8] == ["N/A"] * 5
    assert ("Could not read the device stats of /mnt/a: ERROR: device stats ioctl failed on /dev/mapper/target: "
            "No such device.") in out
    assert waits == [statbtrfs.REREAD_SECONDS] * statbtrfs.REREAD_COUNT


def test_a_reply_with_no_counter_at_all_is_not_read_again(monkeypatch, capsys):
    # sudo refused the command, or btrfs failed: no device is known to be missing or unread, and a repeat gets the same
    # reply (a wait would only slow the run by 1.5 s).
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [(HEALTHY_SHOW, ["sudo: a password is required"], None)])
    assert code == statbtrfs.EXIT_FAILURE
    assert "Could not read the device stats of /mnt/a: sudo: a password is required." in out
    assert waits == []


def test_a_disagreement_is_read_again_by_dash_d_too(monkeypatch, capsys):
    # -d checks the filesystems it skips (scrubbed within the days) and shows one only when it has a problem.
    monkeypatch.setattr(statbtrfs.time, "time",
                        lambda: statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024") + 24 * 3600)
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [REPLACE_START_FALSE, REPLACE_START_SETTLED],
                                        argv=["-d", "7"], scrub=SCRUB_FINISHED_OK)
    assert code == statbtrfs.EXIT_OK
    assert rows == []
    assert waits == [statbtrfs.REREAD_SECONDS]
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [(EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, (2, ["loop0"]))],
                                        argv=["-d", "7"], scrub=SCRUB_FINISHED_OK)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1] == "/dev/loop0, /dev/loop1, 1 missing"
    assert waits == [statbtrfs.REREAD_SECONDS] * statbtrfs.REREAD_COUNT


def test_a_disagreement_is_read_again_by_dash_w_at_its_first_read(monkeypatch, capsys):
    code, rows, out, waits = _run_polls(monkeypatch, capsys, [REPLACE_START_FALSE, REPLACE_START_SETTLED],
                                        argv=["-w"], scrub=SCRUB_FINISHED_OK)
    assert code == statbtrfs.EXIT_OK
    assert "missing" not in rows[0][1]
    assert waits == [statbtrfs.REREAD_SECONDS]
