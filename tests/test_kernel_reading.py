"""A read takes a filesystem's devices, counters and bytes used from the kernel where a mount of it opens (0.53):
BTRFS_IOC_FS_INFO, DEV_INFO, GET_DEV_STATS and SPACE_INFO, the calls `btrfs filesystem show` and `btrfs device stats`
make themselves, so no btrfs process can abort there and no sudo can refuse them. `btrfs scrub status` stays a command
(the last scrub is only in btrfs-progs' own status file). A filesystem none of whose mounts opens is read through show
and device stats, as before.

The kernel is faked at the calls statbtrfs makes (fakes.FakeKernel: os.open of a mount or a device, os.stat of a device,
the ioctl). Its answers are the shape of the real ones (measured on EL7, kernel 3.10.0-1160.119.1, and on 6.1); the
devices, counters and sizes are made up."""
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
NOT_ALLOWED = ["Sorry, user op is not allowed to execute '/usr/bin/btrfs scrub status /mnt/a' as root on host."]


def _run(monkeypatch, capsys, tmp_path, kernel, replies=None, states=(), argv=(), sudo=False, kernel_devices=None):
    """main() on the mounts of kernel (a FakeKernel, installed here), as root or behind the per-command sudo fallback.
    replies: {command: [reply, ...]} in turn, the last repeating; `btrfs scrub status` is SCRUB_FINISHED_OK unless
    given. states: the kernel's devices ({fsid: {devid: ...}}) from the second read on, one a read: each is set as the
    batch before that read runs. kernel_devices: kernel_devices()'s answer (None: can't be asked, as conftest has it).
    Returns a namespace: code, rows, out (the output's lines), commands (each batch's commands), waits."""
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
        if states:
            kernel.devices = states.pop(0)
        return replies

    install_command_map(monkeypatch, command_map, statbtrfs)
    monkeypatch.setattr(statbtrfs, "execute_commands", execute_commands)
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: kernel_devices)
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: None)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", sudo)
    monkeypatch.setattr(statbtrfs.time, "sleep", run.waits.append)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None: run.rows.extend(rows) or "T")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    run.code = statbtrfs.main()
    run.out = capsys.readouterr().out.splitlines()
    return run


def _notes(run):
    return [line for line in run.out if line != "T"]


SCRUB_STATUS = ["scrub", "status", "/mnt/a"]


# --- the commands a read makes --------------------------------------------------------------------------------------

@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_where_the_kernel_answers_a_read_runs_btrfs_scrub_status_only(monkeypatch, capsys, tmp_path, sudo):
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}), sudo=sudo)
    assert (run.code, run.commands) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]]), run.out
    assert run.rows == [["/mnt/a", "/dev/loop0, /dev/loop1", "1.00GiB", "0", "0", "0", "0", "0", "finished",
                         "Thu May  2 09:56:55 2024", "17.00MiB/s", "10.00GiB", "OK"]]
    assert _notes(run) == []


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
@pytest.mark.parametrize("reply", [SHOW_ABORT_REAL, REFUSED, []], ids=["aborted", "refused", "empty"])
def test_where_the_kernel_answers_show_and_device_stats_that_would_fail_do_not_matter(monkeypatch, capsys, tmp_path,
                                                                                      reply, sudo):
    # What show and device stats answered under back-to-back device adds on EL7 (an abort; behind the fallback on a
    # terminal an empty reply), or where sudo refuses them: neither runs, and the row is whole.
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [reply],
               ("btrfs", "device", "stats", "/mnt/a"): [STATS_ABORT_REAL if reply else reply]}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}), replies, sudo=sudo)
    assert (run.code, [row[1:8] for row in run.rows], _notes(run)) == (
        statbtrfs.EXIT_OK, [["/dev/loop0, /dev/loop1", "1.00GiB", "0", "0", "0", "0", "0"]], []), run.out


