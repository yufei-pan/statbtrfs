"""-s orchestration (#7): starting scrubs, -m / lockout, failures, summary and Ctrl-C."""
import errno
import os
import signal
import sys
import time

import pytest

import statbtrfs
from fakes import (
    SCRUB_ABORTED,
    SCRUB_FAILED_LOCKED,
    SCRUB_FAILED_LOCKED_WARNING,
    SCRUB_FAILED_READ,
    SCRUB_FAILED_READ_MODERN,
    SCRUB_NEVER,
    SCRUB_OLD_ABORTED,
    SCRUB_OLD_INTERRUPTED,
    SCRUB_OLD_RUNNING,
    SCRUB_RUNNING,
    SCRUB_FINISHED_OK,
    STATS_ZERO,
    FakeBtrfs,
    install_status,
    make_show,
    uuid_for,
)

# The unguarded function (conftest wraps statbtrfs.run_detached to block real btrfs commands).
run_detached = statbtrfs.run_detached
start_scrub = statbtrfs.start_scrub


def _run(monkeypatch, argv):
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"] + argv)
    return statbtrfs.main()


# --- run_detached / start_scrub -------------------------------------------------

def test_run_detached_does_not_wait_for_background_children(monkeypatch):
    # Like `btrfs scrub start`: the command exits, a forked child keeps its stdout open.
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    script = (
        "import subprocess, sys\n"
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
        "print('child', child.pid)\n"
        "sys.exit(3)\n"
    )
    t0 = time.monotonic()
    code, output = run_detached([sys.executable, "-c", script])
    elapsed = time.monotonic() - t0
    os.kill(int(output.split()[1]), signal.SIGKILL)
    assert code == 3
    assert output.startswith("child ")
    assert elapsed < 10


def test_run_detached_uses_a_new_session(monkeypatch):
    # Keeps the terminal's Ctrl-C (SIGINT cancels a btrfs scrub) and hangup away from it.
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    code, output = run_detached([sys.executable, "-c", "import os; print(os.getsid(0))"])
    assert code == 0
    assert int(output) != os.getsid(0)


def test_run_detached_missing_command(monkeypatch):
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    code, output = run_detached(["/nonexistent/btrfs"])
    assert code == 127
    assert output


def test_exec_failure_is_a_failed_start_not_a_crash(monkeypatch):
    # fork EAGAIN / ENOMEM, or btrfs removed during a long -s: start_scrub reports a failed start, so the
    # orchestration records it and goes on to the queued scrubs.
    def fail(command, **kw):
        raise OSError(11, "Resource temporarily unavailable")
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs, "run_detached", run_detached)
    monkeypatch.setattr(statbtrfs.subprocess, "call", fail)
    state, message = statbtrfs.start_scrub("/mnt/a")
    assert state == "failed"
    assert "Resource temporarily unavailable" in message


def _no_temporary_folder():
    raise FileNotFoundError(errno.ENOENT, "No usable temporary directory found in ['/tmp', '/var/tmp', '/usr/tmp', '/']")


def test_with_no_temporary_folder_the_scrubs_start_all_the_same(monkeypatch, capsys):
    # A full or read-only root with no tmpfs on /tmp: up to 0.54 a traceback at the first filesystem, and none scrubbed.
    fake = FakeBtrfs(["/mnt/a", "/mnt/b"]).install(monkeypatch, statbtrfs)
    begin = fake.start_scrub
    monkeypatch.setattr(statbtrfs, "start_scrub", start_scrub)
    monkeypatch.setattr(statbtrfs, "run_detached", run_detached)
    monkeypatch.setattr(statbtrfs.tempfile, "TemporaryFile", _no_temporary_folder)
    monkeypatch.setattr(statbtrfs.subprocess, "call", lambda command, **k: begin(command[-1]) and 0)
    code = _run(monkeypatch, ["-s", "--color", "never"])
    out = capsys.readouterr().out
    assert [mount for mount, _clock in fake.started] == ["/mnt/a", "/mnt/b"], out
    assert "All scrubs finished." in out and code == statbtrfs.EXIT_OK, out


def test_with_no_temporary_folder_a_command_runs_and_its_exit_code_is_known(monkeypatch):
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs.tempfile, "TemporaryFile", _no_temporary_folder)
    assert run_detached([sys.executable, "-c", "print('lost'); raise SystemExit(3)"]) == (3, "")
    code, output = run_detached(["/nonexistent/btrfs"])
    assert code == 127 and "/nonexistent/btrfs" in output


@pytest.mark.parametrize("use_sudo, terminal, plain, prefix, own_group", [
    (True, True, True, ["sudo", "-n"], True),
    (True, False, True, ["sudo"], False),
    (True, False, False, ["sudo", "-n"], False),
    (False, True, True, [], False),
], ids=["sudo-terminal", "sudo-no-terminal", "sudo-no-terminal-refused", "root-terminal"])
def test_run_detached_starts_in_a_group_of_its_own_and_in_the_terminals_session_only_through_sudo(
        monkeypatch, use_sudo, terminal, plain, prefix, own_group):
    # Through sudo on a terminal the start stays in the terminal's session, where sudo finds the password it remembers
    # per terminal, in a process group of its own as multiCMD's commands are, and so as `sudo -n` as they are. Run as
    # root, or with no terminal (where acquire_root's probe decides between plain sudo and `sudo -n`), it gets a
    # session of its own, away from the terminal's hangup, as in 0.46.
    monkeypatch.setattr(statbtrfs, "USE_SUDO", use_sudo)
    monkeypatch.setattr(statbtrfs, "_PLAIN_SUDO_WITHOUT_TERMINAL", plain)
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: terminal)
    seen = []
    monkeypatch.setattr(statbtrfs.subprocess, "call", lambda cmd, **kw: seen.append((cmd, kw)) or 0)
    run_detached(["btrfs", "scrub", "start", "/mnt/a"])
    (command, kwargs), = seen
    assert command == prefix + ["btrfs", "scrub", "start", "/mnt/a"]
    group = {key: kwargs[key] for key in ("start_new_session", "process_group", "preexec_fn") if key in kwargs}
    if not own_group:
        assert group == {"start_new_session": True}
    elif sys.version_info >= (3, 11):
        assert group == {"process_group": 0}
    else:
        assert group == {"preexec_fn": os.setpgrp}


