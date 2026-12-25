"""Run as root, a read takes a filesystem's devices, counters and bytes used from the kernel where a mount of it opens
(0.53): BTRFS_IOC_FS_INFO, DEV_INFO, GET_DEV_STATS and SPACE_INFO, calls that `btrfs filesystem show` and `btrfs device
stats` make themselves too, so no btrfs process can abort there. `btrfs scrub status` stays a command (the last scrub
is only in btrfs-progs' own status file). A filesystem none of whose mounts opens is read through show and device stats, as
before; so is every filesystem behind the per-command sudo fallback, whatever the kernel would answer a user: a user's
open of a device node can't tell a node that is there from one with no disk behind it, which show tells as missing for
root (the commands and their rules are 0.52's there, pinned here and by the rest of the suite).

The kernel is faked at the calls statbtrfs makes (fakes.FakeKernel: os.open of a mount or a device, the ioctl). Its
answers are the shape of the real ones (measured on EL7, kernel 3.10.0-1160.119.1, and on 6.1); the devices, counters
and sizes are made up."""
import errno
import os
import types

import pytest

import statbtrfs
from fakes import (GiB, IOC, NO_ERRORS, SCRUB_FAILED_LOCKED_WARNING, SCRUB_FINISHED_OK, FakeKernel, install_command_map,
                   install_mounts, make_show, make_stats, uuid_for)
from test_filesystems import Replies
from test_second_read import REFUSED, SHOW_ABORT_REAL, STATS_ABORT_REAL

FSID = uuid_for(1)
RAID1 = {1: ("/dev/loop0", NO_ERRORS), 2: ("/dev/loop1", NO_ERRORS)}


def _run(monkeypatch, capsys, tmp_path, kernel, replies=None, states=(), argv=(), sudo=False, kernel_devices=None):
    """main() on the mounts of kernel (a FakeKernel, installed here), as root or behind the per-command sudo fallback.
    replies: {command: [reply, ...]} in turn, the last repeating; `btrfs scrub status` is SCRUB_FINISHED_OK unless
    given. states: the kernel's devices ({fsid: {devid: ...}}) from the second read on, one a read: each is set when a
    batch with a `btrfs scrub status` has run (every read's batch holds one; discovery's `filesystem show` batch for a
    mount the kernel can't be asked about does not use one up). kernel_devices: kernel_devices()'s answer (None: can't
    be asked, as conftest has it). Returns a namespace: code, rows, out (the output's lines), commands (each batch's
    commands), waits."""
    mounts = sorted(kernel.mounts) + sorted(kernel.closed)
    install_mounts(monkeypatch, statbtrfs, [f"/dev/sdx {mount} btrfs rw 0 0" for mount in mounts])
    kernel.install(monkeypatch, tmp_path)
    mapping = {("btrfs", "scrub", "status", mount): [SCRUB_FINISHED_OK] for mount in mounts}
    mapping.update(replies or {})
    command_map = Replies(mapping)
    run = types.SimpleNamespace(rows=[], commands=[], waits=[])
    states = list(states)

    def execute_commands(commands):
        run.commands.append([command[1:] for command in commands])
        replies = command_map.execute_commands(commands)
        if states and any(command[1:3] == ["scrub", "status"] for command in commands):
            kernel.devices = states.pop(0)
        return replies

    install_command_map(monkeypatch, command_map, statbtrfs)
    monkeypatch.setattr(statbtrfs, "execute_commands", execute_commands)
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: kernel_devices)
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: None)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", sudo)
    monkeypatch.setattr(statbtrfs.time, "sleep", run.waits.append)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None, **k: run.rows.extend(rows) or "T")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    run.code = statbtrfs.main()
    run.out = capsys.readouterr().out.splitlines()
    return run


def _notes(run):
    return [line for line in run.out if line != "T"]


