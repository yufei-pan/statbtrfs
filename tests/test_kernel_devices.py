"""A device btrfs does not have open, beside what `btrfs filesystem show` says, and the device stats read by their own
lines (0.49): a query that failed with ENODEV is N/A (EL7 keeps no counters for a sprout's seed device), one that failed
otherwise is a failed read, and a reply with no failed line is whole.

The kernel: from 5.6, the folders of /sys/fs/btrfs/<fsid>/devinfo/ less the links in devices/ (kernel_devices() then
says flagged, which is only that a wait is not needed); before (EL7) BTRFS_IOC_FS_INFO's num_devices less the links.
kernel_devices() answers (devices not open, the names of those open, flagged).

Real, measured on 2026-11-29 on EL7 (kernel 3.10.0-1160.119.1, btrfs-progs 4.9.1) and kernel 6.1 (btrfs-progs 6.2): the
`filesystem show` and `device stats` replies of the hidden states (EL7 and 6.1), the removed disks, the wiped 6.1 disk,
the healthy raid1 and the EL7 sprouts, the 6.1 sprout with its own device detached, and the kernel's answer beside each
(the folders below are the 6.1 ones as listed: devices/ and the folders of devinfo/). The EL7 replace's show is real
(the target as devid 0), and its stats are EL7's two-device reply from just before the target was listed. Made up from
them: the stats of the 6.1 detached and sprout
cases (EL7's zero counters, which 6.1 gave too), the second ENODEV line (no state gave two), the "Operation not
permitted" and "Input/output error" lines (no state gave them), the three-device sprout's stats with write errors or a
failed query on loop2, an ENODEV reply on a filesystem with no seed, and the "FS bytes used" figure (the same in each
show). A reply is stdout, then stderr, as statbtrfs reads it. How each is read again is test_second_read.py's."""
import errno
import os

import pytest

import statbtrfs
from fakes import SCRUB_NEVER, install_mounts, reply

real_kernel_devices = statbtrfs.kernel_devices
real_kernel_fs_info = getattr(statbtrfs, "kernel_fs_info", None)  # conftest replaces both for the other tests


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
# 6.1, the same raid1 after devid 2's loop device was detached with its node left (warm cache): devinfo/2 says missing.
DEB_DETACHED_SHOW = _show("3bc537eb-98a1-47ae-86b8-1995ea88d222", 2,
                          "devid    1 size 1.00GiB used 212.75MiB path /dev/loop0",
                          "devid    2 size 1.00GiB used 212.75MiB path /dev/loop1")
# 6.1, a scsi_debug disk removed while mounted: show marks it MISSING, the kernel still has it open.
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
EL7_REPLACING_STATS = _counters("/dev/loop0") + _counters("/dev/loop1")  # EL7's reply: no counters for the target yet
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
# 6.1, a sprout with two devices of its own in raid1 (seed loop0), mounted -o degraded after loop2 was detached with
# its node left: show lists all three, the kernel lists loop0 (the seed) and loop1, num_devices 2 (the count rule
# says 0 missing), and devinfo/3 says missing (0.48 showed it present: the deferred 6.1 sprout entry).
DEB_SPROUT_DETACHED_SHOW = _show("d3b2e5d9-8ebe-4ab7-8e6f-86064308ae00", 3,
                                 "devid    1 size 1.00GiB used 0.00B path /dev/loop0",
                                 "devid    2 size 1.00GiB used 960.00MiB path /dev/loop1",
                                 "devid    3 size 1.00GiB used 960.00MiB path /dev/loop2", label="sampleseed")
DEB_SPROUT_DETACHED_STATS = _counters("/dev/loop0") + _counters("/dev/loop1") + _counters("/dev/loop2")


# 6.1, a raid1 mounted -o degraded after devid 2's loop device was wiped while attached: btrfs-progs 6.2 marks the
# wiped device MISSING itself, and the kernel flags it too, as show says (the cold case).
DEB_WIPED_SHOW = _show("f4689ec3-4c81-4d1f-ac7a-5b4a56405691", 2,
                       "devid    1 size 1.00GiB used 212.75MiB path /dev/loop0",
                       "devid    2 size 0 used 0 path  MISSING")
DEB_WIPED_STATS = _counters("/dev/loop0") + _counters("devid:2")


