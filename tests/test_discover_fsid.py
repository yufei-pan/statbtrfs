"""Discovery runs no btrfs command: the mounts of one filesystem share its number in /proc/self/mountinfo (0.56), and its uuid is the
kernel's (0.52; BTRFS_IOC_FS_INFO, the call `btrfs filesystem show <mount>` takes its uuid from). So nothing there can abort or be
refused, also for a mount that does not open for this user."""
import pytest

import statbtrfs
import test_cli  # at collection, so that its copy of the real btrfs_not_found is taken before conftest replaces it
from fakes import (SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_RUNNING, FakeKernel, install_command_map, install_mounts, make_show,
                   make_stats, uuid_for)
from test_filesystems import Replies
from test_second_read import REFUSED, SHOW_ABORT_REAL

MOUNTS = ("/mnt/a", "/mnt/b", "/mnt/c")
SHOW_ONE = make_show(uuid_for(1), "/dev/sda")
SCRUB = ["-s", "-m", "1", "-i", "1", "--scrub-command-lockout", "0"]


def _main(monkeypatch, capsys, tmp_path, argv, shows, scrubs, sudo, closed=()):
    """main() on /mnt/a, /mnt/b and /mnt/c, three mounts of one filesystem, of which those in closed do not open for this user;
    shows and scrubs: {mount: [reply, ...]} in turn. Returns (exit code, table rows, scrubs started, output lines, command
    batches)."""
    FakeKernel({m: uuid_for(1) for m in MOUNTS}, closed=closed).install(monkeypatch, tmp_path)
    install_mounts(monkeypatch, statbtrfs, [f"/dev/sda {m} btrfs rw 0 0" for m in MOUNTS])
    monkeypatch.setattr(statbtrfs, "USE_SUDO", sudo)
    monkeypatch.setattr(statbtrfs, "acquire_root", lambda argv: None)
    monkeypatch.setattr(statbtrfs, "kernel_reading", lambda mount: None)
    mapping = {("btrfs", "filesystem", "show", m): r for m, r in shows.items()}
    mapping.update({("btrfs", "scrub", "status", m): r for m, r in scrubs.items()})
    mapping.update({("btrfs", "device", "stats", m): [make_stats("/dev/sda")] for m in MOUNTS})
    replies = install_command_map(monkeypatch, Replies(mapping), statbtrfs)
    rows, started, clock = [], [], [1_000_000.0]
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda r, header=None, **k: rows.extend(r) or "TABLE")
    monkeypatch.setattr(statbtrfs, "start_scrub", lambda mount: started.append(mount) or ("started", ""))
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds))
    monkeypatch.setattr(statbtrfs.time, "time", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    code = statbtrfs.main()
    return code, rows, started, capsys.readouterr().out.splitlines(), replies.calls


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
@pytest.mark.parametrize("closed", [(), ["/mnt/b"], MOUNTS], ids=["open", "one-closed", "all-closed"])
@pytest.mark.parametrize("show_b", [[], SHOW_ABORT_REAL, REFUSED], ids=["empty", "abort", "refused"])
def test_one_filesystem_has_one_row_and_one_read_whatever_show_says_of_its_other_mounts(monkeypatch, capsys, tmp_path, sudo, closed,
                                                                                     show_b):
    # Up to 0.55 /mnt/b, closed to the user, was asked: where that show was refused, or aborted twice, it had a row of its own.
    shows = {"/mnt/a": [SHOW_ONE], "/mnt/b": [show_b], "/mnt/c": [SHOW_ONE]}
    code, rows, _started, out, calls = _main(monkeypatch, capsys, tmp_path, [], shows, {m: [SCRUB_FINISHED_OK] for m in MOUNTS}, sudo,
                                             closed)
    assert (code, [row[0] for row in rows]) == (statbtrfs.EXIT_OK, ["/mnt/a, /mnt/b, /mnt/c"]), out
    # The run's only commands are the poll's three, of the filesystem's first mount.
    assert [[c[-1] for c in commands] for _kind, commands in calls] == [["/mnt/a"] * 3]


@pytest.mark.parametrize("sudo", [False, True], ids=["root", "sudo"])
def test_one_scrub_of_a_filesystem_starts_where_a_mount_of_it_is_closed(monkeypatch, capsys, tmp_path, sudo):
    # -s -m 1: up to 0.55 a second one, through /mnt/b, once the first had ended.
    scrubs = {m: [SCRUB_NEVER, SCRUB_RUNNING, SCRUB_FINISHED_OK] for m in MOUNTS}
    code, _rows, started, out, _calls = _main(monkeypatch, capsys, tmp_path, SCRUB,
                                              {"/mnt/a": [SHOW_ONE], "/mnt/b": [REFUSED], "/mnt/c": [SHOW_ONE]}, scrubs, sudo, ["/mnt/b"])
    assert (code, started) == (statbtrfs.EXIT_OK, ["/mnt/a"]), out
    assert not any("already running" in line for line in out), out


def test_where_sudo_refuses_the_poll_one_note_names_all_mounts_of_the_filesystem(monkeypatch, capsys, tmp_path):
    code, rows, _started, out, _calls = _main(monkeypatch, capsys, tmp_path, [], {m: [REFUSED] for m in MOUNTS},
                                              {m: [REFUSED] for m in MOUNTS}, sudo=True)
    assert (code, rows) == (statbtrfs.EXIT_FAILURE, [])
    assert [line for line in out if "Could not fetch" in line] == [
        "Could not fetch complete info for /mnt/a, /mnt/b, /mnt/c: sudo: a password is required. Skipping..."]


@pytest.mark.parametrize("closed", [False, True], ids=["answered", "closed"])
def test_missing_btrfs_is_named_before_any_command_whether_or_not_the_kernel_answers_for_the_mount(
        monkeypatch, capsys, tmp_path, closed):
    # The kernel answers for /mnt/a, or it does not open for this user: no command runs in either case.
    FakeKernel({"/mnt/a": uuid_for(1)}, closed=["/mnt/a"] if closed else []).install(monkeypatch, tmp_path)
    test_cli._only_path(monkeypatch, tmp_path, with_btrfs=False)
    install_mounts(monkeypatch, statbtrfs, ["/dev/sda1 /mnt/a btrfs rw,relatime 0 0"])
    replies = install_command_map(monkeypatch, Replies({}), statbtrfs)
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "btrfs not found on PATH: install btrfs-progs" in out
    assert "Could not fetch" not in out
    assert replies.calls == []


def test_with_no_btrfs_mount_a_missing_btrfs_is_not_what_is_said(monkeypatch, capsys, tmp_path):
    # As in 0.51: nothing to check comes first.
    test_cli._only_path(monkeypatch, tmp_path, with_btrfs=False)
    install_mounts(monkeypatch, statbtrfs, [])
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs"])
    assert statbtrfs.main() == statbtrfs.EXIT_FAILURE
    out = capsys.readouterr().out
    assert "No Btrfs mounts found." in out and "btrfs not found" not in out


def test_kernel_fs_info_gives_the_fsid_as_show_prints_it_and_the_count(monkeypatch, tmp_path):
    FakeKernel({"/mnt/a": "99efa5b1-66cc-461e-a263-aae144e66c0b"}, closed=["/mnt/b"],
               not_btrfs=["/mnt/c"]).install(monkeypatch, tmp_path)
    assert statbtrfs.kernel_fs_info("/mnt/a") == ("99efa5b1-66cc-461e-a263-aae144e66c0b", 1)
    assert statbtrfs.kernel_fs_info("/mnt/b") is None
    assert statbtrfs.kernel_fs_info("/mnt/c") is None