SCRUB_STATUS = ["scrub", "status", "/mnt/a"]
SHOW, STATS = ["filesystem", "show", "/mnt/a"], ["device", "stats", "/mnt/a"]
# What show and device stats say of a filesystem the kernel is not asked about: one device, /dev/sdb, 3 GiB used.
SDB_REPLIES = {("btrfs", "filesystem", "show", "/mnt/a"): [make_show(FSID, "/dev/sdb", used="3.00GiB")],
               ("btrfs", "device", "stats", "/mnt/a"): [make_stats("/dev/sdb")]}
BTRFS_ERROR = ["ERROR: not a btrfs filesystem: /mnt/a"]  # a failure of btrfs's own, which root can get


# --- the commands a read makes --------------------------------------------------------------------------------------

def test_run_as_root_where_the_kernel_answers_a_read_runs_btrfs_scrub_status_only(monkeypatch, capsys, tmp_path):
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}))
    assert (run.code, run.commands) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]]), run.out
    assert run.rows == [["/mnt/a", "/dev/loop0, /dev/loop1", "1.00GiB", "0", "0", "0", "0", "0", "finished",
                         "Thu May  2 09:56:55 2024", "17.00MiB/s", "10.00GiB", "OK"]]
    assert _notes(run) == []


@pytest.mark.parametrize("show, stats", [(SHOW_ABORT_REAL, STATS_ABORT_REAL), (BTRFS_ERROR, BTRFS_ERROR), ([], [])],
                         ids=["aborted", "btrfs-error", "empty"])
def test_run_as_root_show_and_device_stats_that_would_fail_are_not_asked(monkeypatch, capsys, tmp_path, show, stats):
    # What show and device stats answered under back-to-back device adds on EL7 (an abort), or a failure of their own
    # (as root, no sudo refuses), or nothing: the row is whole, and neither command ran.
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [show], ("btrfs", "device", "stats", "/mnt/a"): [stats]}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}), replies)
    assert (run.code, run.commands, [row[1:8] for row in run.rows], _notes(run)) == (
        statbtrfs.EXIT_OK, [[SCRUB_STATUS]], [["/dev/loop0, /dev/loop1", "1.00GiB", "0", "0", "0", "0", "0"]], []), run.out


def test_behind_the_sudo_fallback_a_read_is_0_52s_whatever_the_kernel_would_answer(monkeypatch, capsys, tmp_path):
    # The kernel answers the discovery's FS_INFO and nothing else: the row is show's and device stats' (one device,
    # /dev/sdb, not the kernel's two), and the commands are 0.52's three, in its order.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1})
    run = _run(monkeypatch, capsys, tmp_path, kernel, SDB_REPLIES, sudo=True)
    assert (run.code, run.commands) == (statbtrfs.EXIT_OK, [[SHOW, STATS, SCRUB_STATUS]]), run.out
    assert [row[1:3] for row in run.rows] == [["/dev/sdb", "3.00GiB"]]
    assert _notes(run) == []
    assert {name for _mount, name, _devid in kernel.calls} == {"FS_INFO"}  # discovery's; none of a read's own


def test_behind_the_sudo_fallback_a_kernel_that_would_say_a_device_is_gone_is_not_asked(monkeypatch, capsys, tmp_path):
    # A node a user's open can't judge (EACCES, as for any node that is there) and a disk that is gone behind a node
    # that is left (ENXIO for root): only show, which opens the node as root, tells; so no kernel reading for a user.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, nodes={"/dev/loop1": errno.EACCES})
    show = make_show(FSID, "/dev/loop0", "/dev/loop1")
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [show[:3] + ["\tdevid    2 size 0 used 0 path  MISSING"]],
               ("btrfs", "device", "stats", "/mnt/a"): [make_stats("/dev/loop0")]}
    run = _run(monkeypatch, capsys, tmp_path, kernel, replies, sudo=True)
    assert (run.code, [row[1] for row in run.rows]) == (statbtrfs.EXIT_PROBLEMS, ["/dev/loop0, 1 missing"]), run.out
    assert _notes(run) == ["/mnt/a: 1 of its devices missing."]
    assert not [call for call in kernel.calls if call[1] in ("DEV_INFO", "GET_DEV_STATS", "SPACE_INFO")]
    # The premise, checked: asked (kernel_reading does not look at USE_SUDO; read_kernel_reading does), the kernel would
    # say a device is gone, so the calls check above is what shows that it was not asked.
    assert statbtrfs.kernel_reading("/mnt/a").missing == 1