def _run_polls(monkeypatch, capsys, polls, color="never", scrub=SCRUB_NEVER):
    """Run statbtrfs (main()) on /mnt/a. polls are (show, stats, kernel_devices() answer) for the filesystem's first
    read, second read and so on; the last repeats. A read is one batch of btrfs commands with device stats in it, and
    the kernel asked right after. Returns (exit code, the table rows, the output's lines, the waits, the reads)."""
    install_mounts(monkeypatch, statbtrfs, ["/dev/sdx /mnt/a btrfs rw 0 0"])
    reads, waits, rows = [0], [], []

    def poll():
        return polls[min(max(reads[0] - 1, 0), len(polls) - 1)]

    def execute_commands(commands):
        if any(command[1:3] == ["device", "stats"] for command in commands):
            reads[0] += 1
        show, stats, _ = poll()
        replies = {("btrfs", "filesystem", "show", "/mnt/a"): show, ("btrfs", "device", "stats", "/mnt/a"): stats,
                   ("btrfs", "scrub", "status", "/mnt/a"): scrub}
        return [reply(replies[tuple(command)]) for command in commands]

    monkeypatch.setattr(statbtrfs, "execute_commands", execute_commands)
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: poll()[2])
    monkeypatch.setattr(statbtrfs.time, "sleep", waits.append)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", color])
    return statbtrfs.main(), rows, capsys.readouterr().out.splitlines(), waits, reads[0]


def _run(monkeypatch, capsys, show, stats, kernel, color="never"):
    """_run_polls() with one answer for every read: (exit code, the table rows, the output's lines)."""
    code, rows, out, waits, reads = _run_polls(monkeypatch, capsys, [(show, stats, kernel)], color)
    return code, rows, out


# --- a device the kernel does not have open --------------------------------------------------------------------

@pytest.mark.parametrize("show, stats, kernel, note, waits", [
    (EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, (1, ["loop0"], False), "btrfs does not have 1 of its devices open (open: loop0).",
     [0.5]),
    (DEB_DETACHED_SHOW, EL7_HIDDEN_STATS, (1, ["loop0"], True), "btrfs does not have 1 of its devices open (open: loop0).",
     []),
    (EL7_SPROUT_HIDDEN_SHOW, EL7_SPROUT_HIDDEN_STATS, (1, ["loop1"], False),
     "btrfs does not have 1 of its devices open (open: loop1).", [0.5]),
    (DEB_SPROUT_DETACHED_SHOW, DEB_SPROUT_DETACHED_STATS, (1, ["loop0", "loop1"], True),
     "btrfs does not have 1 of its devices open (open: loop0, loop1).", []),
], ids=["el7-wiped", "6.1-detached", "el7-sprout-wiped", "6.1-sprout-detached"])
def test_a_device_shown_present_that_the_kernel_does_not_have_open_is_missing(monkeypatch, capsys, show, stats,
                                                                              kernel, note, waits):
    code, rows, out, got_waits, reads = _run_polls(monkeypatch, capsys, [(show, stats, kernel)])
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1].endswith(", 1 missing")
    assert f"/mnt/a: {note}" in out
    assert not any("Could not read the device stats" in line for line in out)
    # read twice (the second reading counts), after the wait only where the count is EL7's
    assert (reads, got_waits) == (2, waits)


@pytest.mark.parametrize("show, stats, kernel, cell", [
    (DEB_REMOVED_SHOW, DEB_REMOVED_STATS, (0, ["loop0", "sdb"], True), "/dev/loop0, 1 missing"),
    (EL7_REMOVED_SHOW, EL7_REMOVED_STATS, (0, ["loop0", "sdb"], False), "/dev/loop0, 1 missing"),
], ids=["6.1-marked-missing", "el7-some-devices-missing"])
def test_a_device_that_failed_while_mounted_is_counted_by_show_as_before(monkeypatch, capsys, show, stats, kernel,
                                                                         cell):
    # The kernel still has it open; show's count is the larger, and the kernel adds nothing to say.
    code, rows, out = _run(monkeypatch, capsys, show, stats, kernel)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1] == cell
    assert not any("devices open" in line for line in out)


@pytest.mark.parametrize("kernel", [(1, ["loop0"], True), (1, ["loop0"], False)], ids=["6.1-flag", "count"])
def test_a_device_that_show_and_the_kernel_agree_is_missing_gets_no_note_of_the_kernels(monkeypatch, capsys, kernel):
    # The cold case: show marks devid 2 MISSING, and the kernel says one is missing too. The kernel's note is for a
    # device only it knows is not open.
    code, rows, out, waits, reads = _run_polls(monkeypatch, capsys, [(DEB_WIPED_SHOW, DEB_WIPED_STATS, kernel)])
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1] == "/dev/loop0, 1 missing"
    assert out == ["TABLE", "/mnt/a: 1 of its devices missing."]
    assert waits == []  # the count says no more than show: nothing to wait for


