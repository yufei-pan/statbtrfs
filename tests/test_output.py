"""Exit codes, colour, buffering and the redraw screen (#4)."""
import functools

import pytest

import statbtrfs
from fakes import (
    CLOCK_START,
    SCRUB_ABORTED,
    SCRUB_FINISHED_ERRORS,
    SCRUB_FINISHED_OK,
    SHOW_DEGRADED,
    SHOW_DEGRADED_OLD_REAL,
    SHOW_INCOMPLETE,
    SHOW_SPACE_PATH,
    STATS_DEGRADED_OLD_REAL,
    STATS_MULTI_DEVICE,
    STATS_SPACE_PATH,
    STATS_ZERO,
    SCRUB_FAILED_LOCKED_WARNING,
    SCRUB_FAILED_READ,
    SCRUB_FAILED_READ_MODERN,
    SCRUB_NEVER,
    SCRUB_OLD_INTERRUPTED,
    SCRUB_RUNNING,
    FakeBtrfs,
    install_status,
    make_show,
    make_stats,
    mountinfo_line,
    uuid_for,
)

HEALTHY = (make_show(uuid_for(1)), STATS_ZERO, SCRUB_FINISHED_OK)
# fakes.STATS_NONZERO's counts, of a device that is not the one that failed
STATS_NONZERO_SDA = ["[/dev/sda1].write_io_errs    0", "[/dev/sda1].read_io_errs     3",
                     "[/dev/sda1].flush_io_errs    0", "[/dev/sda1].corruption_errs  12",
                     "[/dev/sda1].generation_errs  1"]


def _run(monkeypatch, argv, table=True):
    if table:
        monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None, **k: "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"] + argv)
    return statbtrfs.main()


def _tty(monkeypatch, is_tty):
    monkeypatch.setattr(statbtrfs.sys.stdout, "isatty", lambda: is_tty, raising=False)


# --- exit codes ---------------------------------------------------------------

def test_exit_ok_when_healthy(monkeypatch):
    install_status(monkeypatch, statbtrfs, {"/mnt/a": HEALTHY})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_OK == 0


@pytest.mark.parametrize(
    "status",
    [
        (make_show(uuid_for(1), "/dev/nvme0n1", "/dev/nvme1n1"), STATS_MULTI_DEVICE, SCRUB_FINISHED_OK),
        (make_show(uuid_for(1)), STATS_ZERO, SCRUB_FINISHED_ERRORS),
        (SHOW_DEGRADED, make_stats("/dev/nvme0n1", "/dev/nvme1n1"), SCRUB_FINISHED_OK),
    ],
    ids=["device-errors", "scrub-errors", "degraded"],
)
def test_exit_problems_found(monkeypatch, status):
    install_status(monkeypatch, statbtrfs, {"/mnt/a": status, "/mnt/b": (make_show(uuid_for(2)),) + HEALTHY[1:]})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_PROBLEMS == 1


def test_exit_failure_when_no_mounts(monkeypatch):
    install_status(monkeypatch, statbtrfs, {})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE == 2


def test_exit_failure_when_pattern_matches_nothing(monkeypatch):
    install_status(monkeypatch, statbtrfs, {"/mnt/a": HEALTHY})
    assert _run(monkeypatch, ["nothing-matches"]) == statbtrfs.EXIT_FAILURE


def test_exit_failure_when_a_filesystem_cannot_be_read(monkeypatch):
    install_status(monkeypatch, statbtrfs, {"/mnt/a": HEALTHY, "/mnt/b": (SHOW_INCOMPLETE, STATS_ZERO, SCRUB_FINISHED_OK)})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE


@pytest.mark.parametrize("left_out", ["Label:", "\tTotal devices"], ids=["no-uuid", "no-bytes-used"])
def test_a_show_reply_without_its_uuid_or_its_bytes_used_has_no_filesystem_in_it(monkeypatch, capsys, left_out):
    # The filesystem is its uuid, its bytes used and a device: a reply short of one says nothing of it (a note, exit 2,
    # no row), however many devices it lists.
    show = [line for line in make_show(uuid_for(1)) if not line.startswith(left_out)]
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (show, STATS_ZERO, SCRUB_FINISHED_OK)})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert "Could not fetch complete info for /mnt/a" in capsys.readouterr().out


@pytest.mark.parametrize("scrub", ["SCRUB_ABORTED", "SCRUB_OLD_ABORTED", "SCRUB_OLD_INTERRUPTED"])
def test_exit_failure_when_the_last_scrub_did_not_complete(monkeypatch, capsys, scrub):
    import fakes
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)  # the re-reads
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (make_show(uuid_for(1)), STATS_ZERO, getattr(fakes, scrub))})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert "The last scrub of /mnt/a did not complete" in capsys.readouterr().out


@pytest.mark.parametrize("scrub", ["SCRUB_FAILED_LOCKED", "SCRUB_FAILED_LOCKED_WARNING", "SCRUB_FAILED_READ",
                                   "SCRUB_FAILED_READ_MODERN"])
def test_exit_failure_when_the_scrub_status_cannot_be_read(monkeypatch, capsys, scrub):
    import fakes
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)  # the re-reads
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (make_show(uuid_for(1)), STATS_ZERO, getattr(fakes, scrub))})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert "Could not read the scrub status of /mnt/a" in capsys.readouterr().out


# Replies a command gives where sudo refused it (a sudoers rule that lists some btrfs subcommands; `sudo -n` with no
# remembered password; btrfs missing from sudo's PATH) or btrfs failed, and what the note about it then adds: the
# reply's last line, without its full stop.
REFUSALS = [
    pytest.param([], "", id="empty"),
    pytest.param(["sudo: a password is required"], ": sudo: a password is required", id="password"),
    pytest.param(["Sorry, user op is not allowed to execute '/usr/bin/btrfs device stats /mnt/a' as root on host."],
                 ": Sorry, user op is not allowed to execute '/usr/bin/btrfs device stats /mnt/a' as root on host",
                 id="not-allowed"),
    pytest.param(["sudo: btrfs: command not found"], ": sudo: btrfs: command not found", id="no-btrfs"),
    pytest.param(["ERROR: getting device info for /mnt/a failed: Operation not permitted", ""],
                 ": ERROR: getting device info for /mnt/a failed: Operation not permitted", id="btrfs-error"),
]


@pytest.mark.parametrize("stats, said", REFUSALS)
def test_exit_failure_when_the_device_stats_cannot_be_read(monkeypatch, capsys, stats, said):
    # Not "0 errors": the row says N/A, a note says why it is not green, and the exit code is 2, as for a scrub status
    # that could not be read.
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (make_show(uuid_for(1)), stats, SCRUB_FINISHED_OK)})
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    assert f"Could not read the device stats of /mnt/a{said}." in capsys.readouterr().out.splitlines()
    assert [row[3:8] for row in rows] == [["N/A"] * 5]


@pytest.mark.parametrize("show, said", REFUSALS)
def test_a_filesystem_that_could_not_be_read_is_noted_with_what_was_said(monkeypatch, capsys, show, said):
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (show, STATS_ZERO, SCRUB_FINISHED_OK)})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert f"Could not fetch complete info for /mnt/a{said}. Skipping..." in capsys.readouterr().out.splitlines()


@pytest.mark.parametrize("scrub, said", REFUSALS[:4] + [
    pytest.param(SCRUB_FAILED_LOCKED_WARNING, ": WARNING: failed to open status file: Resource temporarily unavailable",
                 id="locked"),
    pytest.param(SCRUB_FAILED_READ, ": WARNING: failed to read status: Connection reset by peer", id="failed-read"),
    pytest.param(SCRUB_FAILED_READ_MODERN, ": WARNING: failed to read status: Connection reset by peer",
                 id="failed-read-modern")])
