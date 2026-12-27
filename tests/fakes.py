import errno
import io
import os
import re
import sys
from datetime import datetime

import statbtrfs

# The real kernel calls, taken before conftest replaces them for each test (FakeKernel puts them back).
_REAL_KERNEL = {name: getattr(statbtrfs, name, None) for name in ("kernel_fs_info", "kernel_reading")}

# /proc/self/mounts lines
MOUNT_LINES_MULTI = [
    "/dev/sda1 /mnt/a btrfs rw,relatime 0 0",
    "/dev/sdb1 /mnt/b btrfs rw,relatime 0 0",
    "/dev/sdc1 /data btrfs rw,relatime 0 0",
]

MOUNT_LINES_SINGLE = [
    "/dev/sda1 /mnt/a btrfs rw,relatime 0 0",
]

SHOW_SINGLE = [
    "Label: none  uuid: 11111111-2222-3333-4444-555555555555",
    "Total devices 1 FS bytes used 12.34GiB",
    "devid    1 size 100.00GiB used 50.00GiB path /dev/sda1",
]

SHOW_MULTI_DEVICE = [
    "Label: none  uuid: aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
    "Total devices 2 FS bytes used 1.00GiB",
    "devid    1 size 10.00GiB used 2.00GiB path /dev/nvme0n1",
    "devid    2 size 10.00GiB used 2.00GiB path /dev/nvme1n1",
]

# Label text that contains the words the old substring parser keyed on.
SHOW_TRICKY_LABEL = [
    "Label: 'backup path: Total devices uuid: x'  uuid: 11111111-2222-3333-4444-555555555555",
    "\tTotal devices 1 FS bytes used 12.34GiB",
    "\tdevid    1 size 100.00GiB used 50.00GiB path /dev/sda1",
]

# Mounted degraded: btrfs omits the unopenable device and adds a marker line.
SHOW_DEGRADED = [
    "Label: none  uuid: aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
    "\tTotal devices 2 FS bytes used 1.00GiB",
    "\tdevid    1 size 10.00GiB used 2.00GiB path /dev/nvme0n1",
    "\t*** Some devices missing",
]

# Newer btrfs-progs list the missing device itself.
SHOW_DEGRADED_MARKED = [
    "Label: none  uuid: aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
    "\tTotal devices 2 FS bytes used 1.00GiB",
    "\tdevid    1 size 10.00GiB used 2.00GiB path /dev/nvme0n1",
    "\tdevid    2 size 0 used 0 path <missing disk #2> MISSING",
]

# Real btrfs-progs 6.14, RAID1 mounted -o degraded with devid 2 gone: an empty path, then MISSING.
SHOW_DEGRADED_REAL = [
    "Label: 'statbtrfs-live'  uuid: 76f821a1-8129-4147-b0f1-436771be839f",
    "\tTotal devices 2 FS bytes used 200.39MiB",
    "\tdevid    1 size 512.00MiB used 427.00MiB path /dev/loop3",
    "\tdevid    2 size 0 used 0 path  MISSING",
]

SHOW_INCOMPLETE = [
    "Label: none  uuid: 11111111-2222-3333-4444-555555555555",
    "Total devices 1 FS bytes used 1.00GiB",
]

STATS_ZERO = [
    "[/dev/sda1].write_io_errs    0",
    "[/dev/sda1].read_io_errs     0",
    "[/dev/sda1].flush_io_errs    0",
    "[/dev/sda1].corruption_errs  0",
    "[/dev/sda1].generation_errs  0",
]

STATS_NONZERO = [
    "[/dev/sda1].write_io_errs    0",
    "[/dev/sda1].read_io_errs     3",
    "[/dev/sda1].corruption_errs  12",
    "[/dev/sda1].generation_errs  1",
    "not-a-stat-line",
]

# Errors on the first device, last device mostly clean: a last-line-wins parser reports ~0.
STATS_MULTI_DEVICE = [
    "[/dev/nvme0n1].write_io_errs    7",
    "[/dev/nvme0n1].read_io_errs     0",
    "[/dev/nvme0n1].flush_io_errs    2",
    "[/dev/nvme0n1].corruption_errs  40",
    "[/dev/nvme0n1].generation_errs  0",
    "[/dev/nvme1n1].write_io_errs    0",
    "[/dev/nvme1n1].read_io_errs     1",
    "[/dev/nvme1n1].flush_io_errs    0",
    "[/dev/nvme1n1].corruption_errs  2",
    "[/dev/nvme1n1].generation_errs  0",
]