# A session leader that has a pty as its terminal, as a shell or a statbtrfs run from one, starts a stand-in for `btrfs
# scrub start` through run_detached as behind the per-command sudo (sudo itself left out). The stand-in forks its
# "scrub" and exits, as btrfs does; the scrub writes down where it runs and every SIGINT or SIGHUP it gets.
_STAND_IN = """
import os, signal, sys, time
record = sys.argv[1]
if os.fork():
    print('started')
    sys.exit(0)
def note(signum, frame):
    with open(record, 'a') as f:
        f.write('signal %d\\n' % signum)
signal.signal(signal.SIGINT, note)
signal.signal(signal.SIGHUP, note)
try:
    fd = os.open('/dev/tty', os.O_RDWR | os.O_NOCTTY)
    foreground = os.tcgetpgrp(fd)
    os.close(fd)
except OSError:
    foreground = -1  # no terminal
with open(record, 'a') as f:
    f.write('where sid=%d pgid=%d foreground=%d\\n' % (os.getsid(0), os.getpgrp(), foreground))
deadline = time.time() + 20
while time.time() < deadline and not os.path.exists(record + '.go'):
    time.sleep(0.05)
with open(record, 'a') as f:
    f.write('done\\n')
"""

_LEADER = """
import fcntl, os, signal, sys, termios, time
sys.path.insert(0, sys.argv[1])
# the terminal's Ctrl-C is for the scrub to miss; the leader, in the foreground group, records that it got it
signal.signal(signal.SIGINT, lambda *a: open(sys.argv[4] + '.sigint', 'w').write('x'))
signal.signal(signal.SIGHUP, signal.SIG_DFL)   # and its hangup ends the leader, as it ends a shell
import statbtrfs
fcntl.ioctl(os.open(sys.argv[2], os.O_RDWR | os.O_NOCTTY), termios.TIOCSCTTY, 0)  # a session leader: now our terminal
statbtrfs.USE_SUDO = True
statbtrfs._as_root = lambda command: command
code, output = statbtrfs.run_detached([sys.executable, '-c', sys.argv[3], sys.argv[4]])
deadline = time.time() + 20
while time.time() < deadline and 'where' not in open(sys.argv[4]).read():
    time.sleep(0.05)
print('leader sid=%d pgid=%d start=%d %s' % (os.getsid(0), os.getpgrp(), code, output), flush=True)
# until the terminal hangs up; in short sleeps, as Python notes a signal that comes just before a sleep only after it (27 of 1,500)
while time.time() < deadline + 60:
    time.sleep(0.05)
"""


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="statbtrfs runs scrubs on Linux only")
def test_a_scrub_started_in_the_terminals_session_gets_neither_its_ctrl_c_nor_its_hangup(tmp_path):
    import pty
    import subprocess
    try:
        master, slave = pty.openpty()
    except OSError as e:
        pytest.skip(f"no pseudo-terminal here: {e}")
    record = tmp_path / "scrub"
    record.write_text("")
    leader = subprocess.Popen([sys.executable, "-c", _LEADER, os.path.dirname(statbtrfs.__file__), os.ttyname(slave),
                               _STAND_IN, str(record)], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, start_new_session=True)
    os.close(slave)
    try:
        said = leader.stdout.readline().split()
        assert said[:4] == ["leader", f"sid={leader.pid}", f"pgid={leader.pid}", "start=0"], leader.stderr.read()
        assert said[4:] == ["started"]
        os.write(master, b"\x03")  # Ctrl-C: SIGINT to the terminal's foreground group, the leader's
        deadline = time.time() + 30
        while time.time() < deadline and not (tmp_path / "scrub.sigint").exists():
            time.sleep(0.05)
    finally:
        os.close(master)  # the terminal hangs up: SIGHUP to the leader, which dies of it
        leader.wait(timeout=30)
    time.sleep(0.5)
    (tmp_path / "scrub.go").write_text("")
    deadline = time.time() + 30
    while time.time() < deadline and "done" not in record.read_text():
        time.sleep(0.05)
    lines = record.read_text().splitlines()
    assert leader.returncode == -signal.SIGHUP
    assert (tmp_path / "scrub.sigint").exists()              # positive control: the Ctrl-C reached the foreground group
    where = dict(field.split("=") for field in lines[0].split()[1:])
    assert int(where["sid"]) == leader.pid                  # the terminal's session, so sudo finds its password
    assert int(where["pgid"]) not in (leader.pid, int(where["foreground"]))  # a group of its own, not the foreground
    assert lines[1:] == ["done"]                             # no SIGINT, no SIGHUP


def _mounted(monkeypatch, read_only):
    """statvfs() of /mnt/... answers as a mount read-only or not; other paths are asked for real."""
    import types
    real = statbtrfs.os.statvfs

    def statvfs(path):
        if str(path).startswith("/mnt/"):
            return types.SimpleNamespace(f_flag=statbtrfs.os.ST_RDONLY if path in read_only else 0)
        return real(path)

    monkeypatch.setattr(statbtrfs.os, "statvfs", statvfs)


def test_start_scrub_is_read_only_on_a_read_only_mount(monkeypatch):
    # A read-write scrub there is aborted at once (4.9.1: "aborted after 00:00:00", 0 bytes); `-r` scrubs it.
    _mounted(monkeypatch, read_only={"/mnt/ro"})
    seen = []
    monkeypatch.setattr(statbtrfs, "run_detached", lambda cmd: seen.append(cmd) or (0, "scrub started"))
    assert statbtrfs.start_scrub("/mnt/ro")[0] == "started"
    assert statbtrfs.start_scrub("/mnt/rw")[0] == "started"
    assert seen == [["btrfs", "scrub", "start", "-r", "/mnt/ro"], ["btrfs", "scrub", "start", "/mnt/rw"]]


