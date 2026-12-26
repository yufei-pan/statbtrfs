"""The second read (0.49): poll_filesystems() polls again, once, every filesystem whose reading says a device is
missing, whose `btrfs filesystem show` reply has no filesystem in it (0.50; behind the per-command sudo fallback only
one of a btrfs that was killed, as its exit status says), or whose device stats reply btrfs answered with anything but
counters, in one batch for all of them, and the second reading counts. Behind the fallback a show reply with no
filesystem of a btrfs that was not killed (sudo's refusal) asks for nothing, and nothing beside it does either (0.51).
Every mode reads through it: the table, -d (at the start and at the end of -s and -w), and each poll of -s and -w, the
last one among them. It waits KERNEL_SETTLE_SECONDS first only where EL7's count (num_devices less the kernel's list)
says more is missing than `btrfs filesystem show` does.

Real, from runs on 2026-11-29 (kernel 6.1 with btrfs-progs 6.2; EL7, kernel 3.10.0-1160.119.1 with btrfs-progs 4.9.1),
each a moment while a device was added, removed or replaced on a healthy filesystem: show's MISSING as a device is
removed and the device stats that came with it (6.1), the device stats stopped at a replace's target (6.1), the empty-name
"No such device" line beside counters (6.1, as a device was added or removed), btrfs-progs 4.9.1 aborting in `device
stats` (EL7, the glibc lines cut after the backtrace) and in `filesystem show` (EL7, some rows of glibc's memory map left
out). Made up from them: EL7's count above its list (the kernel's answer as measured at a replace start: 3 counted, 2
listed), the replies of the second read (the healthy filesystem's), the filesystem's label, and the backtrace and memory
map of STATS_ABORT_REAL (the show abort's, under a device stats abort line as logged)."""
import signal
import types

import pytest

import statbtrfs
from fakes import (SCRUB_FAILED_LOCKED, SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_RUNNING, SCRUB_TIME_BASIC,
                   install_mounts, reply, uuid_for)


def _killed(*lines, by=signal.SIGABRT):
    """The reply of a command that this signal killed, with what it printed before."""
    return statbtrfs.Reply(lines, int(by))


# btrfs-progs 4.9.1 aborted behind the per-command sudo fallback on an EL7 terminal: glibc writes its lines to the
# terminal, not into the reply (measured on a pty: an empty reply, the dump on the terminal).
KILLED = _killed()


def _counters(*devices):
    return [f"[{device}].{name:<16} 0" for device in devices for name in
            ("write_io_errs", "read_io_errs", "flush_io_errs", "corruption_errs", "generation_errs")]


def _show(uuid, *paths, total=None, tail=("",)):
    return [f"Label: 'test'  uuid: {uuid}", f"\tTotal devices {total or len(paths)} FS bytes used 100.25MiB",
            *[f"\tdevid {n:4d} size 1.00GiB used 212.75MiB path {path}" for n, path in enumerate(paths, 1)], *tail]


HEALTHY_SHOW = _show("94e3a23c-6018-4bbd-a027-c90f5def3bd6", "/dev/loop0", "/dev/loop1")
HEALTHY_STATS = _counters("/dev/loop0", "/dev/loop1")
OPEN = (0, ["loop0", "loop1"], False)           # EL7: num_devices less the list, nothing missing
FLAGS_OPEN = (0, ["loop0", "loop1"], True)      # 6.1: no device flagged missing
HEALTHY = (HEALTHY_SHOW, HEALTHY_STATS, OPEN)

# 6.1, `btrfs device remove` of devid 3 as show ran: one MISSING. Two runs: in one the device stats beside it had the
# two other devices' counters only (HEALTHY_STATS: show's MISSING is all that says anything), in the other a "No such
# device" line for the device removed.
SHOW_REMOVE_MOMENT = [
    "Label: 'sample'  uuid: 94e3a23c-6018-4bbd-a027-c90f5def3bd6",
    "\tTotal devices 3 FS bytes used 100.25MiB",
    "\tdevid    1 size 1.00GiB used 212.75MiB path /dev/loop0",
    "\tdevid    2 size 1.00GiB used 212.75MiB path /dev/loop1",
    "\tdevid    3 size 0 used 0 path  MISSING",
    "",
]
STATS_REMOVE_MOMENT = _counters("/dev/loop0", "/dev/loop1") + [
    "ERROR: device stats ioctl failed on /dev/loop2: No such device"]