# Real btrfs-progs 4.9.1 (EL7) for a device mounted by a path that holds a space (two counts made non-zero).
SHOW_SPACE_PATH = [
    "Label: 'sampleb'  uuid: 17102333-c658-4e48-9122-36cd985e66c4",
    "\tTotal devices 1 FS bytes used 128.00KiB",
    "\tdevid    1 size 1.00GiB used 126.38MiB path /tmp/sample/dev dir/sample b",
]
STATS_SPACE_PATH = [
    "[/tmp/sample/dev dir/sample b].write_io_errs    0",
    "[/tmp/sample/dev dir/sample b].read_io_errs     4",
    "[/tmp/sample/dev dir/sample b].flush_io_errs    0",
    "[/tmp/sample/dev dir/sample b].corruption_errs  2",
    "[/tmp/sample/dev dir/sample b].generation_errs  0",
]

# Real btrfs-progs 4.9.1, a raid1 mounted -o degraded whose devid 2 cannot be opened: show leaves it out and says so,
# and stats still lists it, by the path it last had.
SHOW_DEGRADED_OLD_REAL = [
    "Label: 'samplea'  uuid: f3ebd532-2ec7-47fa-b47a-7fcd97786a63",
    "\tTotal devices 2 FS bytes used 20.28MiB",
    "\tdevid    1 size 1.00GiB used 212.75MiB path /tmp/sample/nodes/a1",
    "\t*** Some devices missing",
]
STATS_DEGRADED_OLD_REAL = [f"[/tmp/sample/nodes/a{n}].{name:<16} 0" for n in (1, 2) for name in
                           ("write_io_errs", "read_io_errs", "flush_io_errs", "corruption_errs", "generation_errs")]

def make_stats(*devices):
    """`btrfs device stats` output for these devices, every counter 0."""
    return [f"[{device}].{name:<16} 0" for device in devices for name in
            ("write_io_errs", "read_io_errs", "flush_io_errs", "corruption_errs", "generation_errs")]


# A query that failed for the second device of SHOW_MULTI_DEVICE: btrfs-progs prints the first device's counters and,
# on stderr (after stdout in a reply), the error from cmds-device.c ("device stats ioctl failed on %s: %s", 4.9.1 and
# 6.2 alike; 4.9.1 goes on to the next device, 6.2 stops). Made up: no run gave a failed query other than ENODEV (the
# kernel answers that for a device it keeps no counters of, which 0.48 reads as N/A, not a failed read: see
# test_kernel_devices.py), so the reason on this line, "Operation not permitted", is only a plausible one.
STATS_SECOND_DEVICE_FAILED = STATS_MULTI_DEVICE[:5] + [
    "ERROR: device stats ioctl failed on /dev/nvme1n1: Operation not permitted"]

SCRUB_NEVER = [
    "scrub status for 11111111-2222-3333-4444-555555555555",
    "no stats available",
]

SCRUB_FINISHED_OK = [
    "scrub status for 11111111-2222-3333-4444-555555555555",
    "Scrub started:    Thu May  2 09:56:55 2024",
    "Status:           finished",
    "Duration:         0:10:00",
    "Total to scrub:   10.00GiB",
    "Rate:             17.00MiB/s",
    "Error summary:    no errors found",
]

SCRUB_RUNNING = [
    "scrub status for 11111111-2222-3333-4444-555555555555",
    "Scrub started:    Thu May  2 09:56:55 2024",
    "Status:           running",
    "Time left:        0:05:00",
    "Total to scrub:   100.00GiB",
    "Bytes scrubbed:   40.00GiB",
    "Rate:             20.00MiB/s",
    "Error summary:    no errors found",
]

# Real btrfs-progs 6.14 output in the first seconds of a scrub, before its first progress record:
# no "Status:" line yet, but "Time left:" only appears while a scrub is running.
SCRUB_JUST_STARTED = [
    "UUID:             76f821a1-8129-4147-b0f1-436771be839f",
    "\tno stats available",
    "Time left:        0:00:00",
    "ETA:              Sat Oct 10 20:44:46 2026",
    "Total to scrub:   400.78MiB",
    "Bytes scrubbed:   0.00B  (0.00%)",
    "Rate:             0.00B/s (some device limits set)",
    "Error summary:    no errors found",
]