def _scrub_one_filesystem(monkeypatch, capsys, read_only):
    """-s on one filesystem mounted at /mnt/a and /mnt/b; the commands `btrfs scrub start` was given."""
    _mounted(monkeypatch, read_only=read_only)
    show = make_show(uuid_for(1))
    replies = install_status(monkeypatch, statbtrfs, {m: (show, STATS_ZERO, SCRUB_NEVER) for m in ("/mnt/a", "/mnt/b")})
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: None)
    seen = []

    def start(command):
        seen.append(command)
        replies.mapping.update({("btrfs", "scrub", "status", m): SCRUB_FINISHED_OK for m in ("/mnt/a", "/mnt/b")})
        return 0, "scrub started"
    monkeypatch.setattr(statbtrfs, "run_detached", start)
    _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"])
    return seen, capsys.readouterr().out


def test_scrub_goes_through_the_first_mount_that_is_not_read_only(monkeypatch, capsys):
    # A read-only scrub repairs nothing: with a read-write mount of the filesystem, use that one.
    seen, out = _scrub_one_filesystem(monkeypatch, capsys, read_only={"/mnt/a"})
    assert seen == [["btrfs", "scrub", "start", "/mnt/b"]]
    assert "Started scrub on /mnt/a (through /mnt/b)" in out and "read-only" not in out


def test_scrub_is_read_only_only_when_every_mount_is(monkeypatch, capsys):
    seen, out = _scrub_one_filesystem(monkeypatch, capsys, read_only={"/mnt/a", "/mnt/b"})
    assert seen == [["btrfs", "scrub", "start", "-r", "/mnt/a"]]
    assert "Started read-only scrub (repairs nothing) on /mnt/a\n" in out


def test_the_resume_note_goes_through_the_mount_that_is_not_read_only(monkeypatch, capsys):
    _mounted(monkeypatch, read_only={"/mnt/a"})
    aborted = (make_show(uuid_for(1)), STATS_ZERO, SCRUB_OLD_ABORTED)
    install_status(monkeypatch, statbtrfs, {"/mnt/a": aborted, "/mnt/b": aborted})
    assert _run(monkeypatch, []) == statbtrfs.EXIT_FAILURE
    assert "continue it with `btrfs scrub resume /mnt/b`." in capsys.readouterr().out


def test_start_scrub_leaves_a_mount_it_cannot_ask_to_btrfs(monkeypatch):
    def statvfs(path):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(statbtrfs.os, "statvfs", statvfs)
    seen = []
    monkeypatch.setattr(statbtrfs, "run_detached", lambda cmd: seen.append(cmd) or (0, "scrub started"))
    statbtrfs.start_scrub("/mnt/a")
    assert seen == [["btrfs", "scrub", "start", "/mnt/a"]]


def test_the_note_on_a_read_only_mount_resumes_read_only(monkeypatch, capsys):
    # A plain `btrfs scrub resume` aborts there too: the status file keeps no -r for it.
    _mounted(monkeypatch, read_only={"/mnt/a"})
    FakeBtrfs(["/mnt/a", "/mnt/b"], replies={"/mnt/a": [SCRUB_OLD_ABORTED], "/mnt/b": [SCRUB_OLD_ABORTED]}).install(
        monkeypatch, statbtrfs)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "The last scrub of /mnt/a did not complete: continue it with `btrfs scrub resume -r /mnt/a`." in out
    assert "The last scrub of /mnt/b did not complete: continue it with `btrfs scrub resume /mnt/b`." in out


@pytest.mark.parametrize(
    "code,output,expected",
    [
        (0, "scrub started on /mnt/a, fsid x (pid=1)", ("started", "scrub started on /mnt/a, fsid x (pid=1)")),
        (1, "ERROR: Scrub is already running.\nTo cancel use 'btrfs scrub cancel /mnt/a'.", "running"),
        (1, "ERROR: scrub already running", "running"),
        (1, "ERROR: cannot access '/mnt/a': Read-only file system\nmore", ("failed", "ERROR: cannot access '/mnt/a': Read-only file system")),
        (1, "", ("failed", "exit code 1")),
    ],
)
def test_start_scrub_classifies_results(monkeypatch, code, output, expected):
    monkeypatch.setattr(statbtrfs, "run_detached", lambda cmd: (code, output))
    state, message = statbtrfs.start_scrub("/mnt/a")
    if isinstance(expected, tuple):
        assert (state, message) == expected
    else:
        assert state == expected


# --- orchestration ---------------------------------------------------------------

def test_first_wave_respects_max_and_refill_waits_for_lockout(monkeypatch, capsys):
    fake = FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c"], polls={"/mnt/a": 1, "/mnt/b": 6, "/mnt/c": 2}).install(monkeypatch, statbtrfs)
    t0 = fake.clock
    code = _run(monkeypatch, ["-s", "-m", "2", "--scrub_command_lockout", "2", "-i", "1"])
    assert [m for m, _ in fake.started] == ["/mnt/a", "/mnt/b", "/mnt/c"]
    assert fake.started[0][1] == fake.started[1][1] == t0  # first wave at once, capped at -m
    # /mnt/a finished on the first poll (t0+1), freeing a slot, but the lockout holds /mnt/c back.
    assert fake.started[2][1] - t0 > 2
    assert code == statbtrfs.EXIT_OK
    assert "All scrubs finished." in capsys.readouterr().out


@pytest.mark.parametrize("fake, argv, code", [
    (dict(mounts=["/mnt/a", "/mnt/b"], polls=1), ["-m", "1"], statbtrfs.EXIT_OK),  # the lockout between two starts
    (dict(mounts=["/mnt/a"], old_progs=True, start_results={"/mnt/a": ("started", "")}), [],  # the hold of no record
     statbtrfs.EXIT_FAILURE),
], ids=["lockout", "hold"])
def test_a_clock_set_back_during_the_run_holds_nothing_up(monkeypatch, capsys, fake, argv, code):
    # An hour back after the first poll (a clock set right by hand, NTP's step). Up to 0.54 both waits counted on the wall
    # clock: -s started nothing for that hour, or did not end.
    fake = FakeBtrfs(**fake).install(monkeypatch, statbtrfs)
    monkeypatch.setattr(statbtrfs.time, "time", lambda: fake.clock - (3600 if fake.sleeps >= 2 else 0))
    t0 = fake.clock
    assert _run(monkeypatch, ["-s", "-i", "2"] + argv) == code, capsys.readouterr().out
    assert fake.clock - t0 < 60