def test_behind_a_sudo_that_refuses_everything_no_row_is_shown_and_nothing_is_asked_again(monkeypatch, capsys, tmp_path):
    # 0.52: show, device stats and scrub status, each refused: "Could not fetch complete info", exit 2, one batch.
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [REFUSED], ("btrfs", "device", "stats", "/mnt/a"): [REFUSED],
               ("btrfs", "scrub", "status", "/mnt/a"): [REFUSED]}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}), replies, sudo=True)
    assert (run.code, run.commands, run.waits, run.rows) == (
        statbtrfs.EXIT_FAILURE, [[SHOW, STATS, SCRUB_STATUS]], [], []), run.out
    assert _notes(run) == ["Could not fetch complete info for /mnt/a: sudo: a password is required. Skipping..."]


def test_the_kernel_is_asked_for_a_reading_only_as_root(monkeypatch, tmp_path):
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}).install(monkeypatch, tmp_path)
    fs = {"uuid": FSID, "mounts": ["/mnt/a"]}
    monkeypatch.setattr(statbtrfs, "USE_SUDO", True)
    assert statbtrfs.read_kernel_reading(fs) is None and kernel.calls == []
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    assert statbtrfs.read_kernel_reading(fs).paths == ["/dev/loop0", "/dev/loop1"]


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_a_filesystem_none_of_whose_mounts_opens_is_read_through_show_and_device_stats_as_before(monkeypatch, capsys,
                                                                                                 tmp_path, sudo):
    # /mnt/a is closed: the kernel can't be asked (as root only with a security module in the way), so show asks at
    # discovery and the three commands run, as in 0.52.
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({}, closed=["/mnt/a"]), SDB_REPLIES, sudo=sudo)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.commands == [[SHOW], [SHOW, STATS, SCRUB_STATUS]]
    assert [row[1:3] for row in run.rows] == [["/dev/sdb", "3.00GiB"]]
    assert _notes(run) == []


def test_one_batch_holds_the_scrub_status_of_each_filesystem_and_show_and_stats_of_one_the_kernel_cannot_read(
        monkeypatch, capsys, tmp_path):
    # /mnt/a opens, /mnt/b does not: one batch, each reply to its own filesystem.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, closed=["/mnt/b"])
    replies = {("btrfs", "filesystem", "show", "/mnt/b"): [make_show(uuid_for(2), "/dev/sdb", used="3.00GiB")],
               ("btrfs", "device", "stats", "/mnt/b"): [make_stats("/dev/sdb")]}
    run = _run(monkeypatch, capsys, tmp_path, kernel, replies)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.commands[-1] == [SCRUB_STATUS, ["filesystem", "show", "/mnt/b"], ["device", "stats", "/mnt/b"],
                                ["scrub", "status", "/mnt/b"]]
    assert [row[:3] for row in run.rows] == [["/mnt/a", "/dev/loop0, /dev/loop1", "1.00GiB"],
                                             ["/mnt/b", "/dev/sdb", "3.00GiB"]]
    assert _notes(run) == []


def test_the_first_mount_that_opens_gives_the_reading_and_the_first_mount_the_scrub_status(monkeypatch, capsys,
                                                                                         tmp_path):
    # /mnt/a and /mnt/b are one filesystem (the kernel can't group /mnt/a, closed: its show names the same uuid).
    kernel = FakeKernel({"/mnt/b": FSID}, {FSID: RAID1}, closed=["/mnt/a"])
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [make_show(FSID, "/dev/loop0", "/dev/loop1")]}
    run = _run(monkeypatch, capsys, tmp_path, kernel, replies)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.commands[-1] == [SCRUB_STATUS]
    assert [row[:2] for row in run.rows] == [["/mnt/a, /mnt/b", "/dev/loop0, /dev/loop1"]]
    assert _notes(run) == []


