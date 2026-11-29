"""A device btrfs does not have open, counted from the kernel (0.48): BTRFS_IOC_FS_INFO's num_devices against
/sys/fs/btrfs/<fsid>/devices/, beside what `btrfs filesystem show` says; and a seed's device stats on EL7.

The `filesystem show` and `device stats` replies are real ones, from EL7 (kernel 3.10.0-1160.119.1, btrfs-progs
4.9.1) and kernel 6.1 (btrfs-progs 6.2), 2026-11-29, with what the kernel counted and listed for each beside them.
A reply is stdout, then stderr, as statbtrfs reads it."""
import errno
import os

import pytest

import statbtrfs
from fakes import SCRUB_NEVER, install_status

real_kernel_devices = statbtrfs.kernel_devices


def _counters(device, write=0, read=0, flush=0, corruption=0, generation=0):
    return [f"[{device}].write_io_errs    {write}", f"[{device}].read_io_errs     {read}",
            f"[{device}].flush_io_errs    {flush}", f"[{device}].corruption_errs  {corruption}",
            f"[{device}].generation_errs  {generation}"]


def _show(uuid, total, *devid_lines, label="b048", tail=("",)):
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
                           "devid    0 size 1.00GiB used 420.75MiB path /dev/mapper/b048rep",
                           "devid    1 size 1.00GiB used 660.75MiB path /dev/loop0",
                           "devid    2 size 1.00GiB used 660.75MiB path /dev/loop1")
EL7_REPLACING_STATS = _counters("/dev/mapper/b048rep") + _counters("/dev/loop0") + _counters("/dev/loop1")
# EL7, a sprout (seed loop0, its own loop1) mounted again: show counts the seed, the kernel does not and lists loop1
# only, and the seed's device stats query fails with ENODEV.
EL7_SPROUT_SHOW = _show("60d8b966-3fa5-428c-8664-45998d236894", 2,
                        "devid    1 size 1.00GiB used 222.38MiB path /dev/loop0",
                        "devid    2 size 1.00GiB used 288.00MiB path /dev/loop1", label="b048seed")
SEED_ENODEV = "ERROR: device stats ioctl failed on /dev/loop0: No such device"
EL7_SPROUT_STATS = _counters("/dev/loop1") + [SEED_ENODEV]
# EL7, a sprout whose own device (a dm device switched to the error target) took write errors.
EL7_SPROUT_ERRORS_SHOW = _show("e6df0953-7030-4943-8f18-633dc7aa26e8", 2,
                               "devid    1 size 1.00GiB used 222.38MiB path /dev/loop0",
                               "devid    2 size 1.00GiB used 288.00MiB path /dev/mapper/b048sp", label="b048seed")
EL7_SPROUT_ERRORS_STATS = _counters("/dev/mapper/b048sp", write=16, read=2) + [SEED_ENODEV]
# EL7, a sprout with two devices of its own in raid1, mounted -o degraded after loop2 was wiped while attached.
EL7_SPROUT_HIDDEN_SHOW = _show("dba76867-50b3-4c19-b266-2d29851fc719", 3,
                               "devid    1 size 1.00GiB used 0.00B path /dev/loop0",
                               "devid    2 size 1.00GiB used 448.00MiB path /dev/loop1",
                               "devid    3 size 1.00GiB used 656.00MiB path /dev/loop2", label="b048seed")
EL7_SPROUT_HIDDEN_STATS = _counters("/dev/loop1") + _counters("/dev/loop2") + [SEED_ENODEV]
# 6.1, a sprout mounted again: the kernel lists the seed too, and keeps its counters.
DEB_SPROUT_SHOW = _show("b249bfa1-30a1-4bf3-a58b-023e5ec8e09c", 2,
                        "devid    1 size 1.00GiB used 222.38MiB path /dev/loop0",
                        "devid    2 size 1.00GiB used 400.00MiB path /dev/loop1", label="b048seed")


def _run(monkeypatch, capsys, show, stats, kernel):
    """Run statbtrfs on /mnt/a with these replies and kernel_devices() answers (one value, or a list served in turn):
    (exit code, the table rows, the output's lines)."""
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (show, stats, SCRUB_NEVER)})
    answers = list(kernel) if isinstance(kernel, list) else None
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: answers.pop(0) if answers is not None else kernel)
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never"])
    return statbtrfs.main(), rows, capsys.readouterr().out.splitlines()


# --- a device the kernel does not have open --------------------------------------------------------------------