def test_old_progs_scrub_is_followed_until_it_finishes(monkeypatch, capsys):
    # btrfs-progs 4.9.1: "no stats available" for the first seconds, then "running for"; well past the lockout.
    fake = FakeBtrfs(["/mnt/a"], polls=20, stats_delay=3, old_progs=True).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "2"])
    out = capsys.readouterr().out
    assert fake.state["/mnt/a"] == "finished"
    assert "/mnt/a: finished, " in out
    assert code == statbtrfs.EXIT_OK


def test_old_progs_first_seconds_do_not_read_as_finished_with_a_short_lockout(monkeypatch, capsys):
    # "no stats available" for about 5 s of a real scrub, and no lockout to wait it out.
    fake = FakeBtrfs(["/mnt/a"], polls=20, stats_delay=3, old_progs=True).install(monkeypatch, statbtrfs)
    _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "2"])
    assert fake.state["/mnt/a"] == "finished"
    assert "/mnt/a: finished, " in capsys.readouterr().out


def test_a_scrub_that_never_reports_does_not_hold_the_run_for_ever(monkeypatch, capsys):
    fake = FakeBtrfs(["/mnt/a"], old_progs=True, start_results={"/mnt/a": ("started", "")}).install(monkeypatch, statbtrfs)
    t0 = fake.clock
    code = _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "2"])
    assert statbtrfs.SCRUB_HOLD_SECONDS <= fake.clock - t0 <= statbtrfs.SCRUB_HOLD_SECONDS + 4
    assert "/mnt/a: btrfs kept no record of this scrub" in capsys.readouterr().out
    assert code == statbtrfs.EXIT_FAILURE


@pytest.mark.parametrize("old_progs", [True, False], ids=["4.9.1", "modern"])
def test_an_older_record_or_none_is_not_the_result_of_this_runs_scrub(monkeypatch, capsys, old_progs):
    # /var/lib/btrfs full or read-only: btrfs warns that it can't record the scrub, exits 0, and `btrfs scrub status` goes
    # on telling of the scrub before, or of none. 0.54: "All scrubs finished.", "/mnt/a: finished, OK", exit 0.
    mounts = ["/mnt/a", "/mnt/b"]
    fake = FakeBtrfs(mounts, finished=["/mnt/a"], old_progs=old_progs,
                     start_results={m: ("started", "WARNING: status recording disabled") for m in mounts})
    fake.install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "2", "--color", "never"])
    out = capsys.readouterr().out
    assert "Scrubs ended; 2 left no record." in out, out
    for mount in mounts:
        assert f"  {mount}: btrfs kept no record of this scrub, so whether it finished and what it found is not known" in out
    assert "finished, OK" not in out
    assert code == statbtrfs.EXIT_FAILURE


@pytest.mark.parametrize("old_progs", [True, False], ids=["4.9.1", "modern"])
def test_a_scrub_with_a_record_of_its_own_is_the_result_whatever_was_there_before(monkeypatch, capsys, old_progs):
    # The control: /mnt/a had a record, /mnt/b none, and /mnt/c's scrub was running already (its record's date stays).
    FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c"], finished=["/mnt/a"], running=["/mnt/c"], polls=4,
              old_progs=old_progs).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "2", "--color", "never"])
    out = capsys.readouterr().out
    assert "All scrubs finished." in out, out
    assert "  /mnt/a: finished, OK" in out and "  /mnt/b: finished, OK" in out
    assert "  /mnt/c: was already running; finished, OK" in out
    assert code == statbtrfs.EXIT_OK


def test_an_older_record_is_known_as_one_where_the_first_look_lost_the_lock(monkeypatch, capsys):
    # /var/lib/btrfs full or read-only, and another reader holds the record as -s first looks: up to 0.54, which looked
    # once, the older record was then this scrub's result, "All scrubs finished.", exit 0.
    fake = FakeBtrfs(["/mnt/a"], finished=["/mnt/a"], replies={"/mnt/a": [SCRUB_FAILED_LOCKED_WARNING]},
                     start_results={"/mnt/a": ("started", "WARNING: status recording disabled")})
    fake.install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "2", "--color", "never"])
    out = capsys.readouterr().out
    assert "Scrubs ended; 1 left no record." in out, out
    assert code == statbtrfs.EXIT_FAILURE


FAILED_READS = [SCRUB_FAILED_LOCKED, SCRUB_FAILED_LOCKED_WARNING, SCRUB_FAILED_READ]


@pytest.mark.parametrize("failed", FAILED_READS)
def test_a_failed_status_read_does_not_end_the_run(monkeypatch, capsys, failed):
    # Past the lockout, a second reader has the status file's lock for a poll or two.
    fake = FakeBtrfs(
        ["/mnt/a"], polls=20, old_progs=True,
        replies={"/mnt/a": [None] * 12 + [failed, failed]},
    ).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "1"])
    assert fake.state["/mnt/a"] == "finished"
    assert "/mnt/a: finished, " in capsys.readouterr().out
    assert code == statbtrfs.EXIT_OK


@pytest.mark.parametrize("failed", [SCRUB_FAILED_LOCKED, SCRUB_FAILED_LOCKED_WARNING])
def test_a_failed_status_read_does_not_end_the_run_on_modern_progs(monkeypatch, failed):
    fake = FakeBtrfs(["/mnt/a"], polls=20, replies={"/mnt/a": [None] * 12 + [failed]}).install(monkeypatch, statbtrfs)
    _run(monkeypatch, ["-s", "-i", "1"])
    assert fake.state["/mnt/a"] == "finished"


def test_a_failed_status_read_does_not_free_a_max_slot(monkeypatch):
    fake = FakeBtrfs(
        ["/mnt/a", "/mnt/b"], polls={"/mnt/a": 20, "/mnt/b": 1}, old_progs=True,
        replies={"/mnt/a": [None] * 12 + [SCRUB_FAILED_LOCKED]},
    ).install(monkeypatch, statbtrfs)
    t0 = fake.clock
    _run(monkeypatch, ["-s", "-m", "1", "--scrub_command_lockout", "0", "-i", "1"])
    assert fake.started[1][1] - t0 >= 19