# Real btrfs-progs 6.14 output for a filesystem that was never scrubbed.
SCRUB_NEVER_REAL = [
    "UUID:             76f821a1-8129-4147-b0f1-436771be839f",
    "\tno stats available",
    "Total to scrub:   400.78MiB",
    "Rate:             0.00B/s",
    "Error summary:    no errors found",
]

SCRUB_FINISHED_ERRORS = [
    "scrub status for 11111111-2222-3333-4444-555555555555",
    "Scrub started:    Thu May  2 09:56:55 2024",
    "Status:           finished",
    "Duration:         0:10:00",
    "Total to scrub:   10.00GiB",
    "Rate:             17.00MiB/s",
    "Error summary:    csum=3",
    "  Corrected:      0",
    "  Uncorrectable:  3",
    "  Unverified:     0",
]

# Real btrfs-progs 4.9.1 output (EL7, 3.10.0-1160.119.1). The first seconds of every scrub, a repeat one
# too, look exactly like a filesystem never scrubbed: the first progress record comes after about 5 s.
SCRUB_OLD_NEVER = [
    "scrub status for 7ce03782-1b05-405a-bdf3-01d1cc986790",
    "\tno stats available",
    "\ttotal bytes scrubbed: 0.00B with 0 errors",
]

SCRUB_OLD_RUNNING = [
    "scrub status for 7ce03782-1b05-405a-bdf3-01d1cc986790",
    "\tscrub started at Sat Nov  7 02:56:56 2026, running for 00:00:05",
    "\ttotal bytes scrubbed: 1.20GiB with 0 errors",
]

SCRUB_OLD_FINISHED_OK = [
    "scrub status for 7ce03782-1b05-405a-bdf3-01d1cc986790",
    "\tscrub started at Sat Nov  7 02:55:51 2026 and finished after 00:00:02",
    "\ttotal bytes scrubbed: 5.87GiB with 0 errors",
]

SCRUB_OLD_ABORTED = [
    "scrub status for 7ce03782-1b05-405a-bdf3-01d1cc986790",
    "\tscrub started at Sat Nov  7 02:56:56 2026 and was aborted after 00:00:12",
    "\ttotal bytes scrubbed: 2.95GiB with 0 errors",
]

SCRUB_OLD_RESUMED = [
    "scrub status for 7ce03782-1b05-405a-bdf3-01d1cc986790",
    "\tscrub resumed at Sat Nov  7 02:57:08 2026 and finished after 00:00:26",
    "\ttotal bytes scrubbed: 6.37GiB with 0 errors",
]

SCRUB_OLD_INTERRUPTED = [
    "scrub status for 7ce03782-1b05-405a-bdf3-01d1cc986790",
    "\tscrub started at Sat Nov  7 02:58:27 2026, interrupted after 00:00:05, not running",
    "\ttotal bytes scrubbed: 1.18GiB with 0 errors",
]

SCRUB_OLD_FINISHED_ERRORS = [
    "scrub status for 3d445201-1077-4e39-a195-8e1dcd7b946d",
    "\tscrub started at Sat Nov  7 02:58:38 2026 and finished after 00:00:00",
    "\ttotal bytes scrubbed: 1.25MiB with 2 errors",
    "\terror details: csum=2",
    "\tcorrected errors: 0, uncorrectable errors: 2, unverified errors: 0",
]

# What a status reader gets when another reader holds the status file's lock (flock LOCK_EX|LOCK_NB): rc 1 and
# the warning on stderr, which execute_commands (with_stdErr) returns, so the real reply is _WARNING. The empty
# one stands for a command that printed nothing.
SCRUB_FAILED_LOCKED = []
SCRUB_FAILED_LOCKED_WARNING = ["WARNING: failed to open status file: Resource temporarily unavailable"]
# Reading the progress failed part way, at the very end of a `-B` scrub started elsewhere: rc 0, a reply that reads
# like a filesystem never scrubbed, and the warning on stderr, which execute_commands puts after stdout.
SCRUB_FAILED_READ = [
    "scrub status for 7ce03782-1b05-405a-bdf3-01d1cc986790",
    "\tno stats available",
    "\ttotal bytes scrubbed: 0.00B with 0 errors",
    "WARNING: failed to read status: Connection reset by peer",
]
# The same failure on current btrfs-progs, built from SCRUB_NEVER_REAL and the same warning (cmds/scrub.c prints
# it with the same words): not seen on 6.2, where a never-scrubbed reply is plain Never, not held.
SCRUB_FAILED_READ_MODERN = [
    "UUID:             76f821a1-8129-4147-b0f1-436771be839f",
    "\tno stats available",
    "Total to scrub:   400.78MiB",
    "Rate:             0.00B/s",
    "Error summary:    no errors found",
    "WARNING: failed to read status: Connection reset by peer",
]

