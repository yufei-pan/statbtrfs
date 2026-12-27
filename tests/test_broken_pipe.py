"""`statbtrfs | head`: a reader that exits early ends the run quietly; and output that can't be written."""
import errno
import os
import subprocess
import sys
from pathlib import Path

import pytest

import statbtrfs
from fakes import FakeBtrfs

ROOT = Path(statbtrfs.__file__).resolve().parent

CHILD = """
import sys
sys.path.insert(0, {root!r})
import statbtrfs
statbtrfs.read_mountinfo = lambda: ["40 1 0:40 / /mnt/a rw shared:1 - btrfs /dev/sdx rw,space_cache"]  # not the host's
statbtrfs.execute_commands = {execute}
statbtrfs._is_root = lambda: True
statbtrfs.btrfs_not_found = lambda: False
sys.argv = ["statbtrfs", "--color=never"]
sys.exit(statbtrfs.main())
"""


def _run_with_gone_reader(execute):
    read_end, write_end = os.pipe()
    os.close(read_end)  # a reader that has already gone, as with `| head -0`
    child = subprocess.Popen([sys.executable, "-c", CHILD.format(root=str(ROOT), execute=execute)],
                             stdout=write_end, stderr=subprocess.PIPE)
    os.close(write_end)
    _, err = child.communicate()
    return child.returncode, err


def test_closed_pipe_exits_quietly_with_141():
    code, err = _run_with_gone_reader("lambda commands: [statbtrfs.Reply() for _ in commands]")
    assert err == b""  # no traceback, and no second error from the exit-time flush
    assert code == statbtrfs.EXIT_PIPE_CLOSED == 141


def test_ctrl_c_with_a_gone_reader_exits_130_quietly():
    # `statbtrfs | grep sda`, discovery hangs, Ctrl-C kills grep too: the 130 path must not print.
    code, err = _run_with_gone_reader("lambda commands: (_ for _ in ()).throw(KeyboardInterrupt())")
    assert err == b""
    assert code == statbtrfs.EXIT_INTERRUPTED == 130


def test_broken_pipe_from_any_print_is_caught(monkeypatch, capsys):
    def run():
        raise BrokenPipeError
    monkeypatch.setattr(statbtrfs, "run", run)
    assert statbtrfs.main() == statbtrfs.EXIT_PIPE_CLOSED


# --- output that can't be written, or not in stdout's encoding (0.56) -----------------------------

READS = """
import os, sys
sys.path[:0] = [{root!r}, {tests!r}]
import fakes, statbtrfs
real = statbtrfs.read_mountinfo
statbtrfs.read_mountinfo = lambda: real({table!r})
kinds = {{"show": fakes.make_show(fakes.uuid_for(1)), "stats": fakes.STATS_ZERO, "status": fakes.SCRUB_FINISHED_OK}}
def execute(commands):
    with open({asked!r}, "ab") as f:
        f.write(b"".join(os.fsencode(command[-1]) + b"\\n" for command in commands))
    return [statbtrfs.Reply(kinds[command[2]]) for command in commands]
statbtrfs.execute_commands = execute
statbtrfs.kernel_fs_info = statbtrfs.kernel_reading = statbtrfs.kernel_devices = lambda mount: None
statbtrfs._is_root = lambda: True
statbtrfs.btrfs_not_found = lambda: False
sys.argv = ["statbtrfs", "--color=never"]
sys.exit(statbtrfs.main())
"""


def _read(tmp_path, mount, environment=(), **kwargs):
    """statbtrfs in a process of its own, on one healthy filesystem mounted at mount (bytes): (what subprocess.run gives, the mount
    points that btrfs was asked about)."""
    table, asked = tmp_path / "mountinfo", tmp_path / "asked"
    table.write_bytes(b"40 1 0:40 / " + mount + b" rw shared:1 - btrfs /dev/sda1 rw,space_cache\n")
    script = READS.format(root=str(ROOT), tests=str(ROOT / "tests"), table=str(table), asked=str(asked))
    done = subprocess.run([sys.executable, "-c", script], env=dict(os.environ, **dict(environment)), timeout=60, **kwargs)
    return done, set(asked.read_bytes().splitlines())


# 3.6 in a C locale (CentOS 7's own) reads the name as ASCII: the escaped bytes then, whatever stdout's encoding is.
@pytest.mark.parametrize("environment, shown", [
    ({"PYTHONIOENCODING": "ascii"}, [rb"/mnt/donn\xe9es", rb"/mnt/donn\udcc3\udca9es"]),
    ({"LC_ALL": "C", "PYTHONIOENCODING": ""}, ["/mnt/données".encode(), rb"/mnt/donn\udcc3\udca9es"]),  # cron's: 3.6 takes ASCII for it
    ({"PYTHONIOENCODING": "utf-8"}, ["/mnt/données".encode(), rb"/mnt/donn\udcc3\udca9es"]),
], ids=["ascii", "cron", "utf-8"])
def test_a_name_that_stdout_has_no_code_for_ends_no_run(tmp_path, environment, shown):
    # Up to 0.55 a traceback, exit 1: the code for "problems found".
    done, asked = _read(tmp_path, "/mnt/données".encode(), environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert (done.returncode, done.stderr) == (statbtrfs.EXIT_OK, b"")
    assert any(name in done.stdout for name in shown), done.stdout
    assert asked == {"/mnt/données".encode()}  # btrfs gets the bytes themselves


@pytest.mark.skipif(not os.path.exists("/dev/full"), reason="Linux only")
@pytest.mark.parametrize("both", [False, True], ids=["stdout", "stderr-too"])
def test_a_full_disk_under_the_output_is_a_failed_check_not_a_problem_found(tmp_path, both):
    # Up to 0.55 a traceback and exit 1 or 120.
    with open("/dev/full", "wb") as full:
        done, asked = _read(tmp_path, b"/mnt/a", stdout=full, stderr=subprocess.STDOUT if both else subprocess.PIPE)
    assert done.returncode == statbtrfs.EXIT_FAILURE, done.stderr
    assert both or done.stderr == b"statbtrfs: not all of the output could be written: [Errno 28] No space left on device\n"
    assert asked == {b"/mnt/a"}


@pytest.mark.parametrize("ended, code", [(0, 2), (1, 1), (2, 2), (130, 130)])
def test_lost_output_changes_only_the_code_of_a_healthy_run(monkeypatch, capsys, ended, code):
    monkeypatch.setattr(statbtrfs, "run", lambda: statbtrfs._unwritten.append("no space") or ended)
    assert statbtrfs.main() == code
    assert capsys.readouterr().err == "statbtrfs: not all of the output could be written: no space\n"


def test_a_full_disk_under_the_log_leaves_no_filesystem_unscrubbed(monkeypatch, capsys):
    # `statbtrfs -s -m 1 >> log`: up to 0.55 the first scrub started, its message could not be written, and the run was over.
    fake = FakeBtrfs(["/mnt/a", "/mnt/b", "/mnt/c"], polls=1).install(monkeypatch, statbtrfs)

    def full(*args, file=None):
        if file is None:
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        real(*args, file=file)

    real = statbtrfs._print
    monkeypatch.setattr(statbtrfs, "_print", full)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "-s", "-m", "1", "-i", "1", "--scrub-command-lockout", "0"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    assert [mount for mount, _ in fake.started] == ["/mnt/a", "/mnt/b", "/mnt/c"]
    assert set(fake.state.values()) == {"finished"}
    assert "not all of the output could be written: [Errno 28] No space left on device\n" in capsys.readouterr().err
    assert [type(why) for why in statbtrfs._unwritten] == [str]  # not each error: its traceback held the table of its look