def test_a_scrub_status_that_could_not_be_read_is_noted_with_what_was_said(monkeypatch, capsys, scrub, said):
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)  # the re-reads
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (make_show(uuid_for(1)), STATS_ZERO, scrub)})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert f"Could not read the scrub status of /mnt/a{said}." in capsys.readouterr().out.splitlines()


def test_device_stats_that_lack_a_missing_devices_counters_are_noted(monkeypatch, capsys):
    # A degraded mount (show counts the device as missing) whose missing device's query failed: btrfs's own line says
    # so.
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)
    stats = STATS_DEGRADED_OLD_REAL[:5] + ["ERROR: device stats ioctl failed on /tmp/sample/nodes/a2: "
                                           "Operation not permitted"]
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (SHOW_DEGRADED_OLD_REAL, stats, SCRUB_FINISHED_OK)})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_PROBLEMS  # the missing device is a problem
    assert ("Could not read the device stats of /mnt/a: ERROR: device stats ioctl failed on "
            "/tmp/sample/nodes/a2: Operation not permitted.") in capsys.readouterr().out


def test_a_missing_device_whose_query_failed_with_enodev_is_counted_missing_not_unread(monkeypatch, capsys):
    # The reply is made up (EL7 keeps counters for its own missing devices): ENODEV is N/A, and `missing` counts it.
    stats = STATS_DEGRADED_OLD_REAL[:5] + ["ERROR: device stats ioctl failed on /tmp/sample/nodes/a2: No such device"]
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (SHOW_DEGRADED_OLD_REAL, stats, SCRUB_FINISHED_OK)})
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_PROBLEMS  # the missing device is a problem
    assert capsys.readouterr().out.splitlines() == [
        "TABLE", "/mnt/a: 1 of its devices missing.",
        "/mnt/a: error counters N/A for /tmp/sample/nodes/a2 (btrfs answered \"No such device\")."]
    assert rows[0][1].endswith(", 1 missing")


def test_a_device_whose_query_failed_with_enodev_is_not_missing_or_unread_where_show_lists_it_present(monkeypatch,
                                                                                                    capsys):
    # The same reply beside a show that lists the device present: N/A and a note, nothing missing, nothing unread: exit 0.
    show = make_show(uuid_for(1), "/dev/sda1", "/dev/sdb1")
    stats = STATS_ZERO[:5] + ["ERROR: device stats ioctl failed on /dev/sdb1: No such device"]
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (show, stats, SCRUB_FINISHED_OK)})
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)
    assert statbtrfs.main() == statbtrfs.EXIT_OK
    assert "missing" not in rows[0][1]


# A reply with the counters of some devices only: the others' query failed. What was read is shown and counts.
@pytest.mark.parametrize("stats_b, code", [(STATS_ZERO, statbtrfs.EXIT_FAILURE),
                                           (STATS_NONZERO_SDA, statbtrfs.EXIT_PROBLEMS)], ids=["zero", "errors"])
def test_device_stats_of_some_devices_only_are_noted(monkeypatch, capsys, stats_b, code):
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)
    show = make_show(uuid_for(1), "/dev/sda1", "/dev/sdb1")
    stats = stats_b + ["ERROR: device stats ioctl failed on /dev/sdb1: Operation not permitted"]
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (show, stats, SCRUB_FINISHED_OK)})
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == code
    assert ("Could not read the device stats of /mnt/a: ERROR: device stats ioctl failed on "
            "/dev/sdb1: Operation not permitted." in capsys.readouterr().out)
    counts = [statbtrfs.color_error_count(n) for n in (0, 3, 0, 12, 1)] if stats_b is STATS_NONZERO_SDA else \
        [statbtrfs.color_error_count(0)] * 5
    assert [row[3:8] for row in rows] == [counts]