# Current btrfs-progs after `btrfs scrub cancel`.
SCRUB_ABORTED = [
    "UUID:             76f821a1-8129-4147-b0f1-436771be839f",
    "Scrub started:    Thu May  2 09:56:55 2024",
    "Status:           aborted",
    "Duration:         0:00:12",
    "Total to scrub:   10.00GiB",
    "Rate:             17.00MiB/s",
    "Error summary:    no errors found",
]

# Modern btrfs-progs: "Scrub resumed:" takes the place of "Scrub started:".
SCRUB_RESUMED = [
    "UUID:             76f821a1-8129-4147-b0f1-436771be839f",
    "Scrub resumed:    Thu May  2 09:56:55 2024",
    "Status:           finished",
    "Duration:         0:10:00",
    "Total to scrub:   10.00GiB",
    "Rate:             17.00MiB/s",
    "Error summary:    no errors found",
]

SCRUB_TIME_BASIC = "Thu May  2 09:56:55 2024"
SCRUB_TIME_ISO = "2024-05-02 09:56:55"
# Of FakeBtrfs: a day after the scrubs in the records above.
CLOCK_START = statbtrfs.parse_scrub_time_to_epoch(SCRUB_TIME_BASIC) + 24 * 3600


def mountinfo_line(mount, mount_options="rw,relatime", super_options="rw,space_cache", n=40, device=None, parent=1, fstype="btrfs",
                   source="/dev/mapper/x"):
    """A /proc/self/mountinfo line for a mount: its own options, then (after " - ") its filesystem's. n: the id of the mount;
    parent: that of the mount it lies in; device: the number of its filesystem, "0:<n>" unless given."""
    return (f"{n} {parent} {device or f'0:{n}'} / {mount} {mount_options} shared:{n} - {fstype} {source} {super_options},"
            f"subvolid=5,subvol=/")


def install_mountinfo(monkeypatch, module, lines):
    """Serve ``lines`` as the contents of /proc/self/mountinfo."""
    monkeypatch.setattr(module, "read_mountinfo", lambda path=None: list(lines))


def uuid_for(n):
    return f"{n:08x}-0000-0000-0000-000000000000"


def make_show(uuid, *devices, used="1.00GiB"):
    """`btrfs filesystem show` output for one filesystem."""
    devices = devices or ("/dev/sda1",)
    lines = [f"Label: none  uuid: {uuid}", f"\tTotal devices {len(devices)} FS bytes used {used}"]
    lines += [f"\tdevid {i:4d} size 10.00GiB used 2.00GiB path {dev}" for i, dev in enumerate(devices, 1)]
    return lines


# One system disk with three subvolume mounts, plus a separate data pool.
SUBVOL_MOUNT_LINES = [
    "/dev/sda2 / btrfs rw,subvol=/@ 0 0",
    "/dev/sda2 /home btrfs rw,subvol=/@home 0 0",
    "/dev/sdb /mnt/pool btrfs rw 0 0",
    "/dev/sda2 /var/log btrfs rw,subvol=/@log 0 0",
]
SUBVOL_SHOWS = {
    "/": make_show(uuid_for(1), "/dev/sda2"),
    "/home": make_show(uuid_for(1), "/dev/sda2"),
    "/var/log": make_show(uuid_for(1), "/dev/sda2"),
    "/mnt/pool": make_show(uuid_for(2), "/dev/sdb", "/dev/sdc"),
}


def reply(lines):
    """lines as execute_commands gives them: a Reply, killed where lines are one of a killed command."""
    return statbtrfs.Reply(lines, getattr(lines, "killed", 0))