def test_the_note_for_a_device_not_open_is_red_and_the_counters_note_is_plain(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, EL7_SPROUT_HIDDEN_STATS, (1, ["loop1"], False),
                           color="always")
    assert f"{statbtrfs.RED}/mnt/a: btrfs does not have 1 of its devices open (open: loop1).{statbtrfs.RESET}" in out
    assert "/mnt/a: error counters N/A for /dev/loop0 (btrfs answered \"No such device\")." in out


@pytest.mark.parametrize("show, stats, kernel", [
    (HEALTHY_SHOW, EL7_HIDDEN_STATS, (0, ["loop0", "loop1"], False)),
    (EL7_REPLACING_SHOW, EL7_REPLACING_STATS, (0, ["dm-0", "loop0", "loop1"], False)),
    (DEB_SPROUT_SHOW, EL7_HIDDEN_STATS, (0, ["loop0", "loop1"], True)),
    (EL7_REPLACING_SHOW, EL7_REPLACING_STATS, (0, ["dm-0", "loop0", "loop1"], True)),
], ids=["healthy", "el7-replace-running", "6.1-sprout", "6.1-replace-running"])
def test_every_device_open_says_nothing_new_and_is_read_once(monkeypatch, capsys, show, stats, kernel):
    code, rows, out, waits, reads = _run_polls(monkeypatch, capsys, [(show, stats, kernel)])
    assert code == statbtrfs.EXIT_OK
    assert "missing" not in rows[0][1]
    assert out == ["TABLE"]
    assert (reads, waits) == (1, [])


def test_where_the_kernel_cannot_be_asked_show_decides_and_nothing_is_said(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, None)
    assert code == statbtrfs.EXIT_OK  # as 0.46: the device is not known to be missing
    assert rows[0][1] == "/dev/loop0, /dev/loop1"
    assert out == ["TABLE"]


def test_the_first_mount_that_answers_is_read(monkeypatch):
    answers = {"/mnt/a": None, "/mnt/b": (0, ["loop0", "loop1"], True)}
    asked = []
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: asked.append(mount) or answers[mount])
    assert statbtrfs.read_kernel_devices({"mounts": ["/mnt/a", "/mnt/b"]}) == (0, ["loop0", "loop1"], True)
    assert asked == ["/mnt/a", "/mnt/b"]


# --- the ioctl and the folders -------------------------------------------------------------------------------------

FSID = "99efa5b1-66cc-461e-a263-aae144e66c0b"


def _fake_fs_info(monkeypatch, num_devices, fsid=FSID, error=None):
    def ioctl(fd, request, buf):
        assert request == statbtrfs.BTRFS_IOC_FS_INFO and len(buf) == 1024
        if error:
            raise OSError(error, os.strerror(error))
        buf[8:16] = num_devices.to_bytes(8, statbtrfs.sys.byteorder)
        buf[16:32] = bytes.fromhex(fsid.replace("-", ""))
    monkeypatch.setattr(statbtrfs.fcntl, "ioctl", ioctl)
    monkeypatch.setattr(statbtrfs, "kernel_fs_info", real_kernel_fs_info, raising=False)


def _sysfs(monkeypatch, tmp_path, opened, flags=None, fsid=FSID):
    """/sys/fs/btrfs/<fsid> under tmp_path: devices/<name> for each name opened, and with flags ({devid: '0' or '1'})
    devinfo/<devid>/missing, as kernels from 5.6 have it."""
    folder = tmp_path / "sys" / fsid
    (folder / "devices").mkdir(parents=True)
    for name in opened:
        (folder / "devices" / name).mkdir()
    for devid, flag in (flags or {}).items():
        (folder / "devinfo" / devid).mkdir(parents=True)
        (folder / "devinfo" / devid / "missing").write_text(f"{flag}\n")
    monkeypatch.setattr(statbtrfs, "SYS_FS_BTRFS", str(tmp_path / "sys"))
    return folder