@pytest.mark.parametrize("show, stats, counts", [(SHOW_DEGRADED_OLD_REAL, STATS_DEGRADED_OLD_REAL, (0, 0, 0, 0, 0)),
                                                 (SHOW_SPACE_PATH, STATS_SPACE_PATH, (0, 4, 0, 2, 0))],
                         ids=["degraded", "space-in-path"])
def test_device_stats_of_every_device_need_no_note(monkeypatch, capsys, show, stats, counts):
    # Real btrfs-progs 4.9.1: a degraded mount's stats list the missing device too (show counts it as missing: a
    # problem, exit 1, with 0 errors in the row), and a path with a space is a device like any other (its two non-zero
    # counts are in the row, exit 1).
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (show, stats, SCRUB_FINISHED_OK)})
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_PROBLEMS
    assert "device stats" not in capsys.readouterr().out
    assert [row[3:8] for row in rows] == [[statbtrfs.color_error_count(n) for n in counts]]


def test_scrub_run_does_not_end_green_over_unreadable_device_stats(monkeypatch, capsys):
    replies = install_status(monkeypatch, statbtrfs, {"/mnt/a": (make_show(uuid_for(1)), [], SCRUB_NEVER)})
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)

    def start(command):
        replies.mapping[("btrfs", "scrub", "status", "/mnt/a")] = SCRUB_FINISHED_OK
        return 0, "scrub started"
    monkeypatch.setattr(statbtrfs, "run_detached", start)
    assert _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"]) == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "Could not read the device stats of /mnt/a." in out
    assert "Scrubs ended; some checks could not be made: see the notes above." in out


# A one-shot read that lands on a collision with another reader, or on the moment a scrub ends, reads again.

@pytest.mark.parametrize("old_progs", [False, True])
def test_plain_run_reads_again_after_a_locked_reply(monkeypatch, old_progs):
    fake = FakeBtrfs(["/mnt/a"], finished=["/mnt/a"], old_progs=old_progs,
                     replies={"/mnt/a": [SCRUB_FAILED_LOCKED_WARNING]}).install(monkeypatch, statbtrfs)
    assert _run(monkeypatch, []) == statbtrfs.EXIT_OK
    assert fake.status_polls == 2
    assert fake.sleeps == 1


def test_plain_run_that_stays_unknown_reads_three_more_times_and_exits_2(monkeypatch, capsys):
    fake = FakeBtrfs(["/mnt/a"], finished=["/mnt/a"],
                     replies={"/mnt/a": [SCRUB_FAILED_LOCKED_WARNING] * 9}).install(monkeypatch, statbtrfs)
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert fake.status_polls == 4
    assert fake.clock == CLOCK_START + 3 * 0.5
    assert "Could not read the scrub status of /mnt/a" in capsys.readouterr().out


def test_plain_run_reads_again_after_a_lone_interrupted(monkeypatch):
    fake = FakeBtrfs(["/mnt/a"], finished=["/mnt/a"], old_progs=True,
                     replies={"/mnt/a": [SCRUB_OLD_INTERRUPTED]}).install(monkeypatch, statbtrfs)
    assert _run(monkeypatch, []) == statbtrfs.EXIT_OK
    assert fake.status_polls == 2


def test_plain_run_with_an_interrupted_scrub_that_stays_so_exits_2(monkeypatch):
    fake = FakeBtrfs(["/mnt/a"], old_progs=True,
                     replies={"/mnt/a": [SCRUB_OLD_INTERRUPTED] * 9}).install(monkeypatch, statbtrfs)
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert fake.status_polls == 4


def test_plain_run_does_not_wait_for_a_filesystem_never_scrubbed(monkeypatch):
    fake = FakeBtrfs(["/mnt/a"], old_progs=True).install(monkeypatch, statbtrfs)
    assert _run(monkeypatch, []) == statbtrfs.EXIT_OK
    assert fake.status_polls == 1
    assert fake.sleeps == 0