class CommandMap:
    """Stub for execute_command / execute_commands, and the scrub cancel: its reply by the same lookup, and its exit
    code from ``returncodes`` ({command: exit code}, 0 for any other)."""

    def __init__(self, mapping=None, default=None, returncodes=None):
        self.mapping = dict(mapping or {})
        self.default = [] if default is None else list(default)
        self.returncodes = dict(returncodes or {})
        self.calls = []

    @staticmethod
    def _norm(command):
        cmd = tuple(command)
        if cmd and cmd[0] == "sudo":
            cmd = cmd[1:]
        return cmd

    def _lookup(self, command):
        key = self._norm(command)
        return reply(self.mapping.get(key, self.default))

    def execute_command(self, command):
        self.calls.append(("cmd", list(command)))
        return self._lookup(command)

    def execute_commands(self, commands):
        self.calls.append(("cmds", [list(c) for c in commands]))
        return [self._lookup(c) for c in commands]

    def run_scrub_cancel(self, mount):
        command = ["btrfs", "scrub", "cancel", mount]
        return self.returncodes.get(self._norm(command), 0), self.execute_command(command)


def install_mounts(monkeypatch, module, lines):
    """Serve the mounts that ``lines`` of /proc/self/mounts describe, as /proc/self/mountinfo lists them: a source is one
    filesystem, and what is not mounted on / lies in it."""
    devices, table = {}, []
    for n, line in enumerate(lines, 40):
        source, mount, fstype, options = line.split(" ")[:4]
        device = devices.setdefault(source, f"0:{n}")
        table.append(mountinfo_line(mount, options, options, 1 if mount == "/" else n, device, 0 if mount == "/" else 1, fstype, source))
    install_mountinfo(monkeypatch, module, table)


def install_status(monkeypatch, module, per_mount):
    """Serve the mounts plus show/stats/scrub status output: {mount: (show, stats, scrub)}. Those whose show has the same uuid are
    mounts of one filesystem."""
    install_mounts(monkeypatch, module, [f"{module.parse_show_uuid(show) or mount} {mount} btrfs rw 0 0"
                                         for mount, (show, _stats, _scrub) in per_mount.items()])
    mapping = {}
    for mount, (show, stats, scrub) in per_mount.items():
        mapping[("btrfs", "filesystem", "show", mount)] = show
        mapping[("btrfs", "device", "stats", mount)] = stats
        mapping[("btrfs", "scrub", "status", mount)] = scrub
    return install_command_map(monkeypatch, CommandMap(mapping), module)


def install_command_map(monkeypatch, command_map, module):
    monkeypatch.setattr(module, "execute_command", command_map.execute_command)
    monkeypatch.setattr(module, "execute_commands", command_map.execute_commands)
    monkeypatch.setattr(module, "_run_scrub_cancel", command_map.run_scrub_cancel)
    return command_map


_SCRUB_DATE_RX = re.compile(r"[A-Z][a-z]{2} [A-Z][a-z]{2} [ \d]\d \d\d:\d\d:\d\d \d{4}")


