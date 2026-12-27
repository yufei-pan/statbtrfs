import os
import sys
import types

import pytest

import statbtrfs


class Execv(Exception):
    """Raised by the fake os.execv so the test sees what would have been exec'd."""


@pytest.fixture
def non_root(monkeypatch):
    monkeypatch.setattr(statbtrfs, "_is_root", lambda: False)
    monkeypatch.setattr(statbtrfs.shutil, "which", lambda name: "/usr/bin/sudo" if name == "sudo" else None)
    execs = []

    def fake_execv(path, args):
        execs.append((path, args))
        raise Execv()

    monkeypatch.setattr(statbtrfs.os, "execv", fake_execv)
    return execs


@pytest.fixture(params=[True, False], ids=["terminal", "no-terminal"])
def terminal(request, monkeypatch):
    """Both outcomes of the check for a controlling terminal, forced; plain sudo allowed with no terminal, as for a
    library caller that never calls acquire_root."""
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: request.param)
    monkeypatch.setattr(statbtrfs, "_PLAIN_SUDO_WITHOUT_TERMINAL", True)
    return request.param


def _sudo(terminal):
    """The per-command sudo of a command multiCMD runs: `sudo -n` while statbtrfs has a terminal, where sudo could stop
    at a prompt (in multiCMD's process group it can't read the terminal); plain sudo without one, where it can't."""
    return ["sudo", "-n"] if terminal else ["sudo"]


def _fake_run_command(seen, returncode=0, stdout=(), stderr=()):
    """multiCMD.run_command as statbtrfs calls it: records each command, and answers in the shape its flags ask for, as
    the real one does (with return_object the task, else the stdout lines, then the stderr's with with_stdErr)."""
    def run_command(command, with_stdErr=False, return_object=False, **kw):
        seen.append(command)
        if return_object:
            return types.SimpleNamespace(returncode=returncode, stdout=list(stdout), stderr=list(stderr))
        return list(stdout) + (list(stderr) if with_stdErr else [])
    return run_command


def _sudo_list_returns(monkeypatch, code, tty=True, foreground=False):
    """sudo -l answers `code`, and lists no rule; stdin is a terminal or not, and statbtrfs holds its controlling terminal's
    foreground or not (both forced: never what the machine that runs the tests has)."""
    checks = []
    monkeypatch.setattr(statbtrfs.subprocess, "call", lambda cmd, **kw: checks.append(cmd) or code)
    monkeypatch.setattr(statbtrfs.subprocess, "run", lambda cmd, **kw: checks.append(cmd) or types.SimpleNamespace(stdout=b""))
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: tty, raising=False)
    monkeypatch.setattr(statbtrfs, "_in_foreground", lambda: foreground)
    return checks


def test_acquire_root_as_root_runs_nothing(monkeypatch):
    monkeypatch.setattr(statbtrfs, "_is_root", lambda: True)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", True)
    monkeypatch.setattr(statbtrfs.subprocess, "call", lambda *a, **k: pytest.fail("no sudo check as root"))
    statbtrfs.acquire_root(["-s"])
    assert statbtrfs.USE_SUDO is False


def test_run_as_root_the_commands_get_libc_fatal_stderr(monkeypatch):
    # glibc (EL7's 2.17) writes an abort's dump to the controlling terminal unless LIBC_FATAL_STDERR_ is set; set, it
    # goes to stderr, into the reply. A real child of multiCMD's, as the btrfs commands are, gets it.
    monkeypatch.setattr(statbtrfs, "_is_root", lambda: True)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)  # acquire_root sets it: restored after the test
    monkeypatch.delenv("LIBC_FATAL_STDERR_", raising=False)
    statbtrfs.acquire_root([])
    assert statbtrfs.execute_command(["sh", "-c", "echo ${LIBC_FATAL_STDERR_-unset}"]) == ["1"]