def test_problems_take_precedence_over_failures(monkeypatch):
    install_status(monkeypatch, statbtrfs, {
        "/mnt/a": (make_show(uuid_for(1)), STATS_ZERO, SCRUB_FINISHED_ERRORS),
        "/mnt/b": (SHOW_INCOMPLETE, STATS_ZERO, SCRUB_FINISHED_OK),
    })
    assert _run(monkeypatch, []) == statbtrfs.EXIT_PROBLEMS


def test_exclude_recent_skipping_everything_is_ok(monkeypatch, capsys):
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024")
    monkeypatch.setattr(statbtrfs.time, "time", lambda: scrub_epoch + 24 * 3600)
    install_status(monkeypatch, statbtrfs, {"/mnt/a": HEALTHY})
    assert _run(monkeypatch, ["-d", "7"]) == statbtrfs.EXIT_OK
    out = capsys.readouterr().out
    assert "Skipping mounts scrubbed within the last 7d: /mnt/a" in out
    assert "nothing to do" in out


# --- colour --------------------------------------------------------------------

@pytest.mark.parametrize(
    "mode,is_tty,no_color,expected",
    [
        ("always", False, "1", True),
        ("never", True, None, False),
        ("auto", True, None, True),
        ("auto", True, "1", False),
        ("auto", True, "", True),  # NO_COLOR only counts when non-empty
        ("auto", False, None, False),
    ],
)
def test_resolve_color(monkeypatch, mode, is_tty, no_color, expected):
    _tty(monkeypatch, is_tty)
    if no_color is None:
        monkeypatch.delenv("NO_COLOR", raising=False)
    else:
        monkeypatch.setenv("NO_COLOR", no_color)
    assert statbtrfs.resolve_color(mode) is expected


def _errors_table(monkeypatch, argv, capsys):
    install_status(monkeypatch, statbtrfs, {"/mnt/a": (make_show(uuid_for(1)), STATS_ZERO, SCRUB_FINISHED_ERRORS)})
    _run(monkeypatch, argv, table=False)
    return capsys.readouterr().out


def test_color_never_prints_no_escape_codes(monkeypatch, capsys):
    out = _errors_table(monkeypatch, ["--color=never"], capsys)
    assert "csum=3" in out
    assert "\033[" not in out


def test_color_always_prints_escape_codes(monkeypatch, capsys):
    out = _errors_table(monkeypatch, ["--color", "always"], capsys)
    assert "\033[91m" in out


def test_reexec_passes_the_color_decision_on(monkeypatch):
    # sudo drops NO_COLOR and may allocate its own pty, so decide before re-exec.
    install_status(monkeypatch, statbtrfs, {})
    seen = []
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: seen.append(argv))
    _tty(monkeypatch, False)
    _run(monkeypatch, ["-s", "pool"])
    assert seen == [["--color=never", "-s", "pool"]]


# --- buffering ------------------------------------------------------------------

def test_print_flushes_every_line():
    assert isinstance(statbtrfs._print, functools.partial)
    assert statbtrfs._print.keywords == {"flush": True}


# --- redraw ---------------------------------------------------------------------

def test_screen_appends_without_redraw(capsys):
    screen = statbtrfs.Screen(redraw=False)
    screen.event("started /mnt/a")
    screen.show("TABLE", notes=["note"])
    assert capsys.readouterr().out == "started /mnt/a\nTABLE\nnote\n"


def test_screen_redraw_clears_and_keeps_recent_messages(capsys):
    screen = statbtrfs.Screen(redraw=True)
    screen.event("started /mnt/a")
    assert capsys.readouterr().out == ""  # held for the next frame
    screen.show("TABLE", notes=["note"])
    assert capsys.readouterr().out == statbtrfs.CLEAR_SCREEN + "TABLE\n\nnote\nstarted /mnt/a\n"