def test_a_filesystem_none_of_whose_mounts_opens_is_read_through_show_and_device_stats_as_before(monkeypatch, capsys,
                                                                                                 tmp_path):
    # /mnt/a is closed to this user: the kernel can't be asked, so the three commands run, as in 0.52.
    kernel = FakeKernel({}, closed=["/mnt/a"])
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [make_show(FSID, "/dev/sdb", used="3.00GiB")],
               ("btrfs", "device", "stats", "/mnt/a"): [make_stats("/dev/sdb")]}
    run = _run(monkeypatch, capsys, tmp_path, kernel, replies, sudo=True)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.commands == [[["filesystem", "show", "/mnt/a"]],
                            [["filesystem", "show", "/mnt/a"], ["device", "stats", "/mnt/a"], SCRUB_STATUS]]
    assert [row[1:3] for row in run.rows] == [["/dev/sdb", "3.00GiB"]]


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


def test_the_first_mount_that_opens_gives_the_reading_and_the_first_mount_the_scrub_status(monkeypatch, capsys,
                                                                                         tmp_path):
    # /mnt/a and /mnt/b are one filesystem (the kernel can't group /mnt/a, closed: its show names the same uuid).
    kernel = FakeKernel({"/mnt/b": FSID}, {FSID: RAID1}, closed=["/mnt/a"])
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [make_show(FSID, "/dev/loop0", "/dev/loop1")]}
    run = _run(monkeypatch, capsys, tmp_path, kernel, replies, sudo=True)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.commands[-1] == [SCRUB_STATUS]
    assert [row[:2] for row in run.rows] == [["/mnt/a, /mnt/b", "/dev/loop0, /dev/loop1"]]


@pytest.mark.parametrize("call, error", [("DEV_INFO", errno.EPERM), ("GET_DEV_STATS", errno.EIO),
                                         ("SPACE_INFO", errno.EINVAL)], ids=["dev-info", "dev-stats", "space-info"])
def test_where_a_call_after_the_first_fails_the_commands_read_that_filesystem(monkeypatch, capsys, tmp_path, call,
                                                                               error):
    # A kernel that answers BTRFS_IOC_FS_INFO but refuses another call (none seen): the commands read it, as in 0.52.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, fails={call: error})
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [make_show(FSID, "/dev/sdb", used="3.00GiB")],
               ("btrfs", "device", "stats", "/mnt/a"): [make_stats("/dev/sdb")]}
    run = _run(monkeypatch, capsys, tmp_path, kernel, replies)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.commands == [[["filesystem", "show", "/mnt/a"], ["device", "stats", "/mnt/a"], SCRUB_STATUS]]
    assert [row[1:3] for row in run.rows] == [["/dev/sdb", "3.00GiB"]]


# --- behind a sudo that refuses ---------------------------------------------------------------------------------------

def test_behind_a_sudo_that_refuses_everything_the_row_is_shown_and_the_scrub_status_asked_once(monkeypatch, capsys,
                                                                                                tmp_path):
    # 0.52 ran show, device stats and scrub status, each refused: no row. Now only the scrub status is sudo's to refuse,
    # and a reply with no line of btrfs's is not asked again (it can be sudo's refusal, and each can count as a failed
    # login): one command, no wait.
    devices = {FSID: {1: ("/dev/loop0", (0, 2, 0, 1, 0)), 2: ("/dev/loop1", NO_ERRORS)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices),
               {("btrfs", "scrub", "status", "/mnt/a"): [REFUSED]}, sudo=True)
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_PROBLEMS, [[SCRUB_STATUS]], [])
    assert run.rows == [["/mnt/a", "/dev/loop0, /dev/loop1", "1.00GiB", "0", "2", "0", "1", "0", "unknown", "N/A",
                         "N/A", "N/A", "N/A"]]
    assert _notes(run) == ["Could not read the scrub status of /mnt/a: sudo: a password is required."]


@pytest.mark.parametrize("reply", [REFUSED, NOT_ALLOWED, []], ids=["password", "not-allowed", "empty"])
def test_behind_sudo_a_scrub_status_with_no_line_of_btrfs_is_not_read_again(monkeypatch, capsys, tmp_path, reply):
    # An empty reply too: on an EL7 terminal an abort leaves one (glibc writes to the terminal), and it can't be told
    # from a refusal.
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}),
               {("btrfs", "scrub", "status", "/mnt/a"): [reply, SCRUB_FINISHED_OK]}, sudo=True)
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_FAILURE, [[SCRUB_STATUS]], []), run.out


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
@pytest.mark.parametrize("reply", [SCRUB_FAILED_LOCKED_WARNING, ["*** Error in `btrfs': free(): invalid pointer: 0x1 ***"]],
                         ids=["locked", "aborted"])