def test_the_hold_outlasts_a_long_interval(monkeypatch):
    # A reading must hold for the whole hold: the last running reading may be long past.
    fake = FakeBtrfs(
        ["/mnt/a"], polls=6, old_progs=True, replies={"/mnt/a": [None, None, SCRUB_FAILED_LOCKED]},
    ).install(monkeypatch, statbtrfs)
    _run(monkeypatch, ["-s", "-i", "60"])
    assert fake.state["/mnt/a"] == "finished"


def test_the_hold_does_not_pace_starts(monkeypatch):
    # Filesystems reading Never in the queue hold nothing back: only -m and the lockout pace starts.
    fake = FakeBtrfs(["/mnt/a", "/mnt/b"], polls=1, old_progs=True).install(monkeypatch, statbtrfs)
    t0 = fake.clock
    _run(monkeypatch, ["-s", "-m", "1", "--scrub_command_lockout", "0", "-i", "1"])
    assert fake.started[1][1] - t0 <= 2


@pytest.mark.parametrize("running", [SCRUB_OLD_RUNNING, SCRUB_RUNNING], ids=["old", "modern"])
def test_interrupted_at_the_very_end_of_a_scrub_is_read_past(monkeypatch, capsys, running):
    # For a moment as a scrub ends, btrfs sees it gone from the kernel with no finished record yet.
    fake = FakeBtrfs(
        ["/mnt/a"], polls=14, replies={"/mnt/a": [running] * 12 + [SCRUB_OLD_INTERRUPTED]},
    ).install(monkeypatch, statbtrfs)
    _run(monkeypatch, ["-s", "-i", "1"])
    assert "/mnt/a: finished, " in capsys.readouterr().out


def test_a_really_interrupted_scrub_ends_the_run_after_the_hold(monkeypatch, capsys):
    fake = FakeBtrfs(
        ["/mnt/a"], polls=99, old_progs=True, replies={"/mnt/a": [None] * 12 + [SCRUB_OLD_INTERRUPTED] * 50},
    ).install(monkeypatch, statbtrfs)
    t0 = fake.clock
    _run(monkeypatch, ["-s", "-i", "1"])
    assert 12 + statbtrfs.SCRUB_HOLD_SECONDS <= fake.clock - t0 <= 12 + statbtrfs.SCRUB_HOLD_SECONDS + 3
    assert "/mnt/a: interrupted, " in capsys.readouterr().out


# --- a scrub that did not complete, a status that could not be read ---------------

@pytest.mark.parametrize("old", [False, True], ids=["modern", "old"])
def test_a_cancelled_scrub_is_not_ok_and_does_not_exit_0(monkeypatch, capsys, old):
    # `btrfs scrub cancel` elsewhere, or a read-only mount: aborted.
    fake = FakeBtrfs(["/mnt/a", "/mnt/b"], polls=3, old_progs=old).install(monkeypatch, statbtrfs)
    fake.replies["/mnt/a"] = [None] + [SCRUB_OLD_ABORTED if old else SCRUB_ABORTED] * 20
    code = _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"])
    out = capsys.readouterr().out
    assert "All scrubs finished." not in out
    assert "Scrubs ended; 1 did not complete or could not be read." in out
    assert "/mnt/a: aborted, incomplete" in out
    assert "/mnt/a: finished, OK" not in out and "/mnt/b: finished, OK" in out
    assert "The last scrub of /mnt/a did not complete: continue it with `btrfs scrub resume /mnt/a`." in out
    assert code == statbtrfs.EXIT_FAILURE


def test_a_killed_scrub_is_not_ok_and_does_not_exit_0(monkeypatch, capsys):
    FakeBtrfs(
        ["/mnt/a"], polls=99, old_progs=True, replies={"/mnt/a": [None] * 12 + [SCRUB_OLD_INTERRUPTED] * 50},
    ).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "1"])
    out = capsys.readouterr().out
    assert "/mnt/a: interrupted, incomplete" in out
    assert "All scrubs finished." not in out
    assert code == statbtrfs.EXIT_FAILURE


def test_an_incomplete_scrub_with_errors_exits_1(monkeypatch, capsys):
    from fakes import SCRUB_FINISHED_ERRORS
    aborted = [line.replace("finished", "aborted") for line in SCRUB_FINISHED_ERRORS]
    FakeBtrfs(["/mnt/a"], polls=2, replies={"/mnt/a": [None, aborted]}).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"])
    assert "/mnt/a: aborted, csum=3 uncorrectable=3" in capsys.readouterr().out
    assert code == statbtrfs.EXIT_PROBLEMS


def test_a_run_that_ends_on_a_failed_status_read_exits_2(monkeypatch, capsys):
    # The status file stays locked by another reader past the hold: the run ends, but it can't say the scrub was OK.
    FakeBtrfs(
        ["/mnt/a"], polls=99, replies={"/mnt/a": [None] * 12 + [SCRUB_FAILED_LOCKED] * 50},
    ).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "1"])
    out = capsys.readouterr().out
    assert "/mnt/a: unknown" in out
    assert "Could not read the scrub status of /mnt/a" in out
    assert "All scrubs finished." not in out
    assert code == statbtrfs.EXIT_FAILURE


def test_a_part_way_read_at_the_end_of_a_scrub_does_not_hide_its_errors(monkeypatch, capsys):
    # A `-B` scrub started elsewhere ends while a poll reads its progress: rc 0, a reply like a never-scrubbed one,
    # and the warning on stderr. The run must read on to the finished record, and its errors.
    fake = FakeBtrfs(
        ["/mnt/a"], polls=13, running=["/mnt/a"], errors=["/mnt/a"],
        replies={"/mnt/a": [SCRUB_RUNNING] * 12 + [SCRUB_FAILED_READ_MODERN]},
    ).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "1"])
    assert fake.status_polls == 14
    assert "/mnt/a: was already running; finished, csum=3 uncorrectable=3" in capsys.readouterr().out
    assert code == statbtrfs.EXIT_PROBLEMS


@pytest.mark.parametrize("old", [False, True], ids=["modern", "old"])
def test_ctrl_c_in_a_scrubs_first_seconds_still_names_it(monkeypatch, capsys, old):
    # One poll done, the scrub still without a record: Ctrl-C must not lose it.
    FakeBtrfs(["/mnt/a"], polls=20, stats_delay=5, old_progs=old, interrupt_on_sleep=2).install(monkeypatch, statbtrfs)
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: False, raising=False)
    assert _run(monkeypatch, ["-s", "-i", "2"]) == statbtrfs.EXIT_INTERRUPTED
    assert "Still running (started by this run): /mnt/a" in capsys.readouterr().out