# 6.1, a device removed as btrfs-progs 6.2 listed them: "No such device" with no name.
STATS_EMPTY_NAME = _counters("/dev/loop0", "/dev/loop1") + ["ERROR: device stats ioctl failed on : No such device"]
# 6.1, a replace's start: btrfs-progs 6.2 stops at the first query that fails, the target's, so no counter at all.
STATS_STOPPED_AT_THE_TARGET = ["ERROR: device stats ioctl failed on /dev/loop2: No such device"]
# EL7, btrfs-progs 4.9.1 under back-to-back device adds: it printed the counters, then glibc aborted it (exit -6).
STATS_ABORTED = _killed(
    *_counters("/dev/loop0", "/dev/loop1", "/dev/loop2"),
    "*** Error in `btrfs': free(): invalid next size (normal): 0x000000000169a090 ***",
    "======= Backtrace: =========",
    "/lib64/libc.so.6(+0x81329)[0x7f022a87c329]",
    "btrfs[0x41690e]",
    "btrfs(main+0x82)[0x411ba2]",
)
# EL7, a replace's start or a device add: the kernel counts the new device before it lists it.
EL7_COUNT_MOMENT = (1, ["loop0", "loop1"], False)

# EL7, btrfs-progs 4.9.1 under back-to-back device adds (stdout then stderr; some rows of the memory map left out):
# glibc's abort line, its backtrace and its memory map, so the last line is a row of the map. A `device stats` abort
# and a `filesystem show` abort, each with its abort line as logged; both carry the backtrace and map logged for the
# show abort. The show abort has no filesystem in it: in 0.49 "Could not fetch complete info", exit 2, as root too.
_MEMORY_MAP_TAIL = """\
7faad9cee000-7faad9d0e000 r-xp 00000000 08:01 12630497                   /usr/lib64/liblzo2.so.2.0.0
7faad9d0e000-7faad9f0d000 ---p 00020000 08:01 12630497                   /usr/lib64/liblzo2.so.2.0.0
7faad9f0d000-7faad9f0e000 r--p 0001f000 08:01 12630497                   /usr/lib64/liblzo2.so.2.0.0
7faad9f0e000-7faad9f0f000 rw-p 00020000 08:01 12630497                   /usr/lib64/liblzo2.so.2.0.0
7faad9f0f000-7faad9f24000 r-xp 00000000 08:01 12583994                   /usr/lib64/libz.so.1.2.7
7faad9f24000-7faada123000 ---p 00015000 08:01 12583994                   /usr/lib64/libz.so.1.2.7
7faada123000-7faada124000 r--p 00014000 08:01 12583994                   /usr/lib64/libz.so.1.2.7
7faada124000-7faada125000 rw-p 00015000 08:01 12583994                   /usr/lib64/libz.so.1.2.7"""
_MEMORY_MAP_HEAD = """\
======= Memory map: ========
00400000-004a5000 r-xp 00000000 08:01 13198133                           /usr/sbin/btrfs
006a4000-006a8000 r--p 000a4000 08:01 13198133                           /usr/sbin/btrfs
006a8000-006aa000 rw-p 000a8000 08:01 13198133                           /usr/sbin/btrfs
006aa000-006af000 rw-p 00000000 00:00 0
01a96000-01ab7000 rw-p 00000000 00:00 0                                  [heap]
7faad94ee000-7faad9503000 r-xp 00000000 08:01 12582995                   /usr/lib64/libgcc_s-4.8.5-20150702.so.1
7faad9704000-7faad98c8000 r-xp 00000000 08:01 12583918                   /usr/lib64/libc-2.17.so
7faad9ad2000-7faad9ae9000 r-xp 00000000 08:01 12583948                   /usr/lib64/libpthread-2.17.so"""
_BACKTRACE = """\
======= Backtrace: =========
/lib64/libc.so.6(+0x7f474)[0x7faad9783474]
/lib64/libc.so.6(+0x8156b)[0x7faad978556b]
/lib64/libc.so.6(closedir+0xd)[0x7faad97c4f7d]
btrfs(get_fs_info+0x268)[0x4671c8]
btrfs[0x415913]
btrfs(main+0x82)[0x411ba2]
/lib64/libc.so.6(__libc_start_main+0xf5)[0x7faad9726555]
btrfs[0x411ca8]"""
STATS_ABORT_REAL = _killed(*("*** Error in `btrfs': corrupted size vs. prev_size: 0x0000000000760080 ***\n"
                             f"{_BACKTRACE}\n{_MEMORY_MAP_HEAD}\n{_MEMORY_MAP_TAIL}").splitlines())