@pytest.mark.parametrize("call, error", [("DEV_INFO", errno.EPERM), ("GET_DEV_STATS", errno.EIO),
                                         ("SPACE_INFO", errno.EINVAL)], ids=["dev-info", "dev-stats", "space-info"])
def test_where_a_call_after_the_first_fails_the_commands_read_that_filesystem(monkeypatch, capsys, tmp_path, call,
                                                                               error):
    # A kernel that answers BTRFS_IOC_FS_INFO but refuses another call (none seen): the commands read it, as in 0.52.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, fails={call: error})
    run = _run(monkeypatch, capsys, tmp_path, kernel, SDB_REPLIES)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.commands == [[SHOW, STATS, SCRUB_STATUS]]
    assert [row[1:3] for row in run.rows] == [["/dev/sdb", "3.00GiB"]]
    assert _notes(run) == []


# --- the scrub status ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("reply", [SCRUB_FAILED_LOCKED_WARNING, ["*** Error in `btrfs': free(): invalid pointer: 0x1 ***"],
                                   []], ids=["locked", "aborted", "empty"])
def test_run_as_root_a_scrub_status_that_is_not_whole_is_read_again(monkeypatch, capsys, tmp_path, reply):
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}),
               {("btrfs", "scrub", "status", "/mnt/a"): [reply, SCRUB_FINISHED_OK]})
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]] * 2, [0.5]), run.out


# --- devices, counters and bytes used from the kernel ------------------------------------------------------------------

@pytest.mark.parametrize("gone", [{"nodes": {"/dev/loop1": errno.ENOENT}}, {"path": ""}, {"nodes": {"/dev/loop1": errno.ENXIO}},
                                  {"nodes": {"/dev/loop1": errno.EACCES}}, {"nodes": {"/dev/loop1": errno.EPERM}}],
                         ids=["node-removed", "mounted-without-it", "no-disk-behind-the-node", "access-denied",
                              "not-permitted"])
def test_a_device_whose_path_does_not_open_is_missing(monkeypatch, capsys, tmp_path, gone):
    # As show tells it, whatever the error: the path the kernel remembers for the device does not open (none for a
    # device the filesystem was mounted -o degraded without). It counts after the second read too.
    devices = {FSID: {1: ("/dev/loop0", NO_ERRORS), 2: (gone.get("path", "/dev/loop1"), NO_ERRORS)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices, nodes=gone.get("nodes")))
    assert run.code == statbtrfs.EXIT_PROBLEMS, run.out
    assert [row[1] for row in run.rows] == ["/dev/loop0, 1 missing"]
    assert run.commands == [[SCRUB_STATUS]] * 2  # read again, as a moment of a device change reads the same
    assert _notes(run) == ["/mnt/a: 1 of its devices missing."]


@pytest.mark.parametrize("error", [errno.ENOENT, errno.ENXIO, errno.EACCES, errno.EPERM, errno.ENODEV, errno.EIO])
def test_a_path_that_does_not_open_is_a_device_gone_and_one_that_opens_is_not(monkeypatch, tmp_path, error):
    # Show marks a device MISSING whatever its open says, so _device_gone must not pick errors. Six, because a change
    # that spared one is the regression this is for, and each is a state seen or possible: not there (ENOENT), no disk
    # behind the node (ENXIO), a node that is there for a user (EACCES; EPERM), the kernel's own "no such device"
    # (ENODEV) and a disk that fails (EIO). It runs the function itself; the cases above run main().
    def refused(path, flags, *args):
        raise OSError(error, os.strerror(error), path)

    assert statbtrfs._device_gone("") is True
    assert statbtrfs._device_gone(str(tmp_path)) is False  # opens (a directory stands for a node here)
    monkeypatch.setattr(statbtrfs.os, "open", refused)
    assert statbtrfs._device_gone("/dev/x") is True