def test_behind_the_fallback_libc_fatal_stderr_is_not_set(monkeypatch, non_root):
    # sudo's env_reset would drop it: the fallback leaves the environment as it found it.
    _sudo_list_returns(monkeypatch, 1)
    monkeypatch.setattr(statbtrfs, "first_btrfs_mount", lambda: None)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)  # acquire_root sets it: restored after the test
    monkeypatch.delenv("LIBC_FATAL_STDERR_", raising=False)
    statbtrfs.acquire_root([])
    assert statbtrfs.USE_SUDO is True
    assert "LIBC_FATAL_STDERR_" not in os.environ


def test_acquire_root_without_sudo_exits(monkeypatch, capsys):
    monkeypatch.setattr(statbtrfs, "_is_root", lambda: False)
    monkeypatch.setattr(statbtrfs.shutil, "which", lambda name: None)
    with pytest.raises(SystemExit) as ei:
        statbtrfs.acquire_root([])
    assert ei.value.code == statbtrfs.EXIT_FAILURE == 2
    assert "needs root" in capsys.readouterr().out


def test_acquire_root_reexecs_when_sudo_allows_it(monkeypatch, non_root):
    checks = _sudo_list_returns(monkeypatch, 0, tty=True)
    with pytest.raises(Execv):
        statbtrfs.acquire_root(["-s", "pool"])
    script = os.path.abspath(statbtrfs.__file__)
    assert checks == [["/usr/bin/sudo", "-l", "--", sys.executable, script, "-s", "pool"]]
    assert non_root == [("/usr/bin/sudo", ["/usr/bin/sudo", "--", sys.executable, script, "-s", "pool"])]


@pytest.mark.parametrize("tty,foreground,asks", [
    (True, True, True),     # statbtrfs in a terminal
    (True, False, True),    # `statbtrfs &` from an interactive shell: stdin is the terminal, sudo stops at its prompt, and
                            # `fg` goes on; `-n -l` would refuse a sudo that authenticates with no question
    (False, True, True),    # `statbtrfs </dev/null`, a pipe, nohup in the foreground: sudo asks on the terminal, not on stdin
    (False, False, False),  # cron, `ssh host statbtrfs`, `statbtrfs </dev/null &` in an interactive shell: nobody to ask
], ids=["terminal", "background-with-stdin-terminal", "foreground-stdin-elsewhere", "no-one-to-ask"])
def test_acquire_root_asks_for_a_password_only_where_someone_can_answer(monkeypatch, non_root, tty, foreground, asks):
    checks = _sudo_list_returns(monkeypatch, 0, tty=tty, foreground=foreground)
    with pytest.raises(Execv):
        statbtrfs.acquire_root([])
    assert [check[:4] for check in checks] == ([["/usr/bin/sudo", "-l", "--", sys.executable]] if asks else
                                              [["/usr/bin/sudo", "-n", "-l", "--"], ["/usr/bin/sudo", "-n", "-l"]])


