import os
import subprocess
import sys

import pytest

import statbtrfs
from fakes import (
    MOUNT_LINES_MULTI,
    MOUNT_LINES_SINGLE,
    SCRUB_FINISHED_OK,
    SHOW_DEGRADED,
    SHOW_MULTI_DEVICE,
    SHOW_SINGLE,
    STATS_MULTI_DEVICE,
    STATS_ZERO,
    SUBVOL_MOUNT_LINES,
    SUBVOL_SHOWS,
    CommandMap,
    install_command_map,
    install_mounts,
    make_stats,
)


def _status_map_for_mounts(monkeypatch, mount_lines, mounts_show_stats_scrub):
    """Install mount lines and build a CommandMap of per-mount show/stats/scrub triples."""
    install_mounts(monkeypatch, statbtrfs, mount_lines)
    mapping = {}
    # execute_commands looks up each subcommand individually via _lookup
    for mount, (show, stats, scrub) in mounts_show_stats_scrub.items():
        mapping[("btrfs", "filesystem", "show", mount)] = show
        mapping[("btrfs", "device", "stats", mount)] = stats
        mapping[("btrfs", "scrub", "status", mount)] = scrub
    return CommandMap(mapping=mapping)


def test_main_no_mounts_message(monkeypatch, capsys):
    cm = CommandMap(default=[])
    install_command_map(monkeypatch, cm, statbtrfs)
    install_mounts(monkeypatch, statbtrfs, [])
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    statbtrfs.main()
    assert "No Btrfs mounts found." in capsys.readouterr().out


def test_main_status_prints_table_once(monkeypatch, capsys):
    cm = _status_map_for_mounts(
        monkeypatch,
        MOUNT_LINES_SINGLE,
        {"/mnt/a": (SHOW_SINGLE, STATS_ZERO, SCRUB_FINISHED_OK)},
    )
    install_command_map(monkeypatch, cm, statbtrfs)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None, **k: "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    sleeps = []
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: sleeps.append(s))
    statbtrfs.main()
    out = capsys.readouterr().out
    assert "TABLE" in out
    assert sleeps == []  # no -s => single pass, no sleep


def test_main_pattern_filters_mounts(monkeypatch, capsys):
    cm = _status_map_for_mounts(
        monkeypatch,
        MOUNT_LINES_MULTI,
        {
            "/data": (SHOW_SINGLE, STATS_ZERO, SCRUB_FINISHED_OK),
        },
    )
    install_command_map(monkeypatch, cm, statbtrfs)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None, **k: f"ROWS={len(rows)}")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "data"])
    statbtrfs.main()
    assert "ROWS=1" in capsys.readouterr().out


def test_main_table_shows_errors_from_every_device(monkeypatch, capsys):
    cm = _status_map_for_mounts(
        monkeypatch,
        MOUNT_LINES_SINGLE,
        {"/mnt/a": (SHOW_MULTI_DEVICE, STATS_MULTI_DEVICE, SCRUB_FINISHED_OK)},
    )
    install_command_map(monkeypatch, cm, statbtrfs)
    captured = {}

    def fake_table(rows, header=None, **k):
        captured["rows"], captured["header"] = rows, header
        return "TABLE"

    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", fake_table)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    statbtrfs.main()
    (row,) = captured["rows"]
    cells = dict(zip(captured["header"], row))
    assert cells["w_err"] == statbtrfs.color_error_count(7)
    assert cells["r_err"] == statbtrfs.color_error_count(1)
    assert cells["f_err"] == statbtrfs.color_error_count(2)
    assert cells["bit_rot"] == statbtrfs.color_error_count(42)
    assert cells["gen_err"] == statbtrfs.color_error_count(0)