# The 6.1 folders as listed on 2026-11-29: num_devices, devices/, devinfo/<devid>/missing (written, never read).
@pytest.mark.parametrize("num_devices, opened, flags, expected", [
    (2, ["loop0"], {"1": "0", "2": "1"}, (1, ["loop0"], True)),
    (2, ["loop0"], {"1": "0", "2": "0"}, (1, ["loop0"], True)),
    (2, ["loop0", "loop1"], {"1": "0", "2": "0", "3": "1"}, (1, ["loop0", "loop1"], True)),
    (1, ["loop0", "loop1"], {"1": "0", "2": "0"}, (0, ["loop0", "loop1"], True)),
    (3, ["dm-0", "loop0", "loop1"], {"0": "0", "1": "0", "2": "0"}, (0, ["dm-0", "loop0", "loop1"], True)),
], ids=["detached-device", "device-back-and-flag-cleared-by-a-scan", "sprout-with-its-own-device-detached",
        "sprout-healthy", "replace-target"])
def test_kernel_devices_counts_devinfos_folders_less_the_links_where_devinfo_is(monkeypatch, tmp_path, num_devices,
                                                                                opened, flags, expected):
    # Kernel 6.1 clears the missing flag when a scan sees a degraded raid1's second disk again, without opening it:
    # devid 2 has flag 0 and no link in devices/ (the real folders of that state), and is still not open. The sprout's
    # seed (devid 1) has a folder and a link, its own detached device (devid 3) a folder and no link, where num_devices
    # 2 less the 2 links says none. A replace's target is devid 0, with a link.
    _sysfs(monkeypatch, tmp_path, opened, flags)
    _fake_fs_info(monkeypatch, num_devices)
    assert real_kernel_devices(str(tmp_path)) == expected


@pytest.mark.parametrize("num_devices, opened, expected", [
    (2, ["loop0"], (1, ["loop0"], False)),
    (2, ["loop0", "loop1"], (0, ["loop0", "loop1"], False)),
    (1, ["loop1"], (0, ["loop1"], False)),
    (1, ["loop0", "loop1"], (0, ["loop0", "loop1"], False)),
], ids=["hidden", "healthy", "sprout", "seeds-listed"])
def test_kernel_devices_counts_num_devices_less_the_list_where_there_is_no_devinfo(monkeypatch, tmp_path,
                                                                                   num_devices, opened, expected):
    # EL7: no devinfo folder. A list longer than the count (seeds listed) is nothing missing, never below 0.
    _sysfs(monkeypatch, tmp_path, opened)
    _fake_fs_info(monkeypatch, num_devices)
    assert real_kernel_devices(str(tmp_path)) == expected


def test_the_names_of_the_devices_open_are_sorted_whatever_order_the_folder_lists_them(monkeypatch, tmp_path):
    folder = _sysfs(monkeypatch, tmp_path, ["loop0", "loop1", "sdb1"], {"1": "0", "2": "0", "3": "0"})
    _fake_fs_info(monkeypatch, 3)
    real_listdir = os.listdir
    monkeypatch.setattr(statbtrfs.os, "listdir",
                        lambda path: sorted(real_listdir(path), reverse=str(path) == str(folder / "devices")))
    assert real_kernel_devices(str(tmp_path)) == (0, ["loop0", "loop1", "sdb1"], True)


def test_a_link_with_no_folder_yet_or_any_more_is_not_counted_missing_and_never_below_zero(monkeypatch, tmp_path):
    # A device added links first and gets its folder after, a removed one loses its link first: devices/ is read first,
    # so a device that went between the two readings is one link too many, not a device missing.
    _sysfs(monkeypatch, tmp_path, ["loop0", "loop1"], {"1": "0"})
    _fake_fs_info(monkeypatch, 2)
    assert real_kernel_devices(str(tmp_path)) == (0, ["loop0", "loop1"], True)


@pytest.mark.parametrize("case", ["no-folder", "ioctl-fails", "mount-does-not-open"])
def test_kernel_devices_is_none_where_the_kernel_cannot_be_asked(monkeypatch, tmp_path, case):
    (tmp_path / "sys").mkdir()
    monkeypatch.setattr(statbtrfs, "SYS_FS_BTRFS", str(tmp_path / "sys"))
    _fake_fs_info(monkeypatch, 2, error=errno.ENOTTY if case == "ioctl-fails" else None)
    mount = str(tmp_path / "gone") if case == "mount-does-not-open" else str(tmp_path)
    assert real_kernel_devices(mount) is None