SHOW_ABORT_REAL = _killed(*("*** Error in `btrfs': corrupted size vs. prev_size: 0x0000000001a9f290 ***\n"
                            f"{_BACKTRACE}\n{_MEMORY_MAP_HEAD}\n{_MEMORY_MAP_TAIL}").splitlines())

MOMENTS = {  # (show, stats, kernel) of the moment, and whether the second read waits first
    "el7-count-above-its-list": ((HEALTHY_SHOW, HEALTHY_STATS, EL7_COUNT_MOMENT), True),
    "6.1-show-missing-at-a-remove": ((SHOW_REMOVE_MOMENT, HEALTHY_STATS, FLAGS_OPEN), False),
    "6.1-show-missing-and-no-such-device-at-a-remove": ((SHOW_REMOVE_MOMENT, STATS_REMOVE_MOMENT, FLAGS_OPEN), False),
    "6.1-stats-no-such-device-with-no-name": ((HEALTHY_SHOW, STATS_EMPTY_NAME, FLAGS_OPEN), False),
    "6.1-stats-stopped-at-a-replace-target": ((HEALTHY_SHOW, STATS_STOPPED_AT_THE_TARGET, FLAGS_OPEN), False),
    "el7-btrfs-progs-aborted": ((HEALTHY_SHOW, STATS_ABORTED, OPEN), False),
    "el7-btrfs-progs-show-aborted": ((SHOW_ABORT_REAL, HEALTHY_STATS, OPEN), False),
}

# The scrub's time, in SCRUB_FINISHED_OK, is a day before the clock starts: -d 7 skips that filesystem.
CLOCK_START = statbtrfs.parse_scrub_time_to_epoch(SCRUB_TIME_BASIC) + 24 * 3600


def _run(monkeypatch, capsys, polls, argv=(), record=None):
    """Run statbtrfs (main()) with polls {mount: [(show, stats, kernel) or (show, stats, kernel, scrub), ...]}: a
    filesystem's first read, second read and so on (a read: a batch of commands with its `device stats` in it, and the
    kernel asked after it); the last repeats, and the scrub status is SCRUB_FINISHED_OK unless given. A command outside a
    read (the discovery's show, the scrub status that -d and -s ask for first) gets the reply of the read to come, or, for
    the scrub status of a mount in record ({mount: reply}), that one. Returns a namespace: code, rows, out (the output's
    lines), batches (the mounts each read held), events ("read" and "wait" in order), waits."""
    mounts = sorted(polls)
    install_mounts(monkeypatch, statbtrfs, [f"/dev/sd{chr(97 + n)} {mount} btrfs rw 0 0" for n, mount in
                                            enumerate(mounts)])
    reads = dict.fromkeys(mounts, 0)
    run = types.SimpleNamespace(rows=[], batches=[], events=[], waits=[], clock=[CLOCK_START])

    def poll(mount, index):
        entry = polls[mount][min(max(index, 0), len(polls[mount]) - 1)]
        return entry if len(entry) == 4 else entry + (SCRUB_FINISHED_OK,)

    def execute_commands(commands):
        batch = [command[-1] for command in commands if command[1:3] == ["device", "stats"]]
        if batch:
            run.batches.append(batch)
            run.events.append("read")
        for mount in batch:
            reads[mount] += 1
        replies = []
        for command in commands:
            mount = command[-1]
            show, stats, _kernel, scrub = poll(mount, reads[mount] - 1 if mount in batch else reads[mount])
            if mount not in batch:
                scrub = (record or {}).get(mount, scrub)
            replies.append(reply({"show": show, "stats": stats, "status": scrub}[command[2]]))
        return replies

    def sleep(seconds):
        run.waits.append(seconds)
        run.events.append("wait")
        run.clock[0] += seconds

    monkeypatch.setattr(statbtrfs, "execute_commands", execute_commands)
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: poll(mount, reads[mount] - 1)[2])
    monkeypatch.setattr(statbtrfs, "start_scrub", lambda mount: ("started", ""))
    monkeypatch.setattr(statbtrfs.time, "sleep", sleep)
    monkeypatch.setattr(statbtrfs.time, "time", lambda: run.clock[0])
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: run.clock[0])
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table",
                        lambda rows, header=None, **k: run.rows.extend(rows) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    run.code = statbtrfs.main()
    run.out = capsys.readouterr().out.splitlines()
    return run


def _clean(run):
    """Nothing in the run says a device is missing or its stats were not read."""
    return not any("missing" in row[1] for row in run.rows) and not any(
        "N/A" in line or "Could not" in line or "devices open" in line or "attention" in line for line in run.out)


# --- each moment is settled by the second read, in every mode -----------------------------------------------------