# The kinds of sudo rule where nobody can type a password: what `sudo -n -l` lists (as sudo 1.8.23, 1.9.5, 1.9.9, 1.9.16 and 1.9.17
# print it into a pipe), whether statbtrfs is among it, and which of the two sudo runs with no password: "script" (statbtrfs as it
# runs itself) or "btrfs". One NOPASSWD rule, for anything, is enough for the listing to need no password.
PASSWORD_FOR_ALL = "    (ALL) ALL\n"
SCRIPT = f"{sys.executable} {os.path.abspath(statbtrfs.__file__)}"
SUDO_RULES = {
    # rule: (the list, statbtrfs is in it, runs, statbtrfs runs itself again, how btrfs runs else, refused `sudo -n`, refused plain sudo)
    "NOPASSWD for all": ("    (ALL) NOPASSWD: ALL\n", True, "script btrfs", True, None, 0, 0),
    "NOPASSWD for the script": (f"    (ALL) NOPASSWD: {SCRIPT} *\n", True, "script", True, None, 0, 0),
    "NOPASSWD for btrfs": ("    (ALL) NOPASSWD: /usr/sbin/btrfs\n", False, "btrfs", False, ["sudo"], 0, 0),
    "password for all": (PASSWORD_FOR_ALL, False, "", False, ["sudo", "-n"], 0, 1),
    "password for all, NOPASSWD for btrfs": (
        PASSWORD_FOR_ALL + "    (ALL) NOPASSWD: /usr/sbin/btrfs\n", True, "btrfs", False, ["sudo", "-n"], 0, 0),
    "password for all, NOPASSWD for something else": (  # the re-exec is what sudo refuses, as in 0.54
        PASSWORD_FOR_ALL + "    (ALL) NOPASSWD: /usr/bin/id\n", True, "", True, None, 0, 1),
    "password for all, NOPASSWD for the script": (
        PASSWORD_FOR_ALL + f"    (ALL) NOPASSWD: {SCRIPT} *\n", True, "script", True, None, 0, 0),
    "password for all, NOPASSWD for the script with these arguments": (
        PASSWORD_FOR_ALL + f"    (ALL) NOPASSWD: {SCRIPT} -s pool\n", True, "script", True, None, 0, 0),
    "password for all, NOPASSWD for the script and for btrfs": (
        PASSWORD_FOR_ALL + f"    (ALL) NOPASSWD: {SCRIPT} *, /usr/sbin/btrfs\n", True, "script btrfs", True, None, 0, 0),
    "password for all, NOPASSWD for a btrfs that sudo does not find": (  # the one rule with a refusal more than in 0.54: both fail
        PASSWORD_FOR_ALL + "    (ALL) NOPASSWD: /opt/other/btrfs\n", True, "", True, None, 1, 1),
    "a list that can't be read": ("", True, "script", True, None, 0, 0),
}


@pytest.mark.parametrize("rule", sorted(SUDO_RULES))
def test_with_nobody_to_ask_the_sudo_rule_decides_the_way(monkeypatch, non_root, rule):
    # Each refused `sudo -n` is a line in sudo's log, a mail to root on Debian, and on sudo 1.9.9 a counted failed login; each
    # refused plain sudo is a counted failed login everywhere (pam_faillock). No rule that works gets one that it did not get in 0.54.
    listing, listed, runs, reruns, btrfs, refused_n, refused_plain = SUDO_RULES[rule]
    script = [sys.executable, os.path.abspath(statbtrfs.__file__), "-s", "pool"]
    refused = []

    def call(command, **kw):
        if command[1:4] == ["-n", "-l", "--"]:
            assert command[4:] == script
            return 0 if listed else 1
        assert [word for word in command[1:] if word != "--"] in (["-n", "btrfs", "--version"], ["btrfs", "filesystem", "show", "/mnt/a"])
        if "btrfs" in runs.split():
            return 0
        refused.append("-n" in command)
        return 1

    def run(command, **kw):
        assert command == ["/usr/bin/sudo", "-n", "-l"] and kw["stdout"] == statbtrfs.subprocess.PIPE
        return types.SimpleNamespace(stdout=("User u1 may run the following commands on h\udcf6st:\n" + listing).encode(
            errors="surrogateescape"))

    monkeypatch.setattr(statbtrfs.subprocess, "call", call)
    monkeypatch.setattr(statbtrfs.subprocess, "run", run)
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: False, raising=False)
    monkeypatch.setattr(statbtrfs, "_in_foreground", lambda: False)
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: False)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs, "_PLAIN_SUDO_WITHOUT_TERMINAL", True)
    monkeypatch.setattr(statbtrfs, "first_btrfs_mount", lambda: "/mnt/a")
    if reruns:
        with pytest.raises(Execv):
            statbtrfs.acquire_root(["-s", "pool"])
        assert non_root == [("/usr/bin/sudo", ["/usr/bin/sudo", "--"] + script)]
        if "script" not in runs.split():
            refused.append(False)
    else:
        statbtrfs.acquire_root(["-s", "pool"])
        assert non_root == []
        assert statbtrfs._as_root(["btrfs", "device", "stats", "/mnt/a"]) == btrfs + ["btrfs", "device", "stats", "/mnt/a"]
    assert (refused.count(True), refused.count(False)) == (refused_n, refused_plain)