def test_the_fs_info_request_is_btrfs_ioctl_31_of_1024_bytes_read():
    # _IOR(BTRFS_IOCTL_MAGIC 0x94, 31, struct btrfs_ioctl_fs_info_args), 1024 bytes
    assert statbtrfs.BTRFS_IOC_FS_INFO == (2 << 30) | (1024 << 16) | (0x94 << 8) | 31


# --- the device stats, by their own lines -------------------------------------------------------------------------
# The kernel answers ENODEV for a device it does not know or keeps no counters of (EL7: a sprout's seed device). Such
# a query is N/A, whether the kernel could be asked for its count or not; any other failed query is a failed read; a
# reply with no failed line is whole, however many devices show lists.

SPROUT_NOTE = "/mnt/a: error counters N/A for /dev/loop0 (btrfs answered \"No such device\")."
ENODEV_LOOP2 = "ERROR: device stats ioctl failed on /dev/loop2: No such device"
EPERM_LOOP2 = "ERROR: device stats ioctl failed on /dev/loop2: Operation not permitted"
NOT_READ = "Could not read the device stats of /mnt/a"


@pytest.mark.parametrize("kernel", [(0, ["loop1"], False), None], ids=["kernel-answers", "kernel-cannot-be-asked"])
def test_a_healthy_el7_sprout_is_not_a_failure_for_its_seeds_stats(monkeypatch, capsys, kernel):
    code, rows, out, waits, reads = _run_polls(monkeypatch, capsys, [(EL7_SPROUT_SHOW, EL7_SPROUT_STATS, kernel)])
    assert code == statbtrfs.EXIT_OK  # 0.47: 2, "Could not read the device stats of 1 of the 2 devices"
    assert rows[0][1] == "/dev/loop0, /dev/loop1"
    assert out == ["TABLE", SPROUT_NOTE]
    # the ENODEV line is read again once (it can be a moment of a device change), with no wait
    assert (reads, waits) == (2, [])


@pytest.mark.parametrize("kernel", [(0, ["dm-0"], False), None], ids=["kernel-answers", "kernel-cannot-be-asked"])
def test_an_el7_sprout_still_shows_its_own_devices_errors(monkeypatch, capsys, kernel):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_ERRORS_SHOW, EL7_SPROUT_ERRORS_STATS, kernel)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][3:5] == [statbtrfs.color_error_count(16), statbtrfs.color_error_count(2)]
    assert SPROUT_NOTE in out
    assert not any("Could not read the device stats" in line for line in out)


def test_every_device_whose_query_failed_with_enodev_is_named_and_excused(monkeypatch, capsys):
    stats = _counters("/dev/loop1") + [ENODEV_LOOP2, SEED_ENODEV]
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, stats, (0, ["loop1", "loop2"], False))
    assert code == statbtrfs.EXIT_OK
    assert out == ["TABLE", "/mnt/a: error counters N/A for /dev/loop2, /dev/loop0 "
                            "(btrfs answered \"No such device\")."]


def test_an_enodev_failure_is_excused_with_no_seed_too(monkeypatch, capsys):
    # Not a seed's: btrfs does not know the device, or keeps no counters of it.
    stats = _counters("/dev/loop0") + ["ERROR: device stats ioctl failed on /dev/loop1: No such device"]
    code, rows, out = _run(monkeypatch, capsys, HEALTHY_SHOW, stats, (0, ["loop0", "loop1"], False))
    assert code == statbtrfs.EXIT_OK
    assert out == ["TABLE", "/mnt/a: error counters N/A for /dev/loop1 (btrfs answered \"No such device\")."]


@pytest.mark.parametrize("kernel", [(0, ["loop1", "loop2"], False), None],
                         ids=["kernel-answers", "kernel-cannot-be-asked"])
def test_a_failed_query_that_is_not_enodev_is_still_a_failed_read(monkeypatch, capsys, kernel):
    # loop0's counters are N/A (ENODEV), loop2's query failed otherwise: its errors are not known.
    stats = _counters("/dev/loop1") + [EPERM_LOOP2, SEED_ENODEV]
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, stats, kernel)
    assert code == statbtrfs.EXIT_FAILURE
    assert any(line.startswith(NOT_READ) for line in out)
    assert SPROUT_NOTE in out


@pytest.mark.parametrize("failed", [[EPERM_LOOP2, SEED_ENODEV], [SEED_ENODEV, EPERM_LOOP2]],
                         ids=["enodev-last", "enodev-first"])