def test_screen_redraw_keeps_only_the_last_messages(capsys):
    screen = statbtrfs.Screen(redraw=True)
    for i in range(statbtrfs.EVENT_LINES + 3):
        screen.event(f"m{i}")
    screen.show("TABLE")
    out = capsys.readouterr().out
    assert "m2\n" not in out and "m3\n" in out


def _scrub_run(monkeypatch, capsys, is_tty):
    install_status(monkeypatch, statbtrfs, {"/mnt/a": HEALTHY})
    monkeypatch.setattr(statbtrfs, "start_scrub", lambda mount: ("started", ""))
    clock = {"now": 1_000_000.0}
    monkeypatch.setattr(statbtrfs.time, "time", lambda: clock["now"])
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: clock["now"])
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: clock.__setitem__("now", clock["now"] + s))
    _tty(monkeypatch, is_tty)
    _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"])
    return capsys.readouterr().out


def test_scrub_redraws_in_place_on_a_terminal(monkeypatch, capsys):
    assert statbtrfs.CLEAR_SCREEN in _scrub_run(monkeypatch, capsys, is_tty=True)


def test_scrub_appends_when_not_a_terminal(monkeypatch, capsys):
    assert statbtrfs.CLEAR_SCREEN not in _scrub_run(monkeypatch, capsys, is_tty=False)


@pytest.mark.parametrize("argv", [["-w", "-i", "1"], ["-s", "-i", "1", "--scrub-command-lockout", "0"]], ids=["watch", "scrub"])
@pytest.mark.parametrize("is_tty", [False, True], ids=["log", "terminal"])
def test_a_log_gets_a_table_where_something_changed_not_at_every_look(monkeypatch, capsys, argv, is_tty):
    # 41 looks, a second apart, at a scrub on its way: up to 0.55 a log, or cron's mail, got 40 tables, about 1 MB an hour at the
    # default -i 2. One every 20 s stays: `mssh -T` stops a command that prints nothing for 50 s, and its other pools were not scrubbed.
    running = [[line.replace("40.00GiB", f"{look}.00GiB").replace("20.00MiB/s", f"{look}.50MiB/s") for line in SCRUB_RUNNING]
               for look in range(1, 41)]
    before = [None] if "-s" in argv else []  # -s reads the record before it starts
    fake = FakeBtrfs(["/mnt/a"], polls=41, running=["/mnt/a"] if "-w" in argv else [],
                     replies={"/mnt/a": before + running}).install(monkeypatch, statbtrfs)
    rows = []
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    _tty(monkeypatch, is_tty)
    assert _run(monkeypatch, argv, table=False) == statbtrfs.EXIT_OK
    assert fake.state["/mnt/a"] == "finished"
    assert len(rows) == capsys.readouterr().out.count("TABLE")
    states = [row[8] for row in rows]
    if is_tty:
        assert states.count("running") >= 40 and [row[11] for row in rows][:3] == ["1.00GiB", "2.00GiB", "3.00GiB"]
    else:
        assert states == ["running"] * 3 + ["finished"] and [row[11] for row in rows][:2] == ["1.00GiB", "21.00GiB"]


@pytest.mark.parametrize("column, cell, written", [
    ("FS Used", "2.00GiB", 1), ("scrub_rate", "1.00MiB/s", 1), ("scrubbed_data", "9.00GiB", 1),  # the progress
    ("r_err", "3", 2), ("Path", "/dev/sda, 1 missing", 2), ("scrub_status", "finished", 2), ("scrub_time", "later", 2),
    ("error_summary", "csum=1", 2), ("Mount", "forced read-only: /mnt/a", 2),
])
def test_a_table_is_written_to_a_log_again_for_anything_but_the_progress(monkeypatch, capsys, column, cell, written):
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: 1_000_000.0)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: "TABLE")
    screen = statbtrfs.Screen(redraw=False)
    row = ["0"] * len(statbtrfs.TABLE_HEADER)
    other = [cell if name == column else "0" for name in statbtrfs.TABLE_HEADER]
    for cells in (row, row, other, other):
        screen.show_status(statbtrfs.Status([cells], [], [], [], ["note"], {}))
    assert capsys.readouterr().out == "TABLE\nnote\n" * written
    screen.show_status(statbtrfs.Status([other], [], [], [], ["another note"], {}))
    assert capsys.readouterr().out == "TABLE\nanother note\n"