def test_old_progs_scrub_errors_reach_the_summary_and_exit_code(monkeypatch, capsys):
    FakeBtrfs(["/mnt/a"], polls=8, errors=["/mnt/a"], old_progs=True).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-i", "2"])
    assert "csum=2 uncorrectable=2" in capsys.readouterr().out
    assert code == statbtrfs.EXIT_PROBLEMS


def test_old_progs_max_holds_the_next_scrub_back(monkeypatch):
    fake = FakeBtrfs(["/mnt/a", "/mnt/b"], polls={"/mnt/a": 20, "/mnt/b": 1}, old_progs=True).install(monkeypatch, statbtrfs)
    t0 = fake.clock
    _run(monkeypatch, ["-s", "-m", "1", "--scrub_command_lockout", "2", "-i", "1"])
    assert fake.started[1][1] - t0 >= 19


def test_max_zero_means_cpu_count(monkeypatch):
    monkeypatch.setattr(statbtrfs.os, "cpu_count", lambda: 1)
    fake = FakeBtrfs(["/mnt/a", "/mnt/b"], polls=1).install(monkeypatch, statbtrfs)
    _run(monkeypatch, ["-s", "-m", "0", "--scrub_command_lockout", "0", "-i", "1"])
    assert fake.started[1][1] > fake.started[0][1]


def test_failed_start_is_reported_and_the_rest_continue(monkeypatch, capsys):
    fake = FakeBtrfs(
        ["/mnt/a", "/mnt/b"], polls=1,
        start_results={"/mnt/a": ("failed", "ERROR: Read-only file system")},
    ).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-m", "1", "--scrub_command_lockout", "0", "-i", "1"])
    out = capsys.readouterr().out
    assert [m for m, _ in fake.started] == ["/mnt/a", "/mnt/b"]
    assert fake.started[0][1] == fake.started[1][1]  # a failure doesn't use up the slot
    assert "Could not start scrub on /mnt/a: ERROR: Read-only file system" in out
    assert "All scrubs finished." not in out
    assert "/mnt/a: failed to start: ERROR: Read-only file system" in out
    assert code == statbtrfs.EXIT_FAILURE


def test_nothing_started_does_not_claim_success(monkeypatch, capsys):
    FakeBtrfs(["/mnt/a"], start_results={"/mnt/a": ("failed", "boom")}).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "--scrub_command_lockout", "10", "-i", "1"])
    out = capsys.readouterr().out
    assert "All scrubs finished." not in out
    assert code == statbtrfs.EXIT_FAILURE


def test_already_running_scrub_is_adopted_and_counts_toward_max(monkeypatch, capsys):
    fake = FakeBtrfs(["/mnt/a", "/mnt/b"], polls=3, running=["/mnt/a"]).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-m", "1", "--scrub_command_lockout", "0", "-i", "1"])
    out = capsys.readouterr().out
    assert "already running on /mnt/a" in out
    # /mnt/b waits until the adopted scrub on /mnt/a is no longer running.
    assert fake.started[1][1] > fake.started[0][1] + 1
    assert "/mnt/a: was already running; finished, OK" in out
    assert code == statbtrfs.EXIT_OK


def test_summary_reports_scrub_errors(monkeypatch, capsys):
    FakeBtrfs(["/mnt/a", "/mnt/b"], polls=1, errors=["/mnt/b"]).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"])
    out = capsys.readouterr().out
    assert "/mnt/a: finished, OK" in out
    assert "/mnt/b: finished, csum=3 uncorrectable=3" in out
    assert code == statbtrfs.EXIT_PROBLEMS


def test_exclude_recent_never_starts_skipped(monkeypatch, capsys):
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024")
    fake = FakeBtrfs(["/mnt/new", "/mnt/old"], polls=1, finished=["/mnt/new"], clock=scrub_epoch + 24 * 3600)
    fake.install(monkeypatch, statbtrfs)
    _run(monkeypatch, ["-s", "-d", "7", "--scrub_command_lockout", "1", "-i", "1"])
    assert [m for m, _ in fake.started] == ["/mnt/old"]
    assert "Skipping mounts scrubbed within the last 7d: /mnt/new" in capsys.readouterr().out


# --- Ctrl-C -------------------------------------------------------------------------

def _interactive(monkeypatch, answer):
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: True, raising=False)
    monkeypatch.setattr(statbtrfs.sys.stdout, "isatty", lambda: True, raising=False)
    prompts = []
    monkeypatch.setattr("builtins.input", lambda prompt="": prompts.append(prompt) or answer)
    return prompts


def _interrupted_run(monkeypatch):
    # /mnt/c runs elsewhere; /mnt/a and /mnt/b are started by us; /mnt/d is still queued at ^C.
    fake = FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c", "/mnt/d"], polls=50, running=["/mnt/c"], interrupt_on_sleep=3)
    fake.install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-m", "3", "--scrub_command_lockout", "0", "-i", "1"])
    return fake, code


def test_ctrl_c_without_terminal_leaves_scrubs_running(monkeypatch, capsys):
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: False, raising=False)
    monkeypatch.setattr("builtins.input", lambda prompt="": pytest.fail("must not prompt without a terminal"))
    fake, code = _interrupted_run(monkeypatch)
    out = capsys.readouterr().out
    assert code == statbtrfs.EXIT_INTERRUPTED == 130
    assert fake.cancelled == []
    assert "Still running (started by this run): /mnt/a, /mnt/b" in out
    assert "Still running (started elsewhere): /mnt/c" in out
    assert "Never started: /mnt/d" in out
    assert "btrfs scrub cancel" in out and "btrfs scrub resume" in out