def test_the_reason_is_the_failed_querys_own_line_naming_its_device_not_an_excused_enodev_line(monkeypatch, capsys,
                                                                                               failed):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, _counters("/dev/loop1") + failed, None)
    assert f"{NOT_READ}: ERROR: device stats ioctl failed on /dev/loop2: Operation not permitted." in out


@pytest.mark.parametrize("show, stats", [
    (EL7_REPLACING_SHOW, _counters("/dev/loop0") + _counters("/dev/loop1")),
    (EL7_SPROUT_HIDDEN_SHOW, _counters("/dev/loop1") + [ENODEV_LOOP2]),
], ids=["no-line", "an-enodev-line"])
def test_a_reply_short_of_shows_list_with_no_failed_query_is_whole(monkeypatch, capsys, show, stats):
    # 0.47 and 0.48 counted it against show's list ("Could not read the device stats of 1 of the 3 devices", exit 2):
    # a device added as the commands ran, not yet there for device stats, or a seed that EL7 left out of the reply. The
    # reply's own lines say no query failed (an ENODEV line is N/A, a seed's or a device btrfs does not know).
    code, rows, out = _run(monkeypatch, capsys, show, stats, None)
    assert code == statbtrfs.EXIT_OK
    assert not any("Could not read the device stats" in line for line in out)


@pytest.mark.parametrize("failed", [[EPERM_LOOP2, ENODEV_LOOP2], [ENODEV_LOOP2, EPERM_LOOP2]],
                         ids=["enodev-last", "enodev-first"])
def test_with_no_counter_the_reason_is_the_failed_querys_line_not_an_enodev_line(monkeypatch, capsys, failed):
    # No counter at all (btrfs-progs 6 stops at the first failed query): the line of the query that failed otherwise
    # is the reason, whichever of the two comes last.
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, failed, None)
    assert code == statbtrfs.EXIT_FAILURE
    assert f"{NOT_READ}: ERROR: device stats ioctl failed on /dev/loop2: Operation not permitted." in out


def test_a_failed_query_beside_a_device_with_errors_is_a_problem_first(monkeypatch, capsys):
    stats = _counters("/dev/loop1", write=3) + [EPERM_LOOP2, SEED_ENODEV]
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_HIDDEN_SHOW, stats, None)
    assert code == statbtrfs.EXIT_PROBLEMS
    assert any(line.startswith(NOT_READ) for line in out)
    assert rows[0][3] == statbtrfs.color_error_count(3)


def test_a_reply_with_no_counter_but_an_enodev_line_that_stays_is_a_failed_read_that_quotes_its_last_line(
        monkeypatch, capsys):
    # btrfs-progs 6 stops at the first query that fails: no counter. Exit 2 and the N/A row as in 0.46, which printed no
    # reason. The reply holds no counter line, so its last line is btrfs's own words: here the "No such device" line.
    stopped = (EL7_REPLACING_SHOW, ["ERROR: device stats ioctl failed on /dev/mapper/target: No such device"],
               (0, ["dm-0", "loop0", "loop1"], True))
    code, rows, out, waits, reads = _run_polls(monkeypatch, capsys, [stopped])
    assert code == statbtrfs.EXIT_FAILURE
    assert rows[0][3:8] == ["N/A"] * 5
    assert ("Could not read the device stats of /mnt/a: ERROR: device stats ioctl failed on /dev/mapper/target: "
            "No such device.") in out
    assert (reads, waits) == (2, [])


def test_parse_stats_enodev_names_the_devices_in_order_an_empty_name_too():
    assert statbtrfs.parse_stats_enodev(["[/dev/a].write_io_errs 0", SEED_ENODEV,
                                         "ERROR: device stats ioctl failed on /dev/b c: No such device",
                                         "ERROR: device stats ioctl failed on : No such device",
                                         "ERROR: device stats ioctl failed on /dev/d: Input/output error"]) == \
        ["/dev/loop0", "/dev/b c", ""]


def test_parse_stats_failures_gives_the_lines_of_the_queries_that_failed_otherwise_than_with_enodev():
    failed = "ERROR: device stats ioctl failed on /dev/d: Input/output error"
    assert statbtrfs.parse_stats_failures(["[/dev/a].write_io_errs 0", SEED_ENODEV, failed, EPERM_LOOP2,
                                           "ERROR: device stats ioctl failed on : No such device",
                                           "ERROR: something else"]) == [failed, EPERM_LOOP2]