@pytest.mark.parametrize("moment", sorted(MOMENTS))
def test_the_table_settles_a_moment_with_one_more_read(monkeypatch, capsys, moment):
    first, waits = MOMENTS[moment]
    run = _run(monkeypatch, capsys, {"/mnt/a": [first, HEALTHY]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 2), run.out
    assert _clean(run), run.out
    # the wait, where there is one, comes before the read it is for: a read before it would see the same count
    assert run.events == (["read", "wait", "read"] if waits else ["read", "read"])
    assert run.waits == ([statbtrfs.KERNEL_SETTLE_SECONDS] if waits else [])


@pytest.mark.parametrize("moment", sorted(MOMENTS))
def test_dash_d_settles_a_moment_at_its_start(monkeypatch, capsys, moment):
    # -d skips the scrub of /mnt/a, scrubbed a day ago, and checks it: a healthy one stays out of the table.
    run = _run(monkeypatch, capsys, {"/mnt/a": [MOMENTS[moment][0], HEALTHY]}, ["-d", "7"])
    assert (run.code, run.rows, len(run.batches)) == (statbtrfs.EXIT_OK, [], 2), run.out
    assert _clean(run), run.out


@pytest.mark.parametrize("mode", ["-s", "-w"])
@pytest.mark.parametrize("moment", sorted(MOMENTS))
def test_dash_d_settles_a_moment_at_the_end_of_dash_s_and_dash_w(monkeypatch, capsys, moment, mode):
    # /mnt/b is skipped (scrubbed a day ago) and checked at the start and again at the end, where the moment lands.
    # /mnt/a is scrubbed (-s) or followed (-w) meanwhile.
    polls = {"/mnt/a": [HEALTHY + (SCRUB_RUNNING,), HEALTHY],
             "/mnt/b": [_on(HEALTHY, 2), _on(MOMENTS[moment][0], 2), _on(HEALTHY, 2)]}
    run = _run(monkeypatch, capsys, polls, [mode, "-d", "7", "-i", "1", "--scrub-command-lockout", "0"],
               record={"/mnt/a": SCRUB_NEVER})
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert _clean(run), run.out
    assert run.batches[-2:] == [["/mnt/b"], ["/mnt/b"]]  # the end's check, and its second read


@pytest.mark.parametrize("moment", sorted(MOMENTS))
def test_the_first_read_of_dash_w_settles_a_moment(monkeypatch, capsys, moment):
    # No scrub is running: -w ends after its first read, which lands in the moment.
    run = _run(monkeypatch, capsys, {"/mnt/a": [MOMENTS[moment][0], HEALTHY]}, ["-w", "-i", "1"])
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 2), run.out
    assert _clean(run), run.out


@pytest.mark.parametrize("moment", sorted(MOMENTS))
def test_the_read_again_for_an_unclear_scrub_status_settles_a_moment_too(monkeypatch, capsys, moment):
    # The scrub status could not be read at the first poll (locked): the poll after it lands in the moment, and is
    # read again once more for that, so three batches.
    polls = {"/mnt/a": [HEALTHY + (SCRUB_FAILED_LOCKED,), MOMENTS[moment][0] + (SCRUB_FINISHED_OK,), HEALTHY]}
    run = _run(monkeypatch, capsys, polls)
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 3), run.out
    assert _clean(run), run.out


@pytest.mark.parametrize("mode", ["-s", "-w"])
@pytest.mark.parametrize("moment", sorted(MOMENTS))
def test_the_last_poll_of_dash_s_and_dash_w_settles_a_moment(monkeypatch, capsys, moment, mode):
    # The scrub runs at the first poll and has finished at the second, which lands in the moment: it ends the run and
    # sets the exit code.
    first, _ = MOMENTS[moment]
    run = _run(monkeypatch, capsys, {"/mnt/a": [HEALTHY + (SCRUB_RUNNING,), first, HEALTHY]},
               [mode, "-i", "1", "--scrub-command-lockout", "0"], record={"/mnt/a": SCRUB_NEVER})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 3), run.out
    assert _clean(run), run.out
    assert "missing" not in run.rows[-1][1]


def _on(entry, n):
    """entry (show, stats, kernel[, scrub]) with show's uuid made uuid_for(n): another filesystem."""
    show = [f"Label: 'test'  uuid: {uuid_for(n)}" if line.startswith("Label:") else line for line in entry[0]]
    return (statbtrfs.Reply(show, getattr(entry[0], "killed", 0)),) + tuple(entry[1:])


# --- what the second read costs ------------------------------------------------------------------------------------