def test_devids_are_asked_from_0_to_the_highest_and_one_with_no_device_is_skipped(monkeypatch, capsys, tmp_path):
    # A replace's target is devid 0; devid 2 was removed (devids are not renumbered). The Path cell is in devid order.
    devices = {FSID: {0: ("/dev/loop9", NO_ERRORS), 1: ("/dev/loop0", NO_ERRORS), 3: ("/dev/loop2", NO_ERRORS)}}
    kernel = FakeKernel({"/mnt/a": FSID}, devices)
    run = _run(monkeypatch, capsys, tmp_path, kernel)
    assert (run.code, [row[1] for row in run.rows]) == (statbtrfs.EXIT_OK, ["/dev/loop9, /dev/loop0, /dev/loop2"])
    assert [devid for _mount, name, devid in kernel.calls if name == "DEV_INFO"] == [0, 1, 2, 3]
    assert [devid for _mount, name, devid in kernel.calls if name == "GET_DEV_STATS"] == [0, 1, 3]


def test_the_counters_are_summed_over_the_devices_missing_ones_too(monkeypatch, capsys, tmp_path):
    devices = {FSID: {1: ("/dev/loop0", (3, 0, 1, 0, 0)), 2: ("", (5, 7, 0, 20, 1))}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices))
    assert run.code == statbtrfs.EXIT_PROBLEMS
    assert run.rows[0][1:8] == ["/dev/loop0, 1 missing", "1.00GiB", "8", "7", "1", "20", "1"]


def test_a_device_kept_no_counters_of_is_na_not_a_failed_read(monkeypatch, capsys, tmp_path):
    # EL7 keeps none for a sprout's seed (ENODEV, "not yet valid"): a note and the other device's counters, which are 0
    # here, so that the exit code is 0 only where the missing counters are not taken for a failed read (exit 2). It asks
    # for a second read, as the command's "No such device" line does, and says the same then.
    devices = {FSID: {1: ("/dev/loop0", errno.ENODEV), 2: ("/dev/loop1", NO_ERRORS)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices))
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.rows[0][1:8] == ["/dev/loop0, /dev/loop1", "1.00GiB", "0", "0", "0", "0", "0"]
    assert _notes(run) == ['/mnt/a: error counters N/A for /dev/loop0 (btrfs answered "No such device").']
    assert len(run.commands) == 2


def test_with_no_device_kept_counters_of_no_counter_was_read(monkeypatch, capsys, tmp_path):
    devices = {FSID: {1: ("/dev/loop0", errno.ENODEV), 2: ("", errno.ENODEV)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices))
    assert run.code == statbtrfs.EXIT_PROBLEMS  # devid 2 is missing: a problem, which exit_code puts before a failed read
    assert run.rows[0][1:8] == ["/dev/loop0, 1 missing", "1.00GiB", "N/A", "N/A", "N/A", "N/A", "N/A"]
    assert _notes(run) == ['/mnt/a: 1 of its devices missing.',
                           '/mnt/a: error counters N/A for /dev/loop0, devid:2 (btrfs answered "No such device").',
                           "Could not read the device stats of /mnt/a: {}.".format(os.strerror(errno.ENODEV))]


def test_with_no_device_kept_counters_of_and_none_missing_no_counter_read_is_a_failed_read(monkeypatch, capsys,
                                                                                          tmp_path):
    devices = {FSID: {1: ("/dev/loop0", errno.ENODEV), 2: ("/dev/loop1", errno.ENODEV)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices))
    assert run.code == statbtrfs.EXIT_FAILURE, run.out
    assert run.rows[0][1:8] == ["/dev/loop0, /dev/loop1", "1.00GiB", "N/A", "N/A", "N/A", "N/A", "N/A"]
    # the kernel's own text for ENODEV ("No such device" on Linux; macOS words it otherwise)
    assert "Could not read the device stats of /mnt/a: {}.".format(os.strerror(errno.ENODEV)) in _notes(run)