def test_main_table_flags_degraded_filesystem(monkeypatch, capsys):
    cm = _status_map_for_mounts(
        monkeypatch,
        MOUNT_LINES_SINGLE,
        {"/mnt/a": (SHOW_DEGRADED, make_stats("/dev/nvme0n1", "/dev/nvme1n1"), SCRUB_FINISHED_OK)},
    )
    install_command_map(monkeypatch, cm, statbtrfs)
    captured = {}

    def fake_table(rows, header=None, **k):
        captured["rows"], captured["header"] = rows, header
        return "TABLE"

    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", fake_table)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    statbtrfs.main()
    (row,) = captured["rows"]
    cells = dict(zip(captured["header"], row))
    assert cells["Path"] == statbtrfs.format_device_path("/dev/nvme0n1", 1)


def _subvol_status_map(monkeypatch):
    return _status_map_for_mounts(
        monkeypatch,
        SUBVOL_MOUNT_LINES,
        {m: (show, STATS_ZERO, SCRUB_FINISHED_OK) for m, show in SUBVOL_SHOWS.items()},
    )


def test_main_lists_each_filesystem_once(monkeypatch):
    install_command_map(monkeypatch, _subvol_status_map(monkeypatch), statbtrfs)
    captured = {}

    def fake_table(rows, header=None, **k):
        captured["rows"], captured["header"] = rows, header
        return "TABLE"

    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", fake_table)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    statbtrfs.main()
    mounts = [dict(zip(captured["header"], row))["Mount"] for row in captured["rows"]]
    assert mounts == ["/, /home, /var/log", "/mnt/pool"]


def test_main_scrub_starts_once_per_filesystem(monkeypatch):
    install_command_map(monkeypatch, _subvol_status_map(monkeypatch), statbtrfs)
    # The mounts are fake: never ask the host whether its own / is read-only. Where / is read-only and /home is
    # not (macOS), the scrub would go through /home instead of /.
    monkeypatch.setattr(statbtrfs, "is_read_only", lambda mount: False)
    starts = []
    monkeypatch.setattr(statbtrfs, "start_scrub", lambda mount: starts.append(mount) or ("started", ""))
    clock = {"now": 1_000_000.0}
    monkeypatch.setattr(statbtrfs.time, "time", lambda: clock["now"])
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: clock["now"])
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda s: clock.__setitem__("now", clock["now"] + s))
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None, **k: "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "-s", "--scrub_command_lockout", "0", "-i", "1"])
    statbtrfs.main()
    assert starts == ["/", "/mnt/pool"]


def test_main_polls_every_filesystem_in_one_batch(monkeypatch):
    cm = install_command_map(monkeypatch, _subvol_status_map(monkeypatch), statbtrfs)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None, **k: "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    statbtrfs.main()
    assert [c[0] for c in cm.calls] == ["cmds"]  # discovery runs none
    poll = cm.calls[0][1]
    assert sorted(c[:3] for c in poll) == sorted(
        [["btrfs", "filesystem", "show"], ["btrfs", "device", "stats"], ["btrfs", "scrub", "status"]] * 2
    )


def test_main_exclude_recent_checks_all_filesystems_in_one_batch(monkeypatch):
    cm = install_command_map(monkeypatch, _subvol_status_map(monkeypatch), statbtrfs)
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, header=None, **k: "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "-d", "7"])
    statbtrfs.main()
    assert all(c[0] == "cmds" for c in cm.calls)
    status_only = [c[1] for c in cm.calls if all(cmd[:3] == ["btrfs", "scrub", "status"] for cmd in c[1])]
    assert [sorted(cmd[3] for cmd in batch) for batch in status_only] == [["/", "/mnt/pool"]]


def test_main_version(monkeypatch):
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "-V"])
    with pytest.raises(SystemExit) as ei:
        statbtrfs.main()
    assert ei.value.code == 0