def test_ctrl_c_with_no_stdin_leaves_scrubs_running(monkeypatch, capsys):
    # `statbtrfs -s 0<&-` as root: fd 0 is closed, sys.stdin is None, nobody can answer
    monkeypatch.setattr(statbtrfs.sys, "stdin", None)
    monkeypatch.setattr(statbtrfs.sys.stdout, "isatty", lambda: True, raising=False)
    monkeypatch.setattr("builtins.input", lambda prompt="": pytest.fail("must not prompt without a stdin"))
    fake, code = _interrupted_run(monkeypatch)
    assert code == statbtrfs.EXIT_INTERRUPTED == 130
    assert fake.cancelled == []
    assert "Scrubs keep running in the background" in capsys.readouterr().out


def test_ctrl_c_on_terminal_asks_and_cancels_only_our_scrubs(monkeypatch, capsys):
    prompts = _interactive(monkeypatch, "y")
    fake, code = _interrupted_run(monkeypatch)
    assert prompts == ["Cancel 2 running scrubs started by this run? [y/N] "]
    assert fake.cancelled == ["/mnt/a", "/mnt/b"]
    assert "Cancelled scrub on /mnt/a" in capsys.readouterr().out
    assert code == statbtrfs.EXIT_INTERRUPTED


def test_ctrl_c_cancel_names_each_resume_read_only_where_mounted_read_only(monkeypatch, capsys):
    _mounted(monkeypatch, read_only={"/mnt/b"})
    _interactive(monkeypatch, "y")
    _interrupted_run(monkeypatch)
    out = capsys.readouterr().out
    assert "Cancelled scrub on /mnt/a: it keeps its progress, continue it with `btrfs scrub resume /mnt/a`." in out
    assert "Cancelled scrub on /mnt/b: it keeps its progress, continue it with `btrfs scrub resume -r /mnt/b`." in out


def test_ctrl_c_cancel_names_the_resume_through_the_mount_that_is_not_read_only(monkeypatch, capsys):
    # One filesystem at /mnt/a (read-only, sorts first) and /mnt/b: the scrub went through /mnt/b, so does the advice.
    _mounted(monkeypatch, read_only={"/mnt/a"})
    _interactive(monkeypatch, "y")
    show = make_show(uuid_for(1))
    install_status(monkeypatch, statbtrfs, {m: (show, STATS_ZERO, SCRUB_RUNNING) for m in ("/mnt/a", "/mnt/b")})
    monkeypatch.setattr(statbtrfs, "run_detached", lambda cmd: (0, "scrub started"))
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 2:
            raise KeyboardInterrupt

    monkeypatch.setattr(statbtrfs.time, "sleep", sleep)
    assert _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"]) == statbtrfs.EXIT_INTERRUPTED
    out = capsys.readouterr().out
    assert "Cancelled scrub on /mnt/a: it keeps its progress, continue it with `btrfs scrub resume /mnt/b`." in out


def test_ctrl_c_cancel_that_failed_on_a_filesystem_of_two_mounts_names_its_first(monkeypatch, capsys):
    # The scrub went through /mnt/b (/mnt/a is read-only) and ended while the question waited: the cancel and its advice go
    # through /mnt/b too, which the scrub holds (/mnt/a may be unmounted by then); the filesystem goes by its first mount.
    _mounted(monkeypatch, read_only={"/mnt/a"})
    _interactive(monkeypatch, "y")
    show = make_show(uuid_for(1))
    cm = install_status(monkeypatch, statbtrfs, {m: (show, STATS_ZERO, SCRUB_RUNNING) for m in ("/mnt/a", "/mnt/b")})
    cancel = ("btrfs", "scrub", "cancel", "/mnt/b")
    cm.mapping[cancel] = ["ERROR: scrub cancel failed on /mnt/b: not running"]
    cm.returncodes[cancel] = 2
    monkeypatch.setattr(statbtrfs, "run_detached", lambda cmd: (0, "scrub started"))
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 2:
            raise KeyboardInterrupt

    monkeypatch.setattr(statbtrfs.time, "sleep", sleep)
    assert _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"]) == statbtrfs.EXIT_INTERRUPTED
    out = capsys.readouterr().out
    assert ("Could not cancel the scrub on /mnt/a: ERROR: scrub cancel failed on /mnt/b: not running."
            in out.replace(statbtrfs.RESET, ""))
    assert "See where it stands with `btrfs scrub status /mnt/b`." in out
    assert "Cancelled scrub" not in out
    assert ("cmd", ["btrfs", "scrub", "cancel", "/mnt/b"]) in cm.calls


@pytest.mark.parametrize("reply, said", [
    # the scrub on /mnt/a finished while the prompt waited (btrfs-progs: "not running", exit 2; any other error exits 1)
    ((2, ["ERROR: scrub cancel failed on /mnt/a: not running"]), "ERROR: scrub cancel failed on /mnt/a: not running"),
    # the per-command sudo fallback, where sudoers does not allow the cancel: the scrub goes on
    ((1, ["Sorry, user test is not allowed to execute '/usr/sbin/btrfs scrub cancel /mnt/a' as root on host."]),
     "Sorry, user test is not allowed to execute '/usr/sbin/btrfs scrub cancel /mnt/a' as root on host."),
    ((1, []), "exit code 1"),
])
def test_ctrl_c_cancel_that_failed_says_what_btrfs_answered(monkeypatch, capsys, reply, said):
    monkeypatch.delenv("NO_COLOR", raising=False)  # the assertions below read the RESET after the red words
    _interactive(monkeypatch, "y")
    fake = FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c", "/mnt/d"], polls=50, running=["/mnt/c"], interrupt_on_sleep=3,
                     cancel_results={"/mnt/a": reply})
    fake.install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "-m", "3", "--scrub_command_lockout", "0", "-i", "1"])
    out = capsys.readouterr().out
    assert f"Could not cancel the scrub on /mnt/a: {said.rstrip('.')}.\x1b[0m See where it stands" in out
    assert "See where it stands with `btrfs scrub status /mnt/a`." in out
    assert "Cancelled scrub on /mnt/a" not in out
    assert "Cancelled scrub on /mnt/b: it keeps its progress, continue it with `btrfs scrub resume /mnt/b`." in out
    assert fake.cancelled == ["/mnt/b"]
    assert code == statbtrfs.EXIT_INTERRUPTED