class FakeBtrfs:
    """Simulated filesystems for -s / -w tests.

    Each mount is its own filesystem. start_scrub() marks a mount running; a running scrub
    finishes after ``polls`` status polls (int, or {mount: int}). ``running`` mounts start out
    running (started elsewhere), ``finished`` ones start out finished. ``start_results`` overrides
    start_scrub() per mount. ``interrupt_on_sleep`` raises KeyboardInterrupt on that sleep (1-based).
    ``old_progs`` answers `btrfs scrub status` as btrfs-progs 4.9.1 does. ``replies`` ({mount: [reply, ...]})
    answers that mount's status polls in turn, ``None`` leaving a poll to the simulation; a scrub goes on
    underneath. ``cancel_results`` ({mount: (exit code, reply)}) answers `btrfs scrub cancel` there instead of
    cancelling.
    """

    def __init__(self, mounts, polls=2, running=(), finished=(), errors=(), start_results=None,
                 clock=CLOCK_START, interrupt_on_sleep=None, stats_delay=0, old_progs=False, replies=None,
                 cancel_results=None):
        self.mounts = list(mounts)
        self.polls = polls
        self.state = {m: "never" for m in self.mounts}
        self.remaining = {}
        for m in running:
            self._run(m)
        for m in finished:
            self.state[m] = "finished"
        self.errors = set(errors)
        self.start_results = dict(start_results or {})
        self.clock = clock
        self.interrupt_on_sleep = interrupt_on_sleep
        self.sleeps = 0
        self.started = []    # (mount, clock)
        self.cancelled = []
        self.status_polls = 0
        self.stats_delay = stats_delay
        self.no_stats_yet = {}
        self.old_progs = old_progs
        self.replies = {m: list(r) for m, r in (replies or {}).items()}
        self.cancel_results = dict(cancel_results or {})
        self.dates = {}      # when the scrub in btrfs's record started, for one that start_scrub() started

    def _run(self, mount):
        self.state[mount] = "running"
        self.remaining[mount] = self.polls[mount] if isinstance(self.polls, dict) else self.polls

    # --- patched functions ---
    def start_scrub(self, mount):
        self.started.append((mount, self.clock))
        if mount in self.start_results:
            return self.start_results[mount]
        if self.state[mount] == "running":
            return "running", "ERROR: Scrub is already running."
        self._run(mount)
        self.no_stats_yet[mount] = self.stats_delay
        self.dates[mount] = datetime.fromtimestamp(self.clock).strftime("%a %b %d %H:%M:%S %Y")
        return "started", f"scrub started on {mount}"

    def run_scrub_cancel(self, mount):
        if mount in self.cancel_results:
            return self.cancel_results[mount]
        self.cancelled.append(mount)
        self.state[mount] = "aborted"
        return 0, ["scrub cancelled"]

    def execute_command(self, command):
        return self.execute_commands([command])[0]

    def execute_commands(self, commands):
        out = [reply(self._answer(c)) for c in commands]
        if any(c[:3] == ["btrfs", "scrub", "status"] for c in commands):
            self.status_polls += 1
            for m in [m for m, s in self.state.items() if s == "running"]:
                self.remaining[m] -= 1
                if self.remaining[m] <= 0:
                    self.state[m] = "finished"
        return out

    def _answer(self, command):
        lines = self._answer_undated(command)
        date = self.dates.get(command[-1]) if command[:3] == ["btrfs", "scrub", "status"] else None
        return [_SCRUB_DATE_RX.sub(date, line) for line in lines] if date else lines

    def _answer_undated(self, command):
        mount = command[-1]
        if command[:3] == ["btrfs", "filesystem", "show"]:
            return make_show(uuid_for(self.mounts.index(mount) + 1))
        if command[:3] == ["btrfs", "device", "stats"]:
            return list(STATS_ZERO)
        if command[:3] == ["btrfs", "scrub", "status"]:
            reply = self.replies[mount].pop(0) if self.replies.get(mount) else None
            if reply is not None:
                return list(reply)
            state = self.state[mount]
            if state == "running":
                if self.no_stats_yet.get(mount, 0) > 0:
                    self.no_stats_yet[mount] -= 1
                    return list(SCRUB_OLD_NEVER if self.old_progs else SCRUB_JUST_STARTED)
                return list(SCRUB_OLD_RUNNING if self.old_progs else SCRUB_RUNNING)
            if state == "finished":
                if self.old_progs:
                    return list(SCRUB_OLD_FINISHED_ERRORS if mount in self.errors else SCRUB_OLD_FINISHED_OK)
                return list(SCRUB_FINISHED_ERRORS if mount in self.errors else SCRUB_FINISHED_OK)
            if state == "aborted":
                return list(SCRUB_OLD_ABORTED if self.old_progs else SCRUB_ABORTED)
            return list(SCRUB_OLD_NEVER if self.old_progs else SCRUB_NEVER)
        return []

    def time(self):
        return self.clock

    def sleep(self, seconds):
        self.sleeps += 1
        if self.sleeps == self.interrupt_on_sleep:
            raise KeyboardInterrupt
        self.clock += seconds

    def install(self, monkeypatch, module):
        install_mounts(monkeypatch, module, [f"/dev/fs{n} {m} btrfs rw 0 0" for n, m in enumerate(self.mounts)])
        monkeypatch.setattr(module, "start_scrub", self.start_scrub)
        monkeypatch.setattr(module, "execute_command", self.execute_command)
        monkeypatch.setattr(module, "execute_commands", self.execute_commands)
        monkeypatch.setattr(module, "_run_scrub_cancel", self.run_scrub_cancel)
        monkeypatch.setattr(module.time, "time", self.time)
        monkeypatch.setattr(module.time, "monotonic", lambda: self.clock + 10_000)  # a base of its own, as on a host
        monkeypatch.setattr(module.time, "sleep", self.sleep)
        monkeypatch.setattr(module.multiCMD, "pretty_format_table", lambda rows, header=None, **k: "TABLE")
        return self