def test_main_exclude_recent_prints_skip(monkeypatch, capsys):
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024")
    monkeypatch.setattr(statbtrfs.time, "time", lambda: scrub_epoch + 24 * 3600)

    install_mounts(monkeypatch, statbtrfs, MOUNT_LINES_SINGLE)
    mapping = {  # -d still checks a skipped filesystem, so it must read healthy
        ("btrfs", "filesystem", "show", "/mnt/a"): list(SHOW_SINGLE),
        ("btrfs", "device", "stats", "/mnt/a"): list(STATS_ZERO),
        ("btrfs", "scrub", "status", "/mnt/a"): list(SCRUB_FINISHED_OK),
    }
    cm = CommandMap(mapping=mapping, default=[])
    install_command_map(monkeypatch, cm, statbtrfs)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "-d", "7"])
    statbtrfs.main()
    out = capsys.readouterr().out
    assert "Skipping mounts scrubbed within the last 7d" in out
    assert "/mnt/a" in out
    assert "nothing to do" in out


_real_btrfs_not_found = getattr(statbtrfs, "btrfs_not_found", None)  # conftest replaces both for the other tests
_real_sbin_path = statbtrfs.SBIN_PATH


def _only_path(monkeypatch, tmp_path, with_btrfs):
    """PATH holds nothing but (optionally) a btrfs that prints nothing, whatever the host has."""
    monkeypatch.setattr(statbtrfs, "btrfs_not_found", _real_btrfs_not_found, raising=False)
    if with_btrfs:
        fake = tmp_path / "btrfs"
        fake.write_text("#!/bin/sh\nexit 0\n")
        fake.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))


def test_main_reports_missing_btrfs_and_exits_with_failure(monkeypatch, capsys, tmp_path):
    # multiCMD's quiet=True hides its own "Command path not found" line for return code 127.
    _only_path(monkeypatch, tmp_path, with_btrfs=False)
    install_mounts(monkeypatch, statbtrfs, MOUNT_LINES_SINGLE)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "btrfs not found on PATH: install btrfs-progs" in out
    assert "Could not fetch" not in out


def test_main_empty_btrfs_output_with_btrfs_present_keeps_the_fetch_note(monkeypatch, capsys, tmp_path):
    _only_path(monkeypatch, tmp_path, with_btrfs=True)
    install_mounts(monkeypatch, statbtrfs, MOUNT_LINES_SINGLE)
    install_command_map(monkeypatch, CommandMap(default=[]), statbtrfs)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "btrfs not found" not in out
    assert "Could not fetch complete info for /mnt/a" in out


def test_btrfs_in_an_sbin_folder_is_found_under_crons_path(monkeypatch, capsys, tmp_path):
    # EL7's btrfs is /usr/sbin/btrfs, and cron's PATH is /usr/bin:/bin: up to 0.54 "btrfs not found on PATH", exit 2, every
    # night. Real commands through the real multiCMD; a btrfs on PATH, where there is one, comes first.
    monkeypatch.setattr(statbtrfs, "btrfs_not_found", _real_btrfs_not_found, raising=False)
    install_mounts(monkeypatch, statbtrfs, MOUNT_LINES_SINGLE)
    reply = tmp_path / "reply"
    reply.mkdir()
    for name, lines in (("show", SHOW_SINGLE), ("stats", STATS_ZERO), ("status", SCRUB_FINISHED_OK)):
        (reply / name).write_text("\n".join(lines) + "\n")
    for folder in ("sbin", "bin"):
        (tmp_path / folder).mkdir()
        btrfs = tmp_path / folder / "btrfs"
        btrfs.write_text(f"#!/bin/sh\necho {folder} >> {tmp_path}/ran\nexec /bin/cat {reply}/$2\n")
        btrfs.chmod(0o755)
    monkeypatch.setattr(statbtrfs, "SBIN_PATH", str(tmp_path / "sbin"), raising=False)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never"])
    for path, runs in ((tmp_path / "empty", "sbin"), (tmp_path / "bin", "bin")):
        monkeypatch.setenv("PATH", str(path))
        (tmp_path / "ran").write_text("")
        code = statbtrfs.main()
        out = capsys.readouterr().out
        assert code == statbtrfs.EXIT_OK and "/dev/sda1" in out, out
        assert set((tmp_path / "ran").read_text().split()) == {runs}
    assert "/usr/sbin" in _real_sbin_path.split(":")