def test_a_healthy_poll_is_one_batch_with_no_wait(monkeypatch, capsys):
    run = _run(monkeypatch, capsys, {"/mnt/a": [HEALTHY]})
    assert (run.code, run.batches, run.waits) == (statbtrfs.EXIT_OK, [["/mnt/a"]], [])


@pytest.mark.parametrize("kernel, waits", [((1, ["loop0"], False), [0.5]), ((1, ["loop0"], True), [])],
                         ids=["el7-count", "6.1-flag"])
def test_a_state_that_stays_is_counted_after_exactly_one_more_read(monkeypatch, capsys, kernel, waits):
    # A device btrfs does not have open, that show lists as present: the second read says the same, and counts.
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, HEALTHY_STATS, kernel)]})
    assert (run.code, len(run.batches), run.waits) == (statbtrfs.EXIT_PROBLEMS, 2, waits)
    assert run.rows[0][1] == "/dev/loop0, /dev/loop1, 1 missing"
    assert "/mnt/a: btrfs does not have 1 of its devices open (open: loop0)." in run.out


def test_a_moment_that_stays_through_the_second_read_is_what_it_says(monkeypatch, capsys):
    # One more read, never two: the second reading counts, whatever it says.
    run = _run(monkeypatch, capsys, {"/mnt/a": [(SHOW_REMOVE_MOMENT, STATS_REMOVE_MOMENT, FLAGS_OPEN), HEALTHY]})
    assert len(run.batches) == 2
    run = _run(monkeypatch, capsys, {"/mnt/a": [(SHOW_REMOVE_MOMENT, STATS_REMOVE_MOMENT, FLAGS_OPEN)] * 2 + [HEALTHY]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_PROBLEMS, 2)
    assert run.rows[0][1] == "/dev/loop0, /dev/loop1, 1 missing"


def test_k_filesystems_share_one_second_batch_and_one_wait(monkeypatch, capsys):
    # Two moments that each wait (EL7's count) and one that does not, beside a healthy filesystem: one batch for the
    # three, after one wait.
    count = (_show(uuid_for(1), "/dev/loop0", "/dev/loop1"), HEALTHY_STATS, EL7_COUNT_MOMENT)
    polls = {"/mnt/a": [count, _on(HEALTHY, 1)],
             "/mnt/b": [_on(count, 2), _on(HEALTHY, 2)],
             "/mnt/c": [_on((SHOW_REMOVE_MOMENT, STATS_REMOVE_MOMENT, FLAGS_OPEN), 3), _on(HEALTHY, 3)],
             "/mnt/d": [_on(HEALTHY, 4)]}
    run = _run(monkeypatch, capsys, polls)
    assert run.code == statbtrfs.EXIT_OK, run.out
    assert run.batches == [["/mnt/a", "/mnt/b", "/mnt/c", "/mnt/d"], ["/mnt/a", "/mnt/b", "/mnt/c"]]
    assert run.events == ["read", "wait", "read"]
    assert _clean(run), run.out


@pytest.mark.parametrize("kernel", [(1, ["loop0"], True), (1, ["loop0"], False)],
                         ids=["6.1-flag", "el7-count-equal-to-show"])
def test_no_wait_where_the_kernel_flags_its_devices_or_counts_no_more_than_show(monkeypatch, capsys, kernel):
    # The wait is for EL7's count running ahead of its list: not for the kernel's own flags, and not where show already
    # says as much as the count (a device that is gone, that both see).
    show = _show("94e3a23c-6018-4bbd-a027-c90f5def3bd6", "/dev/loop0", total=2, tail=("\t*** Some devices missing", ""))
    run = _run(monkeypatch, capsys, {"/mnt/a": [(show, HEALTHY_STATS, kernel)]})
    assert (run.code, len(run.batches), run.waits) == (statbtrfs.EXIT_PROBLEMS, 2, [])


def test_a_stats_reply_shorter_than_shows_list_with_no_failed_line_is_read_once_and_healthy(monkeypatch, capsys):
    # A device added as the commands ran, shown by show and not yet by the device stats: the reply's own lines say
    # nothing failed.
    show = _show("94e3a23c-6018-4bbd-a027-c90f5def3bd6", "/dev/mapper/target", "/dev/loop0", "/dev/loop1")
    run = _run(monkeypatch, capsys, {"/mnt/a": [(show, HEALTHY_STATS, (0, ["dm-0", "loop0", "loop1"], False))]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 1), run.out
    assert run.out == ["TABLE"]


def _behind_sudo(monkeypatch):
    """Each btrfs command runs through sudo (the per-command fallback)."""
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: None)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", True)


# EL7, btrfs-progs 4.9.1 aborted before it printed a counter (glibc's lines cut after the backtrace).
STATS_ABORTED_EARLY = _killed(
    "*** Error in `btrfs': corrupted size vs. prev_size: 0x0000000000caa080 ***",
    "======= Backtrace: =========",
    "/lib64/libc.so.6(+0x7f474)[0x7f45608e5474]",
    "/lib64/libc.so.6(+0x8156b)[0x7f45608e756b]",
    "/lib64/libc.so.6(closedir+0xd)[0x7f4560926f7d]",
    "btrfs(get_fs_info+0x268)[0x4671c8]",
)

REFUSED = ["sudo: a password is required"]


@pytest.mark.parametrize("show, kernel, code", [(HEALTHY_SHOW, OPEN, statbtrfs.EXIT_FAILURE),
                                                (SHOW_REMOVE_MOMENT, FLAGS_OPEN, statbtrfs.EXIT_PROBLEMS),
                                                (HEALTHY_SHOW, EL7_COUNT_MOMENT, statbtrfs.EXIT_PROBLEMS)],
                         ids=["healthy", "show-says-missing", "kernel-says-missing"])
def test_behind_sudo_a_reply_with_no_line_of_btrfs_is_not_asked_again(monkeypatch, capsys, show, kernel, code):
    # A reply with no line btrfs wrote can be sudo's refusal, and each refusal can count as a failed login: it is a
    # failed read at once, whatever show or the kernel says about a device (a rule that allows show and refuses stats).
    _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [(show, REFUSED, kernel), HEALTHY]})
    assert (run.code, len(run.batches), run.waits) == (code, 1, [])
    assert "Could not read the device stats of /mnt/a: sudo: a password is required." in run.out