@pytest.mark.parametrize("show, stats, kernel, note", [
    (EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, (2, ["loop0"]), "/mnt/a: btrfs has 1 of its 2 devices open (loop0)."),
    (DEB_DETACHED_SHOW, EL7_HIDDEN_STATS, (2, ["loop0"]), "/mnt/a: btrfs has 1 of its 2 devices open (loop0)."),
    (EL7_SPROUT_HIDDEN_SHOW, EL7_SPROUT_HIDDEN_STATS, (2, ["loop1"]),
     "/mnt/a: btrfs has 1 of its 2 devices open (loop1)."),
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


@pytest.mark.parametrize("show, stats, kernel", [
    (HEALTHY_SHOW, EL7_HIDDEN_STATS, (2, ["loop0", "loop1"])),
    (EL7_REPLACING_SHOW, EL7_REPLACING_STATS, (3, ["dm-0", "loop0", "loop1"])),
    (DEB_SPROUT_SHOW, EL7_HIDDEN_STATS, (1, ["loop0", "loop1"])),
], ids=["healthy", "el7-replace-running", "6.1-sprout"])
def test_every_device_open_says_nothing_new(monkeypatch, capsys, show, stats, kernel):
    code, rows, out = _run(monkeypatch, capsys, show, stats, kernel)
    assert code == statbtrfs.EXIT_OK
    assert "missing" not in rows[0][1]
    assert out == ["TABLE"]


def test_where_the_kernel_cannot_be_asked_show_decides_and_nothing_is_said(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, None)
    assert code == statbtrfs.EXIT_OK  # as 0.47: the device is not known to be missing
    assert rows[0][1] == "/dev/loop0, /dev/loop1"
    assert out == ["TABLE"]


# --- one read again, when the count is above the list ---------------------------------------------------------

def test_a_count_above_the_list_that_the_second_read_does_not_repeat_is_not_missing(monkeypatch, capsys):
    # A device removed between FS_INFO and the folder's read: the second read has both at the new number.
    code, rows, out = _run(monkeypatch, capsys, HEALTHY_SHOW, EL7_HIDDEN_STATS, [(3, ["loop0", "loop1"]),
                                                                                  (2, ["loop0", "loop1"])])
    assert code == statbtrfs.EXIT_OK
    assert out == ["TABLE"]


def test_a_count_above_the_list_that_the_second_read_repeats_is_missing(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_HIDDEN_SHOW, EL7_HIDDEN_STATS, [(2, ["loop0"]), (2, ["loop0"])])
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][1] == "/dev/loop0, /dev/loop1, 1 missing"


def test_the_first_mount_that_answers_is_read(monkeypatch):
    answers = {"/mnt/a": None, "/mnt/b": (2, ["loop0", "loop1"])}
    asked = []
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: asked.append(mount) or answers[mount])
    assert statbtrfs.read_kernel_devices({"mounts": ["/mnt/a", "/mnt/b"]}) == (2, ["loop0", "loop1"])
    assert asked == ["/mnt/a", "/mnt/b"]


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


# --- a seed's device stats on EL7 --------------------------------------------------------------------------------

def test_a_healthy_el7_sprout_is_not_a_failure_for_its_seeds_stats(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_SHOW, EL7_SPROUT_STATS, (1, ["loop1"]))
    assert code == statbtrfs.EXIT_OK  # 0.47: 2, "Could not read the device stats of 1 of the 2 devices"
    assert rows[0][1] == "/dev/loop0, /dev/loop1"
    assert out == ["TABLE", "/mnt/a: error counters N/A for the seed device /dev/loop0 (this kernel keeps none)."]


def test_an_el7_sprout_still_shows_its_own_devices_errors(monkeypatch, capsys):
    code, rows, out = _run(monkeypatch, capsys, EL7_SPROUT_ERRORS_SHOW, EL7_SPROUT_ERRORS_STATS, (1, ["dm-0"]))
    assert code == statbtrfs.EXIT_PROBLEMS
    assert rows[0][3:5] == [statbtrfs.color_error_count(16), statbtrfs.color_error_count(2)]
    assert "/mnt/a: error counters N/A for the seed device /dev/loop0 (this kernel keeps none)." in out
    assert not any("Could not read the device stats" in line for line in out)


@pytest.mark.parametrize("show, stats, kernel, unread", [
    # More ENODEV failures (loop2, loop0) than show counts seeds (3 less 2): which is the seed is not known.
    (EL7_SPROUT_HIDDEN_SHOW, _counters("/dev/loop1") + ["ERROR: device stats ioctl failed on /dev/loop2: No such "
                                                         "device", SEED_ENODEV], (2, ["loop1", "loop2"]), "2 of the 3"),
    # A failure that is not ENODEV is not a seed's.
    (EL7_SPROUT_SHOW, _counters("/dev/loop1") + ["ERROR: device stats ioctl failed on /dev/loop0: Operation not "
                                                  "permitted"], (1, ["loop1"]), "1 of the 2"),
], ids=["more-than-the-seeds", "not-enodev"])
def test_only_enodev_failures_no_more_than_the_seeds_are_seeds(monkeypatch, capsys, show, stats, kernel, unread):
    code, rows, out = _run(monkeypatch, capsys, show, stats, kernel)
    assert code == statbtrfs.EXIT_FAILURE
    assert any(line.startswith(f"Could not read the device stats of {unread} devices of /mnt/a") for line in out)
    assert not any("seed" in line for line in out)


def test_with_no_seed_an_enodev_failure_stays_a_failure(monkeypatch, capsys):
    stats = _counters("/dev/loop0") + ["ERROR: device stats ioctl failed on /dev/loop1: No such device"]
    code, rows, out = _run(monkeypatch, capsys, HEALTHY_SHOW, stats, (2, ["loop0", "loop1"]))
    assert code == statbtrfs.EXIT_FAILURE
    assert not any("seed" in line for line in out)


def test_parse_stats_enodev_names_the_devices_in_order():
    assert statbtrfs.parse_stats_enodev(["[/dev/a].write_io_errs 0", SEED_ENODEV,
                                         "ERROR: device stats ioctl failed on /dev/b c: No such device",
                                         "ERROR: device stats ioctl failed on /dev/d: Input/output error"]) == \
        ["/dev/loop0", "/dev/b c"]