def test_a_scrub_status_btrfs_answered_is_read_again(monkeypatch, capsys, tmp_path, reply, sudo):
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}),
               {("btrfs", "scrub", "status", "/mnt/a"): [reply, SCRUB_FINISHED_OK]}, sudo=sudo)
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]] * 2, [0.5]), run.out


def test_run_as_root_an_empty_scrub_status_is_read_again(monkeypatch, capsys, tmp_path):
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}),
               {("btrfs", "scrub", "status", "/mnt/a"): [[], SCRUB_FINISHED_OK]})
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]] * 2, [0.5]), run.out


# --- devices, counters and bytes used from the kernel ------------------------------------------------------------------

@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
@pytest.mark.parametrize("gone", [{"nodes": {"/dev/loop1": errno.ENOENT}}, {"path": ""}, {"nodes": {"/dev/loop1": errno.ENXIO}}],
                         ids=["node-removed", "mounted-without-it", "no-device-behind-the-node"])
def test_a_device_whose_path_does_not_open_is_missing(monkeypatch, capsys, tmp_path, sudo, gone):
    # As show tells it: the path the kernel remembers for the device does not open (none for a device the filesystem
    # was mounted -o degraded without). It counts after the second read too.
    devices = {FSID: {1: ("/dev/loop0", NO_ERRORS), 2: (gone.get("path", "/dev/loop1"), NO_ERRORS)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices, nodes=gone.get("nodes")),
               sudo=sudo)
    assert run.code == statbtrfs.EXIT_PROBLEMS, run.out
    assert [row[1] for row in run.rows] == ["/dev/loop0, 1 missing"]
    assert run.commands == [[SCRUB_STATUS]] * 2  # read again, as a moment of a device change reads the same
    assert _notes(run) == []


def test_a_device_a_user_may_not_open_is_there_where_its_node_is(monkeypatch, capsys, tmp_path):
    # Behind the fallback the reading is the user's: /dev/loop1 (mode 660, root's) refuses the user, and is there.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, nodes={"/dev/loop1": errno.EACCES})
    run = _run(monkeypatch, capsys, tmp_path, kernel, sudo=True)
    assert (run.code, [row[1] for row in run.rows], run.commands) == (
        statbtrfs.EXIT_OK, ["/dev/loop0, /dev/loop1"], [[SCRUB_STATUS]]), run.out


@pytest.mark.parametrize("path, stat_error, gone", [
    ("", None, True), ("/dev/x", None, False), ("/dev/x", errno.ENOENT, True), ("/dev/x", errno.EACCES, False)],
    ids=["no-path", "there", "not-there", "folder-closed"])
def test_device_gone_for_a_user_who_may_not_open_it_is_whether_it_is_there(monkeypatch, path, stat_error, gone):
    def refused(p, flags, *args):
        raise PermissionError(errno.EACCES, "Permission denied", p)

    def stat(p, *args, **kwargs):
        if stat_error:
            raise OSError(stat_error, os.strerror(stat_error), p)
        return os.stat_result((0,) * 10)

    monkeypatch.setattr(statbtrfs.os, "open", refused)
    monkeypatch.setattr(statbtrfs.os, "stat", stat)
    assert statbtrfs._device_gone(path) is gone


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


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_a_device_kept_no_counters_of_is_na_not_a_failed_read(monkeypatch, capsys, tmp_path, sudo):
    # EL7 keeps none for a sprout's seed (ENODEV, "not yet valid"): a note, the other device's counters, exit 0. It
    # asks for a second read, as the command's "No such device" line does, and says the same then.
    devices = {FSID: {1: ("/dev/loop0", errno.ENODEV), 2: ("/dev/loop1", (0, 4, 0, 0, 0))}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices), sudo=sudo)
    assert run.code == statbtrfs.EXIT_PROBLEMS, run.out  # loop1's read errors
    assert run.rows[0][1:8] == ["/dev/loop0, /dev/loop1", "1.00GiB", "0", "4", "0", "0", "0"]
    assert _notes(run) == ['/mnt/a: error counters N/A for /dev/loop0 (btrfs answered "No such device").']
    assert len(run.commands) == 2