def test_behind_sudo_a_4_9_1_abort_before_a_counter_is_read_again(monkeypatch, capsys):
    # The abort is btrfs's own (sudo's refusal exits 1): read again as it is as root (EL7 under back-to-back device
    # adds: 138 of 223 device stats aborts had no counter before them).
    _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, STATS_ABORTED_EARLY, OPEN), HEALTHY]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 2), run.out
    assert _clean(run), run.out


# What a killed btrfs leaves where nothing in the reply says so: an EL7 terminal (glibc's lines go there), a crash, the
# kernel's OOM killer. "stats-after-one-device" lacks a device's counters, and its lines alone read as whole.
CUT = {
    "show": (KILLED, HEALTHY_STATS),
    "stats-before-a-counter": (HEALTHY_SHOW, KILLED),
    "stats-after-one-device": (HEALTHY_SHOW, _killed(*_counters("/dev/loop0"))),
    "stats-by-a-crash": (HEALTHY_SHOW, _killed(*_counters("/dev/loop0"), by=signal.SIGSEGV)),
    "stats-by-sigkill": (HEALTHY_SHOW, _killed(by=signal.SIGKILL)),
    "both": (KILLED, KILLED),
}


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
@pytest.mark.parametrize("cut", sorted(CUT))
def test_a_reply_of_a_killed_btrfs_is_read_again_whatever_it_holds(monkeypatch, capsys, cut, sudo):
    # Up to 0.54, behind sudo an empty one was a failed read (exit 2), and one cut after a device's counters read as
    # whole, as root too (where the kernel can't be asked and the commands run).
    if sudo:
        _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [CUT[cut] + (OPEN,), HEALTHY]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 2), run.out
    assert _clean(run), run.out


@pytest.mark.parametrize("stats, said, counters", [
    (STATS_ABORTED_EARLY, "*** Error in `btrfs': corrupted size vs. prev_size: 0x0000000000caa080 ***", "N/A"),
    (KILLED, "btrfs was killed by signal 6", "N/A"),
    (_killed(*_counters("/dev/loop0"), by=signal.SIGSEGV), "btrfs was killed by signal 11", "0"),
], ids=["glibcs-line", "empty", "after-one-device"])
def test_behind_sudo_an_abort_that_stays_is_a_failed_read_after_one_more_read(monkeypatch, capsys, stats, said, counters):
    # The counters printed before it are shown, as those beside a query that failed are, and they are not the whole.
    _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, stats, OPEN)]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_FAILURE, 2), run.out
    assert f"Could not read the device stats of /mnt/a: {said}." in run.out, run.out
    assert run.rows[0][3:8] == [counters] * 5


def test_behind_sudo_a_show_that_is_killed_twice_says_so(monkeypatch, capsys):
    _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [(KILLED, HEALTHY_STATS, OPEN)]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_FAILURE, 2), run.out
    assert "Could not fetch complete info for /mnt/a: btrfs was killed by signal 6. Skipping..." in run.out, run.out