# `btrfs filesystem show` sums the used bytes of every slot of BTRFS_IOC_SPACE_INFO, the global reserve's too (btrfs-progs'
# calc_used_bytes; measured on 6.1 with 16 KiB used there in 400 of 400 reads: its figure was the sum of all four slots,
# 100.44MiB where the three block groups alone give 100.42MiB). The kernel always lists the global reserve, last: each
# case has its slot (the fake's default is 0 bytes used).
DATA, SYSTEM, METADATA = 104988672, 16384, 294912
SLOTS_USED = [
    ((GiB,), 0, "1.00GiB"), ((0,), 0, "0.00B"), ((512,), 0, "512.00B"), ((1024, 512), 0, "1.50KiB"),
    ((3 * GiB, 99 * 1024 ** 2, 16384), 0, "3.10GiB"), ((3006 * 1024 ** 2 - 1,), 0, "2.93GiB"),
    ((DATA, SYSTEM, METADATA), 0, "100.42MiB"), ((DATA, SYSTEM, METADATA), 16384, "100.44MiB"),
    ((GiB,), 512 * 1024 ** 2, "1.50GiB")]


@pytest.mark.parametrize("used, reserve, cell", SLOTS_USED,
                         ids=["one-slot", "zero", "bytes", "two-slots", "three-slots", "rounded-as-btrfs-progs",
                              "global-reserve-unused", "global-reserve-16k", "global-reserve-counted"])
def test_the_bytes_used_are_the_sum_of_the_kernels_slots_printed_as_show_prints_them(monkeypatch, capsys, tmp_path, used,
                                                                                    reserve, cell):
    # btrfs-progs' pretty_size divides by 1024 in whole numbers before the last division: a byte under 3006 MiB prints
    # as 2.93GiB (3005 whole MiB over 1024), where the exact 2.9355 would round to 2.94.
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, used=used, reserve=reserve))
    assert run.rows[0][2] == cell


def test_device_names_are_shown_as_show_names_them(monkeypatch, tmp_path):
    # btrfs-progs' canonicalize_path: the link resolved, and a device-mapper node by its /dev/mapper name where that is
    # there. Every path is under tmp_path and the dm names and /dev/mapper are the fake kernel's (dm_names, nodes), so
    # the host's /dev and /sys decide nothing.
    FakeKernel({}, dm_names={"dm-3": "vg-data", "dm-4": "vg-gone"}, nodes={"/dev/mapper/vg-gone": errno.ENOENT}).install(
        monkeypatch, tmp_path)
    (tmp_path / "loop7").touch()
    (tmp_path / "by-label").mkdir()
    (tmp_path / "by-label" / "pool").symlink_to(tmp_path / "loop7")
    (tmp_path / "by-id").mkdir()
    (tmp_path / "by-id" / "dm-name-vg-data").symlink_to(tmp_path / "dm-3")

    def node(name):
        return str(tmp_path / name)

    assert statbtrfs._canonical_device(node("by-label/pool")) == node("loop7")
    assert statbtrfs._canonical_device(node("dm-3")) == "/dev/mapper/vg-data"
    assert statbtrfs._canonical_device(node("by-id/dm-name-vg-data")) == "/dev/mapper/vg-data"  # a link to a dm node
    assert statbtrfs._canonical_device(node("dm-4")) == node("dm-4")  # its /dev/mapper name is not there
    assert statbtrfs._canonical_device(node("dm-9")) == node("dm-9")  # no such dm device
    assert statbtrfs._canonical_device(node("sdb1")) == node("sdb1")


# --- the second read ---------------------------------------------------------------------------------------------------

def test_a_moment_of_the_kernel_is_read_again(monkeypatch, capsys, tmp_path):
    # A device removed as the reading ran: its path no longer opens at the first read, and it is gone from the
    # filesystem at the second. A reading from the kernel needs no command to be read again but the scrub status.
    first = {FSID: {1: ("/dev/loop0", NO_ERRORS), 2: ("/dev/loop1", NO_ERRORS), 3: ("/dev/loop2", NO_ERRORS)}}
    kernel = FakeKernel({"/mnt/a": FSID}, first, nodes={"/dev/loop2": errno.ENOENT})
    run = _run(monkeypatch, capsys, tmp_path, kernel, states=[{FSID: RAID1}])
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]] * 2, []), run.out
    assert [row[1] for row in run.rows] == ["/dev/loop0, /dev/loop1"]