@pytest.mark.parametrize("where, said", [(None, " (no btrfs on PATH or in /usr/sbin: install btrfs-progs)"), ("bin", ""),
                                         ("sbin", "")], ids=["nowhere", "on-path", "in-sbin"])
def test_behind_sudo_a_failed_read_names_a_missing_btrfs(monkeypatch, capsys, tmp_path, where, said):
    # sudo with a NOPASSWD rule for btrfs says "a password is required" where it finds no btrfs; the same words where
    # btrfs is there are a refusal, and nothing is said of btrfs.
    for name in ("bin", "sbin"):
        (tmp_path / name).mkdir()
        if name == where:
            (tmp_path / name / "btrfs").write_text("#!/bin/sh\nexit 0\n")
            (tmp_path / name / "btrfs").chmod(0o755)
    _only_path(monkeypatch, tmp_path / "bin", with_btrfs=False)
    monkeypatch.setattr(statbtrfs, "SBIN_PATH", str(tmp_path / "sbin"), raising=False)
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: None)
    monkeypatch.setattr(statbtrfs, "USE_SUDO", True)
    install_mounts(monkeypatch, statbtrfs, MOUNT_LINES_SINGLE)
    install_command_map(monkeypatch, CommandMap(default=["sudo: a password is required"]), statbtrfs)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    assert (f"Could not fetch complete info for /mnt/a: sudo: a password is required{said}. Skipping..."
            in capsys.readouterr().out.splitlines())


def test_ctrl_c_outside_scrub_and_watch_exits_130_quietly(monkeypatch, capsys):
    # e.g. while `btrfs filesystem show` hangs on a dead mount.
    install_mounts(monkeypatch, statbtrfs, MOUNT_LINES_SINGLE)

    def hang(commands):
        raise KeyboardInterrupt

    monkeypatch.setattr(statbtrfs, "execute_commands", hang)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_INTERRUPTED == 130
    assert "Traceback" not in capsys.readouterr().err


_SCRUB_ONE_MOUNT = """
import sys
sys.path.insert(0, sys.argv.pop(1))
import statbtrfs
statbtrfs.read_mountinfo = lambda: ["40 1 0:40 / /nonexistent/a rw shared:1 - btrfs /dev/sdx rw,space_cache"]
statbtrfs._is_root = lambda: True
sys.exit(statbtrfs.main())
"""


def test_a_parent_that_ignores_sigchld_hides_no_failed_command(tmp_path):
    # It is ignored through exec too, and the kernel then drops a command's exit status: without main()'s first line every
    # btrfs command counts as one that worked, and -s says "Started scrub" of one that btrfs refused.
    (tmp_path / "btrfs").write_text("#!/bin/sh\necho 'ERROR: refused' >&2\nexit 1\n")
    (tmp_path / "btrfs").chmod(0o755)
    env = dict(os.environ, PATH=str(tmp_path) + os.pathsep + os.environ.get("PATH", ""))
    ignore = "import os, signal, sys; signal.signal(signal.SIGCHLD, signal.SIG_IGN); os.execv(sys.argv[1], sys.argv[1:])"
    done = subprocess.run([sys.executable, "-c", ignore, sys.executable, "-c", _SCRUB_ONE_MOUNT,
                           os.path.dirname(os.path.abspath(statbtrfs.__file__)),
                           "-s", "-i", "0", "--scrub-command-lockout", "0", "--color", "never"],
                          env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=120)
    assert "Could not start scrub on /nonexistent/a: ERROR: refused\n" in done.stdout, done.stdout + done.stderr
    assert "Started" not in done.stdout and done.returncode == statbtrfs.EXIT_FAILURE


def test_the_readme_has_the_exit_codes_as_the_help_does():
    with open(statbtrfs.__file__.replace("statbtrfs.py", "README.txt"), encoding="utf-8") as readme:
        assert statbtrfs.build_parser().epilog in " ".join(readme.read().split())