# The kernel's btrfs calls by their numbers, so that the fake answers each by its own: linux/ioctl.h's _IOC (direction 2
# read, 3 read and write; size; magic 0x94; number), with the numbers and the argument sizes of linux/btrfs.h
# (BTRFS_IOC_FS_INFO _IOR nr 31, btrfs_ioctl_fs_info_args 1024 bytes; DEV_INFO _IOWR 30, 4096 bytes; GET_DEV_STATS
# _IOWR 52, 1032 bytes; SPACE_INFO _IOWR 20, the 16-byte header; SYNC _IO 8). The same on x86 and ARM.
# Typed here from the header and checked by hand against it (2026-12-01), not read from it: a number wrong the same way
# in statbtrfs.py and here would pass.
def _ioc(direction, nr, size):
    return (direction << 30) | (size << 16) | (0x94 << 8) | nr


IOC = {"FS_INFO": _ioc(2, 31, 1024), "DEV_INFO": _ioc(3, 30, 4096), "GET_DEV_STATS": _ioc(3, 52, 1032),
       "SPACE_INFO": _ioc(3, 20, 16), "SYNC": _ioc(0, 8, 0)}
IOC_NAMES = {request: name for name, request in IOC.items()}
GiB = 1024 ** 3
NO_ERRORS = (0, 0, 0, 0, 0)
# The flags of the space slots the kernel gives (linux/btrfs_tree.h; the global reserve is bit 49).
DATA_RAID1, SYSTEM_RAID1, METADATA_RAID1, GLOBAL_RESERVE = 0x11, 0x12, 0x14, 1 << 49


def _u64(value):
    return value.to_bytes(8, sys.byteorder)