@pytest.mark.parametrize("moment", ["6.1-stats-stopped-at-a-replace-target", "el7-btrfs-progs-aborted",
                                    "el7-btrfs-progs-show-aborted"])
def test_behind_sudo_a_moment_btrfs_answered_is_read_again(monkeypatch, capsys, moment):
    # A `filesystem show` abort too (EL7 with no terminal: glibc's lines in the reply), and the device stats reply beside
    # it is btrfs's.
    _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [MOMENTS[moment][0], HEALTHY]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 2), run.out
    assert _clean(run), run.out


@pytest.mark.parametrize("show", [REFUSED, []], ids=["refused", "empty"])
def test_behind_sudo_a_show_reply_with_no_filesystem_and_no_line_of_btrfs_is_not_asked_again(monkeypatch, capsys,
                                                                                               show):
    # Two replies with no line of btrfs's, of a command that was not killed: sudo's refusal (a rule that allows `device
    # stats` and not `filesystem show`), where asking again can count another failed login; and an empty one, which
    # nothing tells from it.
    # The device stats here are counters and the kernel's count is level, so only the show reply could ask; where the
    # device stats or the kernel ask, see the next test.
    _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [(show, HEALTHY_STATS, OPEN), HEALTHY]})
    assert (run.code, len(run.batches), run.waits) == (statbtrfs.EXIT_FAILURE, 1, [])
    assert [line for line in run.out if line.startswith("Could not fetch complete info for /mnt/a")], run.out


# Behind the fallback, `filesystem show` replies with no filesystem, of a command that was not killed, where `device
# stats` is let through (a sudoers rule that lists btrfs's subcommands and leaves show out): sudo's refusals, an empty
# reply (as above), and btrfs's own error line, which is btrfs's but not a shape the rule matches (it does not match
# btrfs's error texts).
NOT_BTRFS_SHOWS = {
    "refused": REFUSED,
    "not-allowed": ["Sorry, user op is not allowed to execute '/usr/bin/btrfs filesystem show /mnt/a' as root on host."],
    "empty": [],
    "btrfs-error": ["ERROR: getting device info for /mnt/a failed: Operation not permitted", ""],
}
# What else asks for a second read: the device stats (a failed query's own line; an abort, after counters or before any)
# and the kernel (EL7's count above its list, which a degraded mount shows at every read; 6.1's flags).
OTHER_ASKS = {
    "stats-no-such-device": (STATS_REMOVE_MOMENT, OPEN),
    "stats-stopped-at-a-replace-target": (STATS_STOPPED_AT_THE_TARGET, OPEN),
    "stats-aborted": (STATS_ABORTED, OPEN),
    "stats-aborted-before-a-counter": (STATS_ABORTED_EARLY, OPEN),
    "el7-kernel-count": (HEALTHY_STATS, EL7_COUNT_MOMENT),
    "6.1-kernel-flag": (HEALTHY_STATS, (1, ["loop0"], True)),
}


@pytest.mark.parametrize("ask", sorted(OTHER_ASKS))
@pytest.mark.parametrize("show", sorted(NOT_BTRFS_SHOWS))
def test_behind_sudo_a_show_reply_of_sudos_is_not_asked_again_whatever_else_asks(monkeypatch, capsys, show, ask):
    # A second read runs all three commands again: a show reply that can be sudo's refusal would be asked again, one
    # more refused sudo that pam_faillock can count (0.49 and 0.50 did). The reading is the one read's: no row, exit 2.
    _behind_sudo(monkeypatch)
    stats, kernel = OTHER_ASKS[ask]
    run = _run(monkeypatch, capsys, {"/mnt/a": [(NOT_BTRFS_SHOWS[show], stats, kernel), HEALTHY]})
    assert (run.code, run.rows, len(run.batches), run.waits) == (statbtrfs.EXIT_FAILURE, [], 1, []), run.out
    assert [line for line in run.out if line.startswith("Could not fetch complete info for /mnt/a")], run.out


@pytest.mark.parametrize("ask", sorted(OTHER_ASKS))
def test_behind_sudo_a_show_reply_of_btrfs_lets_the_others_ask(monkeypatch, capsys, ask):
    # The filesystem in it: a line btrfs wrote, so sudo let show run and asking again can't be refused; the other
    # reading is the only reason to ask. (A show abort that asks by itself is in the moments above.)
    _behind_sudo(monkeypatch)
    stats, kernel = OTHER_ASKS[ask]
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, stats, kernel), HEALTHY]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 2), run.out
    assert _clean(run), run.out