def test_with_no_device_kept_counters_of_no_counter_was_read(monkeypatch, capsys, tmp_path):
    devices = {FSID: {1: ("/dev/loop0", errno.ENODEV), 2: ("", errno.ENODEV)}}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, devices))
    assert run.code == statbtrfs.EXIT_PROBLEMS  # devid 2 is missing
    assert run.rows[0][1:8] == ["/dev/loop0, 1 missing", "1.00GiB", "N/A", "N/A", "N/A", "N/A", "N/A"]
    assert _notes(run) == ['/mnt/a: error counters N/A for /dev/loop0, devid:2 (btrfs answered "No such device").',
                           "Could not read the device stats of /mnt/a: No such device."]


@pytest.mark.parametrize("used, cell", [((GiB,), "1.00GiB"), ((0,), "0.00B"), ((512,), "512.00B"),
                                        ((1024, 512), "1.50KiB"), ((3 * GiB, 99 * 1024 ** 2, 16384), "3.10GiB"),
                                        ((3006 * 1024 ** 2 - 1,), "2.93GiB")],
                         ids=["one-slot", "zero", "bytes", "two-slots", "three-slots", "rounded-as-btrfs-progs"])
def test_the_bytes_used_are_the_sum_of_the_kernels_slots_printed_as_show_prints_them(monkeypatch, capsys, tmp_path,
                                                                                    used, cell):
    # btrfs-progs' pretty_size divides by 1024 in whole numbers before the last division: a byte under 3006 MiB prints
    # as 2.93GiB (3005 whole MiB over 1024), where the exact 2.9355 would round to 2.94.
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({"/mnt/a": FSID}, {FSID: RAID1}, used=used))
    assert run.rows[0][2] == cell


def test_device_names_are_shown_as_show_names_them(monkeypatch, tmp_path):
    # btrfs-progs' canonicalize_path: the link resolved, and a device-mapper node by its /dev/mapper name where that is
    # there.
    (tmp_path / "loop7").touch()
    (tmp_path / "by-label").mkdir()
    (tmp_path / "by-label" / "pool").symlink_to(tmp_path / "loop7")
    dm_names = {"/sys/block/dm-3/dm/name": "vg-data\n", "/sys/block/dm-4/dm/name": "vg-gone\n"}

    class DmName:
        """open() of /sys/block/<dm-N>/dm/name: the device's name and a newline, as the kernel gives it."""

        def __init__(self, path, *args, **kwargs):
            if path not in dm_names:
                raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), path)
            self.line = dm_names[path]

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def readline(self):
            return self.line

    monkeypatch.setattr(statbtrfs, "open", DmName, raising=False)
    monkeypatch.setattr(statbtrfs.os.path, "exists", lambda path: path == "/dev/mapper/vg-data")
    assert statbtrfs._canonical_device(str(tmp_path / "by-label" / "pool")) == str(tmp_path / "loop7")
    assert statbtrfs._canonical_device("/dev/dm-3") == "/dev/mapper/vg-data"
    assert statbtrfs._canonical_device("/dev/dm-4") == "/dev/dm-4"  # its /dev/mapper name is not there
    assert statbtrfs._canonical_device("/dev/dm-9") == "/dev/dm-9"  # no such dm device
    assert statbtrfs._canonical_device("/dev/sdb1") == "/dev/sdb1"


# --- the second read ---------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_a_moment_of_the_kernel_is_read_again_behind_sudo_too(monkeypatch, capsys, tmp_path, sudo):
    # A device removed as the reading ran: its path no longer opens at the first read, and it is gone from the
    # filesystem at the second. A reading from the kernel costs no sudo, so it is always read again.
    first = {FSID: {1: ("/dev/loop0", NO_ERRORS), 2: ("/dev/loop1", NO_ERRORS), 3: ("/dev/loop2", NO_ERRORS)}}
    kernel = FakeKernel({"/mnt/a": FSID}, first, nodes={"/dev/loop2": errno.ENOENT})
    run = _run(monkeypatch, capsys, tmp_path, kernel, states=[{FSID: RAID1}], sudo=sudo)
    assert (run.code, len(run.commands), run.waits) == (statbtrfs.EXIT_OK, 2, []), run.out
    assert [row[1] for row in run.rows] == ["/dev/loop0, /dev/loop1"]