def test_cancel_scrub_reads_the_exit_code_and_what_btrfs_said(monkeypatch, tmp_path):
    # Through the real multiCMD: btrfs-progs' cmd_scrub_cancel says "not running" on stderr and exits 2.
    btrfs = tmp_path / "btrfs"
    btrfs.write_text('#!/bin/sh\n'
                     'if [ "$3" = /mnt/done ]; then echo "ERROR: scrub cancel failed on $3: not running" >&2; exit 2; fi\n'
                     'echo "scrub cancelled"\n')
    btrfs.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ.get("PATH", ""))
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    assert statbtrfs.cancel_scrub("/mnt/running") is None
    assert statbtrfs.cancel_scrub("/mnt/done") == "ERROR: scrub cancel failed on /mnt/done: not running"


@pytest.mark.parametrize("answer", ["", "n", "no", "anything"])
def test_ctrl_c_on_terminal_defaults_to_keep_running(monkeypatch, capsys, answer):
    _interactive(monkeypatch, answer)
    fake, code = _interrupted_run(monkeypatch)
    assert fake.cancelled == []
    assert "btrfs scrub cancel" in capsys.readouterr().out


def test_ctrl_c_at_the_prompt_keeps_scrubs_running(monkeypatch):
    _interactive(monkeypatch, None)

    def raise_interrupt(prompt=""):
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", raise_interrupt)
    fake, code = _interrupted_run(monkeypatch)
    assert fake.cancelled == []
    assert code == statbtrfs.EXIT_INTERRUPTED


def test_ctrl_c_while_a_start_runs_lists_that_scrub_and_offers_to_cancel_it(monkeypatch, capsys):
    # The start has a session or group of its own, so the Ctrl-C does not stop the scrub: up to 0.54 it was in no list.
    prompts = _interactive(monkeypatch, "y")
    fake = FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c"], polls=50).install(monkeypatch, statbtrfs)

    def start(mount):
        result = fake.start_scrub(mount)
        if mount == "/mnt/b":
            raise KeyboardInterrupt
        return result

    monkeypatch.setattr(statbtrfs, "start_scrub", start)
    assert _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"]) == statbtrfs.EXIT_INTERRUPTED
    out = capsys.readouterr().out
    assert "Still running (started by this run): /mnt/a, /mnt/b" in out, out
    assert "Never started: /mnt/c" in out
    assert prompts == ["Cancel 2 running scrubs started by this run? [y/N] "]
    assert fake.cancelled == ["/mnt/a", "/mnt/b"]


@pytest.mark.parametrize("when", ["before-the-run", "while-it-waited"])
def test_ctrl_c_while_a_start_finds_a_scrub_of_somebody_elses_does_not_offer_to_cancel_that_one(monkeypatch, capsys, when):
    # cron scrubs /mnt/d, and the last reading before the start says so (the start would have too: "already running").
    prompts = _interactive(monkeypatch, "y")
    fake = FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c", "/mnt/d"], polls={"/mnt/a": 50, "/mnt/b": 2, "/mnt/c": 2, "/mnt/d": 50},
                     running=["/mnt/d"] if when == "before-the-run" else []).install(monkeypatch, statbtrfs)

    def start(mount):
        result = fake.start_scrub(mount)
        if mount == "/mnt/c" and when == "while-it-waited":
            fake._run("/mnt/d")
        if mount == "/mnt/d":
            raise KeyboardInterrupt
        return result

    monkeypatch.setattr(statbtrfs, "start_scrub", start)
    limit = "4" if when == "before-the-run" else "3"  # 3: /mnt/d waits, and starts once /mnt/b and /mnt/c have ended
    assert _run(monkeypatch, ["-s", "-m", limit, "--scrub_command_lockout", "0", "-i", "1"]) == statbtrfs.EXIT_INTERRUPTED
    out = capsys.readouterr().out.split("Interrupted.")[1]
    ours = ["/mnt/a", "/mnt/b", "/mnt/c"] if when == "before-the-run" else ["/mnt/a"]
    assert "Still running (started by this run): {}\n".format(", ".join(ours)) in out, out
    assert "Still running (started elsewhere): /mnt/d\n" in out, out
    assert len(prompts) == 1
    assert fake.cancelled == ours


def test_ctrl_c_lists_no_scrub_as_started_by_this_run_that_did_not_start(monkeypatch, capsys):
    # Interrupted at the first sleep, before any poll: what is listed is what this run recorded at its starts.
    fake = FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c"], polls=50, running=["/mnt/c"], interrupt_on_sleep=1,
                     start_results={"/mnt/b": ("failed", "ERROR: no")})
    fake.install(monkeypatch, statbtrfs)
    assert _run(monkeypatch, ["-s", "-m", "3", "-i", "1"]) == statbtrfs.EXIT_INTERRUPTED
    out = capsys.readouterr().out
    assert "Still running (started by this run): /mnt/a\n" in out, out
    assert "/mnt/b" not in out.split("Interrupted.")[1]
    assert "started elsewhere" not in out  # /mnt/c was never read as running before the Ctrl-C


def test_describe_scrub():
    assert statbtrfs.describe_scrub(None) == "status unknown"
    assert statbtrfs.describe_scrub(statbtrfs.parse_scrub_status(SCRUB_NEVER)) == "Never"


def test_scrub_without_stats_yet_still_counts_as_running(monkeypatch, capsys):
    # Real btrfs prints "no stats available" (no Status: line) until the scrub's first progress record.
    fake = FakeBtrfs(["/mnt/a"], polls=4, stats_delay=3).install(monkeypatch, statbtrfs)
    code = _run(monkeypatch, ["-s", "--scrub_command_lockout", "0", "-i", "1"])
    out = capsys.readouterr().out
    assert fake.status_polls == 6  # 1 before the start + 3 without stats + 1 running + 1 finished
    assert "/mnt/a: finished, OK" in out
    assert code == statbtrfs.EXIT_OK


def test_max_respected_while_scrubs_have_no_stats_yet(monkeypatch):
    fake = FakeBtrfs(["/mnt/a", "/mnt/b"], polls=4, stats_delay=3).install(monkeypatch, statbtrfs)
    _run(monkeypatch, ["-s", "-m", "1", "--scrub_command_lockout", "0", "-i", "1"])
    # /mnt/b must wait for /mnt/a to finish, not start while /mnt/a shows "no stats available".
    assert fake.started[1][1] - fake.started[0][1] >= 5