@pytest.mark.parametrize("ask", sorted(OTHER_ASKS))
def test_run_as_root_the_same_asks_are_read_again(monkeypatch, capsys, ask):
    # No sudo to refuse: the reading that asks, beside a whole show, starts the second read (and settles each, as the
    # moments above do). A show reply with no filesystem asks by itself, as root: see the tests below.
    stats, kernel = OTHER_ASKS[ask]
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, stats, kernel), HEALTHY]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_OK, 2), run.out
    assert _clean(run), run.out


def test_behind_sudo_a_show_abort_beside_a_device_stats_reply_of_sudos_is_not_asked_again(monkeypatch, capsys):
    # The device stats reply can be sudo's refusal: nothing is asked again, the show abort neither.
    _behind_sudo(monkeypatch)
    run = _run(monkeypatch, capsys, {"/mnt/a": [(SHOW_ABORT_REAL, REFUSED, OPEN), HEALTHY]})
    assert (run.code, len(run.batches), run.waits) == (statbtrfs.EXIT_FAILURE, 1, [])


@pytest.mark.parametrize("stats", [STATS_ABORTED_EARLY, []], ids=["aborted-before-a-counter", "empty"])
def test_run_as_root_any_reply_that_is_not_counters_only_is_read_again(monkeypatch, capsys, stats):
    # No sudo to refuse it: the reply is btrfs's, and a 4.9.1 abort is a moment.
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, stats, OPEN), HEALTHY]})
    assert (run.code, len(run.batches), run.waits) == (statbtrfs.EXIT_OK, 2, []), run.out
    assert _clean(run), run.out


@pytest.mark.parametrize("show", [SHOW_ABORT_REAL, [], REFUSED], ids=["aborted", "empty", "any-other-line"])
def test_run_as_root_a_show_reply_with_no_filesystem_is_read_again(monkeypatch, capsys, show):
    # No sudo to refuse it: the reply is btrfs's. A 4.9.1 abort is a moment (0.49 said "Could not fetch complete
    # info" and exited 2); as root the reply is btrfs's, whatever it holds, an empty one too.
    run = _run(monkeypatch, capsys, {"/mnt/a": [(show, HEALTHY_STATS, OPEN), HEALTHY]})
    assert (run.code, len(run.batches), run.waits) == (statbtrfs.EXIT_OK, 2, []), run.out
    assert _clean(run), run.out


def test_run_as_root_a_failure_that_stays_is_counted_after_one_more_read(monkeypatch, capsys):
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, STATS_ABORTED_EARLY, OPEN)]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_FAILURE, 2)
    assert "Could not read the device stats of /mnt/a: *** Error in `btrfs': corrupted size vs. prev_size: " \
           "0x0000000000caa080 ***." in run.out


def test_a_device_stats_abort_that_stays_names_glibcs_abort_line_not_a_memory_map_row(monkeypatch, capsys):
    run = _run(monkeypatch, capsys, {"/mnt/a": [(HEALTHY_SHOW, STATS_ABORT_REAL, OPEN)]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_FAILURE, 2)
    assert ("Could not read the device stats of /mnt/a: *** Error in `btrfs': corrupted size vs. prev_size: "
            "0x0000000000760080 ***.") in run.out, run.out
    assert not any("libz" in line for line in run.out)


def test_a_filesystem_show_abort_that_stays_names_glibcs_abort_line_not_a_memory_map_row(monkeypatch, capsys):
    # Counted after one more read, never two.
    run = _run(monkeypatch, capsys, {"/mnt/a": [(SHOW_ABORT_REAL, HEALTHY_STATS, OPEN)]})
    assert (run.code, len(run.batches)) == (statbtrfs.EXIT_FAILURE, 2)
    assert ("Could not fetch complete info for /mnt/a: *** Error in `btrfs': corrupted size vs. prev_size: "
            "0x0000000001a9f290 ***. Skipping...") in run.out, run.out
    assert not any("libz" in line for line in run.out)


def test_the_second_read_reads_everything_again_and_keeps_it_whole(monkeypatch, capsys):
    # The scrub status and the kernel come from the second read too, not mixed with the first.
    first = (SHOW_REMOVE_MOMENT, STATS_REMOVE_MOMENT, FLAGS_OPEN, SCRUB_RUNNING)
    run = _run(monkeypatch, capsys, {"/mnt/a": [first, HEALTHY]})
    assert run.code == statbtrfs.EXIT_OK
    assert run.rows[0][8] == "finished"