def test_screen_flush_prints_held_messages_once(capsys):
    screen = statbtrfs.Screen(redraw=True)
    screen.event("skipping /mnt/a")
    screen.flush()
    screen.flush()
    assert capsys.readouterr().out == "skipping /mnt/a\n"


_A_WIDE_TABLE = """
import sys
sys.path.insert(0, sys.argv[1])
import statbtrfs
fields = ["mount", "path" * 20 + "END"] + ["0"] * (len(statbtrfs.TABLE_HEADER) - 2)
statbtrfs.read_mountinfo = lambda: ["40 1 0:40 / /mnt/a rw shared:1 - btrfs /dev/sdx rw,space_cache"]
statbtrfs.btrfs_not_found = lambda: False
statbtrfs._is_root = lambda: True
statbtrfs.poll_filesystems = lambda filesystems: []
statbtrfs.build_status = lambda polled: statbtrfs.Status([fields], [], [], [], [], {})
sys.argv = ["statbtrfs", "--color", "never"]
sys.exit(statbtrfs.main())
"""


@pytest.mark.parametrize("to, columns, whole", [
    ("pipe", {}, True), ("terminal", {}, False),
    ("pipe", {"COLUMNS": "100"}, False),  # `watch statbtrfs`: watch reads a pipe, and says how wide its screen is
], ids=["pipe", "terminal", "watch"])
def test_a_table_is_cut_to_the_terminals_width_only_on_a_terminal(to, columns, whole):
    # `statbtrfs | grep` in a 100-column terminal: stdin is the terminal, and up to 0.54 its width cut the table in the pipe.
    import fcntl
    import os
    import pty
    import struct
    import subprocess
    import sys
    import termios
    try:
        master, slave = pty.openpty()
    except OSError as e:
        pytest.skip(f"no pseudo-terminal here: {e}")
    try:
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 100, 0, 0))
        env = {name: value for name, value in os.environ.items() if name != "COLUMNS"}
        env.update(columns)
        done = subprocess.run([sys.executable, "-c", _A_WIDE_TABLE, os.path.dirname(os.path.abspath(statbtrfs.__file__))],
                              stdin=slave, env=env, stdout=subprocess.PIPE if to == "pipe" else slave,
                              stderr=subprocess.PIPE, timeout=60)
        assert done.returncode == 0, done.stderr  # before the read, which waits for ever where nothing was written
        out = done.stdout if to == "pipe" else os.read(master, 65536)
    finally:
        os.close(master)
        os.close(slave)
    assert b"mount" in out, done.stderr
    assert (b"path" * 20 + b"END" in out) is whole


# As /proc/self/mountinfo has them: a line break, an escape sequence and a byte that is not UTF-8.
ODD_NAMES = {r"/mnt/two\012lines": r"/mnt/two\nlines", "/mnt/\x1b[2Jcleared": r"/mnt/\x1b[2Jcleared",
             "/mnt/caf\udce9": r"/mnt/caf\udce9"}