@pytest.mark.parametrize("entries, alone", [
    (["(ALL) ALL", "(ALL) NOPASSWD: /usr/sbin/btrfs"], True),
    (["(ALL : ALL) ALL", "(root) NOPASSWD: /sbin/btrfs *"], True),
    (["(ALL : ALL) ALL", "(ALL : ALL) NOPASSWD: /usr/sbin/btrfs"], True),
    (["(ALL) ALL", "(ALL) NOPASSWD: SETENV: /usr/bin/id -u *, /usr/sbin/btrfs, NOEXEC: /usr/bin/env"], True),
    (["(ALL) NOPASSWD: /usr/sbin/btrfs, PASSWD: /usr/bin/id"], True),
    (["(ALL) ALL", "(ALL) NOPASSWD: /usr/sbin/btrfs", "(daemon) ALL"], True),  # another user's
    # the last one that fits decides
    (["(ALL) NOPASSWD: /usr/sbin/btrfs", "(ALL) ALL"], False),
    (["(ALL) NOPASSWD: ALL", "(ALL) PASSWD: /usr/bin/python3", "(ALL) NOPASSWD: /usr/sbin/btrfs"], True),
    (["(ALL) NOPASSWD: /usr/bin/id, PASSWD: /usr/sbin/btrfs"], False),
    (["(ALL) NOPASSWD: /usr/bin/id", "(ALL) /usr/sbin/btrfs"], False),  # its own rule, or not: sudo does not tell
    # not for all that btrfs is asked: the rest would be refused, one by one
    (["(ALL) ALL", "(ALL) NOPASSWD: /usr/sbin/btrfs filesystem show *, /usr/sbin/btrfs scrub status *"], False),
    (["(ALL) ALL", "(ALL) NOPASSWD: /usr/sbin/btrfs, PASSWD: /usr/sbin/btrfs scrub start *"], False),
    # it, or what it can stand for, fits this script too, which then runs itself again, as in 0.54
    (["(ALL) NOPASSWD: ALL"], False),
    (["(ALL) ALL", "(ALL) NOPASSWD: /usr/sbin/btrfs, /usr/bin/python3 /opt/statbtrfs.py *"], False),
    (["(ALL) ALL", r"(ALL) NOPASSWD: /usr/bin/python3 /opt/statbtrfs.py --color\=never, /usr/sbin/btrfs"], False),
    (["(ALL) NOPASSWD: /usr/sbin/btrfs", "(ALL) NOPASSWD: /usr/sbin/"], False),
    (["(ALL) NOPASSWD: /usr/sbin/btrfs", "(ALL) NOPASSWD: /usr/*bin/*"], False),
    (["(ALL) NOPASSWD: /usr/sbin/btrfs", "(ALL) NOPASSWD: ^/usr/sbin/btrfs$"], False),
    # none
    (["(ALL) ALL", "(ALL) NOPASSWD: /usr/bin/id"], False),
    (["(ALL) ALL", "(ALL) NOPASSWD: /opt/not-btrfs, /opt/btrfs/run"], False),
    (["(ALL) ALL", "(daemon) NOPASSWD: /usr/sbin/btrfs"], False),
    (["(ALL) ALL", "(ALL, !root) NOPASSWD: /usr/sbin/btrfs"], False),
    (["(ALL) ALL"], False),
    ([], False),
])
def test_what_sudo_lists_says_whether_only_btrfs_needs_no_password(monkeypatch, entries, alone):
    monkeypatch.setattr(sys, "executable", "/usr/bin/python3")
    listing = ("Matching Defaults entries for u1 on host:\n    env_reset, logfile=/var/log/sudo.log\n\n"
               "User u1 may run the following commands on host:\n" + "".join(f"    {entry}\n" for entry in entries))
    assert statbtrfs._only_btrfs_needs_no_password(listing) is alone


@pytest.mark.parametrize("foreground,asks", [(True, True), (False, False)], ids=["foreground", "background"])
def test_acquire_root_with_no_stdin_is_not_a_terminal_input(monkeypatch, non_root, foreground, asks):
    # `statbtrfs 0<&-`: fd 0 is closed, so Python's sys.stdin is None; it is not a terminal, and the foreground decides
    checks = _sudo_list_returns(monkeypatch, 0, foreground=foreground)
    monkeypatch.setattr(statbtrfs.sys, "stdin", None)
    with pytest.raises(Execv):
        statbtrfs.acquire_root([])
    assert [check[:4] for check in checks] == ([["/usr/bin/sudo", "-l", "--", sys.executable]] if asks else
                                              [["/usr/bin/sudo", "-n", "-l", "--"], ["/usr/bin/sudo", "-n", "-l"]])