class FakeKernel:
    """The kernel as statbtrfs asks it, faked at the calls it makes: os.open of a mount or of a device path, and
    fcntl.ioctl on an open mount (BTRFS_IOC_FS_INFO, DEV_INFO, GET_DEV_STATS, SPACE_INFO, SYNC); a device path the
    kernel lists is its own name for os.path.realpath, and the name a device-mapper node has (/sys/block/dm-N/dm/name,
    /dev/mapper/<name>) is the fake's too, never the host's. The real kernel_fs_info and kernel_reading are put back
    (conftest replaces them); kernel_devices stays as the test sets it.

    mounts: {mount: fsid}. devices: {fsid: {devid: (path, counters)}}, counters the five numbers in the kernel's order
    (write, read, flush, corruption, generation), or the errno the counters call fails with (errno.ENODEV: none kept);
    a fsid not listed has one device, devid 1 at /dev/sda, with no errors. used: the used bytes of each space slot (data,
    system, metadata...); reserve: the used bytes of the global reserve's slot, which the kernel always gives, last, and
    only where the caller's buffer has room for it (None: no such slot, as no kernel has it). closed: mounts that do
    not open (EACCES, as a mode 700 directory for a user who is not root). not_btrfs: mounts that open and refuse every
    call (ENOTTY, another filesystem mounted over it). nodes: {device path: errno its open fails with, 0 for none}
    (ENOENT: not there; ENXIO: a node with no disk behind it); a device path the kernel lists opens. fails: {call
    name: errno} that call fails with (SYNC: EROFS as a forced read-only filesystem gives; it succeeds
    otherwise). dm_names: {"dm-3": "vg-data"}, each such node's name, whose /dev/mapper/<name> exists unless nodes says
    ENOENT for it; a dm node not listed has none (no such dm device). Any other path opens for real. calls: (mount,
    call name, devid)."""

    def __init__(self, mounts, devices=None, used=(GiB,), closed=(), not_btrfs=(), nodes=None, fails=None,
                 reserve=0, dm_names=None):
        self.mounts, self.devices, self.used, self.reserve = dict(mounts), dict(devices or {}), list(used), reserve
        self.closed, self.not_btrfs = set(closed), set(not_btrfs)
        self.nodes, self.fails, self.dm_names = dict(nodes or {}), dict(fails or {}), dict(dm_names or {})
        self.calls = []

    def _devices(self, fsid):
        return self.devices.get(fsid, {1: ("/dev/sda", NO_ERRORS)})

    def _is_device(self, path):
        return path in self.nodes or any(path == device for fsid in self.mounts.values()
                                         for device, _counters in self._devices(fsid).values())

    def _slots(self):
        """(flags, total, used) of each slot, as the kernel lists them: the block groups, then the global reserve."""
        flags = (DATA_RAID1, SYSTEM_RAID1, METADATA_RAID1)
        slots = [(flags[n % 3], 2 * used, used) for n, used in enumerate(self.used)]
        return slots + ([] if self.reserve is None else [(GLOBAL_RESERVE, 5 * 1024 ** 2, self.reserve)])

    def install(self, monkeypatch, tmp_path):
        real_open, real_realpath, real_exists = os.open, os.path.realpath, os.path.exists
        opened = {}

        def fake_open(path, flags, *args, **kwargs):
            if path in self.closed:
                raise PermissionError(errno.EACCES, os.strerror(errno.EACCES), path)
            if path in self.mounts or path in self.not_btrfs:
                fd = real_open(str(tmp_path), os.O_RDONLY | os.O_DIRECTORY)
                opened[fd] = path
                return fd
            if self._is_device(path):
                error = self.nodes.get(path, 0)
                if error:
                    raise OSError(error, os.strerror(error), path)
                return real_open(str(tmp_path), os.O_RDONLY)
            return real_open(path, flags, *args, **kwargs)

        def realpath(path, *args, **kwargs):
            return path if self._is_device(path) else real_realpath(path, *args, **kwargs)

        def exists(path):
            # /dev/mapper/<name> of a dm node the fake names; anything else is the host's
            if not str(path).startswith("/dev/mapper/"):
                return real_exists(path)
            return path in {f"/dev/mapper/{name}" for name in self.dm_names.values()} and not self.nodes.get(path, 0)

        def fake_builtin_open(path, *args, **kwargs):
            # statbtrfs' open() of /sys/block/<dm-N>/dm/name: the name and a newline, as the kernel gives it
            prefix, suffix = "/sys/block/", "/dm/name"
            if str(path).startswith(prefix) and str(path).endswith(suffix):
                name = self.dm_names.get(str(path)[len(prefix):-len(suffix)])
                if name is None:
                    raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), path)
                return io.StringIO(name + "\n")
            return open(path, *args, **kwargs)

        def ioctl(fd, request, buf=None, *args):
            mount, name = opened[fd], IOC_NAMES[request]
            devid = int.from_bytes(buf[0:8], sys.byteorder) if name in ("DEV_INFO", "GET_DEV_STATS") else None
            self.calls.append((mount, name, devid))
            if mount in self.not_btrfs:
                raise OSError(errno.ENOTTY, os.strerror(errno.ENOTTY))
            if name in self.fails:
                raise OSError(self.fails[name], os.strerror(self.fails[name]))
            fsid = self.mounts[mount]
            devices = self._devices(fsid)
            if name == "FS_INFO":
                assert len(buf) == 1024
                buf[0:8], buf[8:16] = _u64(max(devices)), _u64(len(devices))
                buf[16:32] = bytes.fromhex(fsid.replace("-", ""))
            elif name == "SPACE_INFO":
                slots = int.from_bytes(buf[0:8], sys.byteorder)
                kernel = self._slots()
                given = min(slots, len(kernel))
                assert len(buf) >= 16 + 24 * given
                buf[8:16] = _u64(given if slots else len(kernel))
                for n, (flags, total, used) in enumerate(kernel[:given]):
                    buf[16 + 24 * n:40 + 24 * n] = _u64(flags) + _u64(total) + _u64(used)
            elif name == "SYNC":
                assert buf is None
            elif devid not in devices:
                raise OSError(errno.ENODEV, os.strerror(errno.ENODEV))
            elif name == "DEV_INFO":
                assert len(buf) == 4096
                path = devices[devid][0].encode()
                assert len(path) < 1024  # the kernel's path field is 1024 bytes, ending in a NUL
                buf[3072:3072 + len(path)] = path
            else:
                assert len(buf) == 1032 and int.from_bytes(buf[8:16], sys.byteorder) == 5
                counters = devices[devid][1]
                if isinstance(counters, int):
                    raise OSError(counters, os.strerror(counters))
                for n, value in enumerate(counters):
                    buf[24 + 8 * n:32 + 8 * n] = _u64(value)

        monkeypatch.setattr(statbtrfs.os, "open", fake_open)
        monkeypatch.setattr(statbtrfs.os.path, "realpath", realpath)
        monkeypatch.setattr(statbtrfs.os.path, "exists", exists)
        monkeypatch.setattr(statbtrfs, "open", fake_builtin_open, raising=False)
        monkeypatch.setattr(statbtrfs.fcntl, "ioctl", ioctl)
        for name, real in _REAL_KERNEL.items():
            monkeypatch.setattr(statbtrfs, name, real, raising=False)
        return self
