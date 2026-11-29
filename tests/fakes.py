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
# 6.14 alike; 4.9.1 goes on to the next device, 6.14 stops). Made up: no run gave a failed query other than ENODEV (the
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


def mountinfo_line(mount, mount_options="rw,relatime", super_options="rw,space_cache", n=40):
    """A /proc/self/mountinfo line for a btrfs mount: its own options, then (after " - ") its filesystem's."""
    return f"{n} 1 0:{n} / {mount} {mount_options} shared:{n} - btrfs /dev/mapper/x {super_options},subvolid=5,subvol=/"


def install_mountinfo(monkeypatch, module, lines):
    """Serve ``lines`` as the contents of /proc/self/mountinfo (None: it can't be read)."""
    monkeypatch.setattr(module, "read_mountinfo", lambda path=None: None if lines is None else list(lines))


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
        if key in self.mapping:
            return list(self.mapping[key])
        return list(self.default)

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
    """Serve ``lines`` as the contents of /proc/self/mounts."""
    monkeypatch.setattr(module, "read_proc_mounts", lambda: list(lines))


def install_status(monkeypatch, module, per_mount):
    """Serve /proc/self/mounts plus show/stats/scrub status output: {mount: (show, stats, scrub)}."""
    install_mounts(monkeypatch, module, [f"/dev/sdx {mount} btrfs rw 0 0" for mount in per_mount])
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
                 clock=1_000_000.0, interrupt_on_sleep=None, stats_delay=0, old_progs=False, replies=None,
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
        out = [self._answer(c) for c in commands]
        if any(c[:3] == ["btrfs", "scrub", "status"] for c in commands):
            self.status_polls += 1
            for m in [m for m, s in self.state.items() if s == "running"]:
                self.remaining[m] -= 1
                if self.remaining[m] <= 0:
                    self.state[m] = "finished"
        return out

    def _answer(self, command):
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
        install_mounts(monkeypatch, module, [f"/dev/sdx {m} btrfs rw 0 0" for m in self.mounts])
        monkeypatch.setattr(module, "start_scrub", self.start_scrub)
        monkeypatch.setattr(module, "execute_command", self.execute_command)
        monkeypatch.setattr(module, "execute_commands", self.execute_commands)
        monkeypatch.setattr(module, "_run_scrub_cancel", self.run_scrub_cancel)
        monkeypatch.setattr(module.time, "time", self.time)
        monkeypatch.setattr(module.time, "sleep", self.sleep)
        monkeypatch.setattr(module.multiCMD, "pretty_format_table", lambda rows, header=None: "TABLE")
        return self