def test_acquire_root_falls_back_to_per_command_sudo(monkeypatch, non_root, terminal):
    # e.g. sudoers allows only /usr/bin/btrfs: re-running the script is refused. With no terminal a plain
    # `sudo btrfs filesystem show <first mount>` follows, refused too here (a password sudo with nobody to ask), so the
    # commands run as `sudo -n` there as well. On one, sudo is asked to sign in (the next test).
    checks = _sudo_list_returns(monkeypatch, 1)
    monkeypatch.setattr(statbtrfs, "first_btrfs_mount", lambda: "/mnt/a")
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    statbtrfs.acquire_root([])
    assert non_root == []
    assert statbtrfs.USE_SUDO is True
    show = ["btrfs", "filesystem", "show", "/mnt/a"]
    assert checks[1:] == ([["/usr/bin/sudo", "-n", "--"] + show, ["/usr/bin/sudo", "-v"]] if terminal else [["/usr/bin/sudo"] + show])
    seen = []
    monkeypatch.setattr(statbtrfs.multiCMD, "run_command", _fake_run_command(seen, stdout=["out"], stderr=["err"]))
    assert statbtrfs.execute_command(["btrfs", "scrub", "status", "/mnt/a"]) == ["out", "err"]
    assert seen == [["sudo", "-n", "btrfs", "scrub", "status", "/mnt/a"]]


@pytest.mark.parametrize("someone, mount, runs, asked", [
    (True, "/mnt/a", False, True),    # a password rule for btrfs
    (True, "/mnt/a", True, False),    # NOPASSWD, or what the listing asked for is remembered
    (True, None, False, False),       # nothing to check
    (False, "/mnt/a", False, False),  # `statbtrfs </dev/null &`: it would stop at the prompt
], ids=["needs-a-password", "runs", "no-btrfs-mount", "no-one-to-ask"])
def test_at_a_terminal_sudo_asks_for_the_password_that_btrfs_needs(monkeypatch, non_root, someone, mount, runs, asked):
    # A password rule for btrfs beside a NOPASSWD one for anything else: `sudo -l` asks for no password then (listpw), and up to
    # 0.55 nothing did: every command was refused, exit 2.
    calls = []

    def call(command, **kw):
        calls.append(command[1:])
        return 0 if command[1:] == ["-n", "--", "btrfs", "filesystem", "show", "/mnt/a"] and runs else 1

    monkeypatch.setattr(statbtrfs.subprocess, "call", call)
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: someone, raising=False)
    monkeypatch.setattr(statbtrfs, "_in_foreground", lambda: someone)
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: True)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs, "_PLAIN_SUDO_WITHOUT_TERMINAL", True)
    monkeypatch.setattr(statbtrfs, "first_btrfs_mount", lambda: mount)
    statbtrfs.acquire_root([])
    assert (["-v"] in calls) is asked
    assert len(calls) == 1 + (someone and mount is not None) + asked
    assert statbtrfs._as_root(["btrfs"]) == ["sudo", "-n", "btrfs"]