@pytest.mark.parametrize("scrub", [REFUSED, []], ids=["refused", "empty"])
def test_behind_sudo_a_reading_beside_a_scrub_status_of_sudos_is_not_read_again(monkeypatch, capsys, tmp_path, scrub):
    # A second read runs the scrub status again too: where that reply can be sudo's refusal, nothing is asked again
    # (one refused sudo a run, where 0.52 refused three). The device that does not open counts.
    devices = {FSID: {1: ("/dev/loop0", NO_ERRORS), 2: ("/dev/loop1", NO_ERRORS)}}
    kernel = FakeKernel({"/mnt/a": FSID}, devices, nodes={"/dev/loop1": errno.ENOENT})
    run = _run(monkeypatch, capsys, tmp_path, kernel, {("btrfs", "scrub", "status", "/mnt/a"): [scrub]},
               states=[{FSID: RAID1}], sudo=True)
    assert (run.code, run.commands, run.waits) == (statbtrfs.EXIT_PROBLEMS, [[SCRUB_STATUS]], []), run.out
    assert [row[1] for row in run.rows] == ["/dev/loop0, 1 missing"]


def test_run_as_root_a_reading_beside_an_empty_scrub_status_is_read_again(monkeypatch, capsys, tmp_path):
    devices = {FSID: {1: ("/dev/loop0", NO_ERRORS), 2: ("/dev/loop1", NO_ERRORS)}}
    kernel = FakeKernel({"/mnt/a": FSID}, devices, nodes={"/dev/loop1": errno.ENOENT})
    run = _run(monkeypatch, capsys, tmp_path, kernel, {("btrfs", "scrub", "status", "/mnt/a"): [[], SCRUB_FINISHED_OK]},
               states=[{FSID: {1: ("/dev/loop0", NO_ERRORS)}}])
    assert (run.code, run.commands) == (statbtrfs.EXIT_OK, [[SCRUB_STATUS]] * 2), run.out
    assert [row[1] for row in run.rows] == ["/dev/loop0"]


def test_behind_sudo_show_and_stats_beside_a_scrub_status_of_sudos_are_not_read_again(monkeypatch, capsys, tmp_path):
    # Where no mount opens, the same rule: a device moment in show (6.1, a device removed) beside a refused scrub status
    # is not read again (0.52 read all three again, asking sudo for the refused one once more).
    from test_second_read import HEALTHY_STATS, SHOW_REMOVE_MOMENT
    replies = {("btrfs", "filesystem", "show", "/mnt/a"): [SHOW_REMOVE_MOMENT],
               ("btrfs", "device", "stats", "/mnt/a"): [HEALTHY_STATS],
               ("btrfs", "scrub", "status", "/mnt/a"): [REFUSED]}
    run = _run(monkeypatch, capsys, tmp_path, FakeKernel({}, closed=["/mnt/a"]), replies, sudo=True)
    assert run.commands[1:] == [[["filesystem", "show", "/mnt/a"], ["device", "stats", "/mnt/a"], SCRUB_STATUS]]
    assert run.code == statbtrfs.EXIT_PROBLEMS, run.out


def test_the_kernels_count_above_the_readings_is_waited_for_once(monkeypatch, capsys, tmp_path):
    # EL7's count (num_devices less its list) above what the reading says: the second read waits 0.5 s first.
    kernel = FakeKernel({"/mnt/a": FSID}, {FSID: RAID1})
    run = _run(monkeypatch, capsys, tmp_path, kernel, kernel_devices=(1, ["loop0"], False))
    assert (run.code, len(run.commands), run.waits) == (statbtrfs.EXIT_PROBLEMS, 2, [0.5])
    assert [row[1] for row in run.rows] == ["/dev/loop0, /dev/loop1, 1 missing"]
    assert _notes(run) == ["/mnt/a: btrfs does not have 1 of its devices open (open: loop0)."]


def test_the_kernel_is_asked_with_its_own_numbers(monkeypatch, tmp_path):
    # The calls, as `btrfs filesystem show` and `btrfs device stats` make them (x86 and ARM).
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