def test_a_scrub_status_read_again_reads_the_kernel_again_too(monkeypatch, capsys, tmp_path):
    # The first reading is healthy (two devices), so only the empty scrub status asks for the second read (the one
    # that waits 0.5 s, REREAD_SECONDS), and that read is a whole one: a device added since shows in the row.
    after = {FSID: {**RAID1, 3: ("/dev/loop2", NO_ERRORS)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}),
               {("btrfs", "scrub", "status", "/mnt/a"): [[], SCRUB_FINISHED_OK]}, states=[after])
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]] * 2, [0.5]), run.out
    assert [row[1] for row in run.rows] == ["/dev/loop0, /dev/loop1, /dev/loop2"]
    assert _notes(run) == []


def test_the_kernels_count_above_the_readings_is_waited_for_once(monkeypatch, capsys, tmp_path):
    # EL7's count (num_devices less its list) above what the reading says: the second read waits 0.5 s first.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1})
    run = _run(monkeypatch, capsys, tmp_path, kernel, kernel_devices=(1, ["loop0"], False))
    assert (run.code, len(run.commands), run.waits) == (statbtrfs.EXIT_PROBLEMS, 2, [0.5])
    assert [row[1] for row in run.rows] == ["/dev/loop0, /dev/loop1, 1 missing"]
    assert _notes(run) == ["/mnt/a: btrfs does not have 1 of its devices open (open: loop0)."]


def test_the_kernel_is_asked_with_its_own_numbers(monkeypatch, tmp_path):
    # The calls, as `btrfs filesystem show` and `btrfs device stats` make them (x86 and ARM). fakes.IOC builds each from
    # its number and its argument's size, typed from linux/btrfs.h and checked by hand against it (2026-12-01); nothing
    # here reads the header, so a number wrong the same way in both would pass. No test here asks a real kernel; the
    # runs of 0.53 on real btrfs (EL7 and kernel 6.1, 2026-12-01) did.
    assert (statbtrfs.BTRFS_IOC_FS_INFO, statbtrfs.BTRFS_IOC_DEV_INFO, statbtrfs.BTRFS_IOC_GET_DEV_STATS,
            statbtrfs.BTRFS_IOC_SPACE_INFO) == (IOC["FS_INFO"], IOC["DEV_INFO"], IOC["GET_DEV_STATS"],
                                                 IOC["SPACE_INFO"])
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, closed=["/mnt/b"], not_btrfs=["/mnt/c"]).install(
        monkeypatch, tmp_path)
    assert statbtrfs.kernel_reading("/mnt/b") is None
    assert statbtrfs.kernel_reading("/mnt/c") is None
    reading = statbtrfs.kernel_reading("/mnt/a")
    assert (reading.shown, reading.paths, reading.missing, reading.answered, reading.counters_only) == (
        True, ["/dev/loop0", "/dev/loop1"], 0, True, True)
    assert [name for mount, name, _devid in kernel.calls if mount == "/mnt/a"] == [
        "FS_INFO", "DEV_INFO", "DEV_INFO", "GET_DEV_STATS", "DEV_INFO", "GET_DEV_STATS", "SPACE_INFO", "SPACE_INFO"]


def test_start_sync_is_answered_by_its_own_number(monkeypatch, tmp_path):
    # The forced read-only check (0.43) asks BTRFS_IOC_START_SYNC on an open mount: success, or EROFS as btrfs gives
    # for a filesystem in its error state; the fake answers it by its number, as it does the reading's four calls.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}).install(monkeypatch, tmp_path)
    assert statbtrfs.BTRFS_IOC_START_SYNC == IOC["START_SYNC"]
    assert statbtrfs.start_sync_errno("/mnt/a") == 0
    kernel.fails["START_SYNC"] = errno.EROFS
    assert statbtrfs.start_sync_errno("/mnt/a") == errno.EROFS
    assert [name for _mount, name, _devid in kernel.calls] == ["START_SYNC", "START_SYNC"]