@pytest.mark.parametrize("runs, prefix", [(0, ["sudo"]), (1, ["sudo", "-n"])], ids=["signs-in", "cannot"])
def test_with_no_terminal_one_plain_sudo_decides_how_the_commands_run(monkeypatch, non_root, runs, prefix):
    # cron, `ssh host statbtrfs`, mssh, and sudo may not run statbtrfs: one plain `sudo btrfs filesystem show <first
    # mount>`, an extra run of the command the run makes first (a rule that lists btrfs's subcommands refuses
    # `btrfs --version`).
    # Where it runs (NOPASSWD, a sign-in with no question or through an askpass helper), each command runs as plain
    # sudo, as in 0.46; where it can't, as `sudo -n`, whose refusal PAM does not count as a failed login (plain sudo's
    # it does).
    checks = []

    def call(command, **kw):
        checks.append(command)
        return 1 if "-l" in command else runs  # the re-exec check is refused; the plain sudo answers `runs`

    monkeypatch.setattr(statbtrfs.subprocess, "call", call)
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: False, raising=False)
    monkeypatch.setattr(statbtrfs, "_in_foreground", lambda: False)
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: False)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs, "_PLAIN_SUDO_WITHOUT_TERMINAL", True)
    monkeypatch.setattr(statbtrfs, "first_btrfs_mount", lambda: "/mnt/a")
    statbtrfs.acquire_root(["-s"])
    assert checks[0][:3] == ["/usr/bin/sudo", "-n", "-l"]
    assert checks[1:] == [["/usr/bin/sudo", "btrfs", "filesystem", "show", "/mnt/a"]]
    seen = []
    monkeypatch.setattr(statbtrfs.multiCMD, "run_command", _fake_run_command(seen))
    statbtrfs.execute_command(["btrfs", "device", "stats", "/mnt/a"])
    assert seen == [prefix + ["btrfs", "device", "stats", "/mnt/a"]]


def test_with_no_terminal_and_no_btrfs_mount_there_is_no_probe(monkeypatch, non_root):
    # No btrfs mount: statbtrfs runs no btrfs command, so no sudo is tried for the run.
    checks = []

    def call(command, **kw):
        checks.append(command)
        return 1

    monkeypatch.setattr(statbtrfs.subprocess, "call", call)
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: False, raising=False)
    monkeypatch.setattr(statbtrfs, "_in_foreground", lambda: False)
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: False)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs, "first_btrfs_mount", lambda: None)
    statbtrfs.acquire_root([])
    assert [c[:3] for c in checks] == [["/usr/bin/sudo", "-n", "-l"]]
    assert statbtrfs.USE_SUDO is True


@pytest.mark.parametrize("runs, prefix", [(0, ["sudo"]), (1, ["sudo", "-n"])], ids=["signs-in", "cannot"])
def test_a_run_that_lost_its_terminal_asks_one_plain_sudo_how_its_commands_run(monkeypatch, non_root, runs, prefix):
    # `nohup statbtrfs -s` and a logout, behind the per-command sudo: up to 0.54 every command from then on was plain sudo.
    # With a password sudo each is a failed login (pam_faillock locks the account at three); a sudo that signs in with no
    # question goes on working. One plain sudo tells the two apart, as in a run that begins with no terminal.
    checks = _sudo_list_returns(monkeypatch, 1)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs, "_PLAIN_SUDO_WITHOUT_TERMINAL", True)
    monkeypatch.setattr(statbtrfs, "first_btrfs_mount", lambda: "/mnt/a")
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: True)
    statbtrfs.acquire_root(["-s"])
    command = ["btrfs", "scrub", "status", "/mnt/b"]
    assert statbtrfs._as_root(command) == ["sudo", "-n"] + command
    assert ["/usr/bin/sudo", "btrfs", "filesystem", "show", "/mnt/a"] not in checks  # while there is a terminal
    del checks[:]
    monkeypatch.setattr(statbtrfs.subprocess, "call", lambda cmd, **kw: checks.append(cmd) or runs)
    monkeypatch.setattr(statbtrfs, "_has_terminal", lambda: False)
    assert [statbtrfs._as_root(command) for _ in range(3)] == [prefix + command] * 3
    assert checks == [["sudo", "btrfs", "filesystem", "show", "/mnt/a"]]  # once


def test_scrub_cancel_goes_through_per_command_sudo(monkeypatch, terminal):
    monkeypatch.setattr(statbtrfs, "USE_SUDO", True)
    seen = []
    monkeypatch.setattr(statbtrfs.multiCMD, "run_command", _fake_run_command(seen))
    assert statbtrfs.cancel_scrub("/mnt/a") is None
    assert seen == [_sudo(terminal) + ["btrfs", "scrub", "cancel", "/mnt/a"]]