@pytest.mark.parametrize("argv", [[], ["-s", "-i", "1", "--scrub-command-lockout", "0"]], ids=["table", "scrub"])
@pytest.mark.parametrize("line, shown", sorted(ODD_NAMES.items()), ids=["escape", "not-utf-8", "line-break"])
def test_a_name_is_shown_on_one_line_whatever_it_holds(monkeypatch, capsys, line, shown, argv):
    # Up to 0.54 a line break split the table and the notes, and a name that is not UTF-8 ended the run in a traceback.
    mount = statbtrfs.parse_mountinfo([mountinfo_line(line)])[0].point
    aborted = {} if argv else {mount: [SCRUB_ABORTED]}  # the table: a note names it, the last scrub did not complete
    fake = FakeBtrfs([mount], polls=1, errors=[mount], replies=aborted).install(monkeypatch, statbtrfs)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table",
                        lambda rows, header=None, **k: "\n".join("|".join(row) for row in rows))
    commands = []
    execute = fake.execute_commands
    monkeypatch.setattr(statbtrfs, "execute_commands", lambda given: commands.extend(given) or execute(given))
    assert _run(monkeypatch, argv + ["--color", "always"], table=False) == (
        statbtrfs.EXIT_PROBLEMS if argv else statbtrfs.EXIT_FAILURE)
    out = capsys.readouterr().out
    out.encode("utf-8")  # as a terminal takes it
    assert shown in out and mount not in out
    assert argv or f"The last scrub of {shown} did not complete" in out
    assert all(line.isprintable() for line in statbtrfs._COLOR_RX.sub("", out).split("\n")), out
    assert {command[-1] for command in commands} == {mount}  # btrfs gets the name itself


@pytest.mark.parametrize("argv, code, notes", [
    (["/mnt/a", "backup"], statbtrfs.EXIT_FAILURE, 1),
    (["/mnt/a", "backup", "/mnt/b"], statbtrfs.EXIT_PROBLEMS, 1),  # a problem comes before what was not checked
    (["-s", "-i", "1", "--scrub-command-lockout", "0", "/mnt/a", "backup"], statbtrfs.EXIT_FAILURE, 2),  # as it starts, too
    (["backup"], statbtrfs.EXIT_FAILURE, 1),  # up to 0.54 "No Btrfs mounts found.", which is not so
    (["/mnt/a"], statbtrfs.EXIT_OK, 0),
], ids=["table", "problem", "scrub", "nothing-else", "all-there"])
def test_a_pattern_that_matches_no_mount_is_named_and_not_healthy(monkeypatch, capsys, argv, code, notes):
    # `statbtrfs tank backup` with backup not mounted: up to 0.54 tank's row, no word of backup, and exit 0.
    FakeBtrfs(["/mnt/a", "/mnt/b"], polls=1, finished=["/mnt/b"], errors=["/mnt/b"]).install(monkeypatch, statbtrfs)
    assert _run(monkeypatch, argv + ["--color", "never"]) == code
    out = capsys.readouterr().out.splitlines()
    assert out.count("Not checked: no btrfs mount matches backup.") == notes
    assert not notes or out[-1] == "Not checked: no btrfs mount matches backup."
    assert not any("nothing to do" in line for line in out)


@pytest.mark.parametrize("columns", ["80", "132"])
def test_a_missing_device_is_said_in_a_note_that_no_width_cuts(monkeypatch, capsys, columns):
    # "1 missing" stands at the end of the Path cell, which the table cuts first: up to 0.54 an ordinary terminal showed a
    # degraded filesystem as a healthy one, with only the exit code to tell.
    install_status(monkeypatch, statbtrfs, {"/mnt/pool/one": (
        SHOW_DEGRADED, make_stats("/dev/nvme0n1", "/dev/nvme1n1"), SCRUB_ABORTED)})
    monkeypatch.setenv("COLUMNS", columns)  # as `watch` gives it: the width of the screen
    assert _run(monkeypatch, ["--color", "never"], table=False) == statbtrfs.EXIT_PROBLEMS
    out = capsys.readouterr().out.splitlines()
    assert "/mnt/pool/one: 1 of its devices missing." in out, out
    assert not any("1 missing" in line for line in out), out  # the cell, which is cut at these widths