def test_execute_commands_prefixes_sudo_and_caps_parallelism(monkeypatch, terminal):
    monkeypatch.setattr(statbtrfs, "USE_SUDO", True)
    seen = {}

    def fake_run_commands(cmds, **kw):
        seen["cmds"], seen["kw"] = cmds, kw
        return [types.SimpleNamespace(returncode=0, stdout=[], stderr=[]) for _ in cmds]

    monkeypatch.setattr(statbtrfs.multiCMD, "run_commands", fake_run_commands)
    statbtrfs.execute_commands([["btrfs", "device", "stats", "/mnt/a"]])
    assert seen["cmds"] == [_sudo(terminal) + ["btrfs", "device", "stats", "/mnt/a"]]
    assert seen["kw"]["max_threads"] == statbtrfs.MAX_PARALLEL_COMMANDS


# Says something on both streams, then ends as told. Made non-dumpable first (Linux), so that a signal starts no core
# handler of the machine that runs the tests.
_ENDS = """
import os, resource, signal, sys
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
try:
    import ctypes
    ctypes.CDLL(None).prctl(4, 0, 0, 0, 0)
except (ImportError, AttributeError):
    pass
print("out")
sys.stdout.flush()
sys.stderr.write("err\\n")
sys.stderr.flush()
if sys.argv[1].startswith("SIG"):
    os.kill(os.getpid(), getattr(signal, sys.argv[1]))
    signal.pause()
sys.exit(int(sys.argv[1]))
"""


@pytest.mark.parametrize("end, killed", [("SIGABRT", 6), ("SIGSEGV", 11), ("SIGKILL", 9), ("0", 0), ("1", 0)])
def test_a_reply_says_which_signal_killed_its_command(monkeypatch, end, killed):
    # Real commands through the real multiCMD.
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    [reply] = statbtrfs.execute_commands([[sys.executable, "-c", _ENDS, end]])
    assert (reply, reply.killed) == (["out", "err"], killed)


def test_a_command_multicmd_could_not_run_was_not_killed(monkeypatch):
    # Its Task's exit status is then -1, which is no signal there (SIGHUP is 1).
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    monkeypatch.setattr(statbtrfs.multiCMD, "run_commands", lambda commands, **kw: [
        types.SimpleNamespace(returncode=-1, stdout=[], stderr=["can't start new thread"])])
    [reply] = statbtrfs.execute_commands([["btrfs", "device", "stats", "/mnt/a"]])
    assert (reply, reply.killed) == (["can't start new thread"], 0)


def test_has_terminal_is_whether_dev_tty_opens_not_whether_stdin_is_one(monkeypatch):
    real_open, opened, closed = os.open, [], []

    def fake_open(path, flags, *a, **k):
        if path != "/dev/tty":
            return real_open(path, flags, *a, **k)
        opened.append(flags)
        if outcome == "none":
            raise OSError(6, "No such device or address")
        return 99

    monkeypatch.setattr(statbtrfs.os, "open", fake_open)
    monkeypatch.setattr(statbtrfs.os, "close", lambda fd: closed.append(fd))
    # stdin is not a terminal, but /dev/tty opens: `statbtrfs </dev/null` in a terminal
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: False, raising=False)
    outcome = "tty"
    assert statbtrfs._has_terminal() is True
    assert opened == [os.O_RDWR | os.O_NOCTTY] and closed == [99]  # opened as not to make it ours, and closed
    # stdin is a terminal as far as it can tell, but there is no controlling terminal to open
    monkeypatch.setattr(statbtrfs.sys.stdin, "isatty", lambda: True, raising=False)
    outcome = "none"
    assert statbtrfs._has_terminal() is False


@pytest.mark.parametrize("outcome", ["ours", "another-group", "no-terminal", "unreadable"])
def test_in_foreground_is_whether_our_group_is_the_terminals(monkeypatch, outcome):
    real_open, opened, closed = os.open, [], []

    def fake_open(path, flags, *a, **k):
        if path != "/dev/tty":
            return real_open(path, flags, *a, **k)
        opened.append(flags)
        if outcome == "no-terminal":
            raise OSError(6, "No such device or address")
        return 99

    def tcgetpgrp(fd):
        assert fd == 99
        if outcome == "unreadable":
            raise OSError(25, "Inappropriate ioctl for device")
        return 4000 if outcome == "ours" else 4001

    monkeypatch.setattr(statbtrfs.os, "open", fake_open)
    monkeypatch.setattr(statbtrfs.os, "close", lambda fd: closed.append(fd))
    monkeypatch.setattr(statbtrfs.os, "tcgetpgrp", tcgetpgrp)
    monkeypatch.setattr(statbtrfs.os, "getpgrp", lambda: 4000)
    monkeypatch.setattr(statbtrfs.os, "getpid", lambda: 4001)  # the group is asked for, not the process
    assert statbtrfs._in_foreground() is (outcome == "ours")
    assert opened == [os.O_RDWR | os.O_NOCTTY]  # not to make it ours
    assert closed == ([] if outcome == "no-terminal" else [99])


_REAL_TERMINAL_CHILD = """
import fcntl, os, sys, termios
sys.path.insert(0, sys.argv[1])
import statbtrfs
fcntl.ioctl(os.open(sys.argv[2], os.O_RDWR | os.O_NOCTTY), termios.TIOCSCTTY, 0)  # a session leader: now our terminal
reader, writer = os.pipe()
if os.fork() == 0:
    os.setpgid(0, 0)  # a group of its own, which is not the terminal's foreground
    os.write(writer, b"background=%d" % statbtrfs._in_foreground())
    os._exit(0)
os.wait()
print("foreground=%d" % statbtrfs._in_foreground(), os.read(reader, 64).decode())
"""


def test_in_foreground_on_a_real_terminal():
    import pty
    import subprocess
    try:
        master, slave = pty.openpty()
    except OSError as e:
        pytest.skip(f"no pseudo-terminal here: {e}")
    try:
        done = subprocess.run([sys.executable, "-c", _REAL_TERMINAL_CHILD, os.path.dirname(statbtrfs.__file__),
                               os.ttyname(slave)], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, start_new_session=True, timeout=60)
    finally:
        os.close(master)
        os.close(slave)
    assert done.stdout.split() == ["foreground=1", "background=0"], done.stderr


def test_btrfs_replies_carry_stderr_after_stdout(monkeypatch):
    # `btrfs scrub status` that fails to read part way exits 0 and says so only on stderr.
    from fakes import SCRUB_FAILED_READ_MODERN, SHOW_SINGLE, STATS_ZERO, install_mounts
    monkeypatch.setattr(statbtrfs, "USE_SUDO", False)
    stdout = {"show": SHOW_SINGLE, "stats": STATS_ZERO, "status": SCRUB_FAILED_READ_MODERN[:-1]}
    stderr = {"status": SCRUB_FAILED_READ_MODERN[-1:]}

    def run_commands(cmds, with_stdErr=False, return_object=False, **kw):
        if return_object:
            return [types.SimpleNamespace(returncode=0, stdout=stdout[c[2]], stderr=stderr.get(c[2], [])) for c in cmds]
        return [stdout[c[2]] + (stderr.get(c[2], []) if with_stdErr else []) for c in cmds]

    def run_command(cmd, **kw):
        return run_commands([cmd], **kw)[0]

    monkeypatch.setattr(statbtrfs.multiCMD, "run_commands", run_commands)
    monkeypatch.setattr(statbtrfs.multiCMD, "run_command", run_command)
    install_mounts(monkeypatch, statbtrfs, ["/dev/sdx /mnt/a btrfs rw 0 0"])
    [fs] = statbtrfs.discover_filesystems(statbtrfs.find_btrfs_mounts())
    status = statbtrfs.build_status(statbtrfs.poll_filesystems([fs]))
    assert status.scrubs["/mnt/a"]["scrub_status"] == "unknown"
    assert status.failures == ["/mnt/a"]
    assert statbtrfs.execute_command(["btrfs", "scrub", "status", "/mnt/a"]) == SCRUB_FAILED_READ_MODERN
