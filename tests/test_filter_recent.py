import pytest

import statbtrfs
from fakes import (SCRUB_FAILED_LOCKED_WARNING, SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_OLD_FINISHED_OK, SCRUB_OLD_INTERRUPTED,
                   SCRUB_OLD_RUNNING, SCRUB_RESUMED, SCRUB_RUNNING, reply)


def _fs(*mounts):
    return {"uuid": None, "mounts": list(mounts)}


def _serve_scrub_status(monkeypatch, responses):
    def fake_execs(commands):
        return [reply(responses[command[-1]]) for command in commands]

    monkeypatch.setattr(statbtrfs, "execute_commands", fake_execs)


def test_filter_recent_days_nonpositive_noop(monkeypatch):
    filesystems = [_fs("/mnt/a"), _fs("/mnt/b")]
    assert statbtrfs.filter_recently_scrubbed(filesystems, 0) == (filesystems, [])
    assert statbtrfs.filter_recently_scrubbed(filesystems, -1) == (filesystems, [])


def test_filter_recent_skips_finished_within_window(monkeypatch):
    # SCRUB_FINISHED_OK time is May 2 2024 — freeze "now" to a few days later
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024")
    monkeypatch.setattr(statbtrfs.time, "time", lambda: scrub_epoch + 2 * 24 * 3600)
    _serve_scrub_status(monkeypatch, {"/mnt/a": SCRUB_FINISHED_OK})
    fs = _fs("/mnt/a", "/mnt/a2")
    assert statbtrfs.filter_recently_scrubbed([fs], 7) == ([], [fs])


def test_filter_recent_keeps_old_finished(monkeypatch):
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024")
    monkeypatch.setattr(statbtrfs.time, "time", lambda: scrub_epoch + 30 * 24 * 3600)
    _serve_scrub_status(monkeypatch, {"/mnt/a": SCRUB_FINISHED_OK})
    fs = _fs("/mnt/a")
    assert statbtrfs.filter_recently_scrubbed([fs], 7) == ([fs], [])


def test_filter_recent_keeps_never_and_running(monkeypatch):
    _serve_scrub_status(monkeypatch, {"/mnt/never": SCRUB_NEVER, "/mnt/run": SCRUB_RUNNING})
    filesystems = [_fs("/mnt/never"), _fs("/mnt/run")]
    assert statbtrfs.filter_recently_scrubbed(filesystems, 7) == (filesystems, [])


def test_filter_recent_reads_old_progs(monkeypatch):
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Sat Nov  7 02:55:51 2026")
    monkeypatch.setattr(statbtrfs.time, "time", lambda: scrub_epoch + 2 * 24 * 3600)
    _serve_scrub_status(monkeypatch, {"/mnt/done": SCRUB_OLD_FINISHED_OK, "/mnt/run": SCRUB_OLD_RUNNING})
    done, run = _fs("/mnt/done"), _fs("/mnt/run")
    assert statbtrfs.filter_recently_scrubbed([done, run], 7) == ([run], [done])


@pytest.mark.parametrize("unclear", [SCRUB_FAILED_LOCKED_WARNING, SCRUB_OLD_INTERRUPTED], ids=["lock", "at-the-end"])
def test_filter_recent_reads_again_where_the_record_does_not_tell(monkeypatch, unclear):
    # Another reader holds btrfs's status file, or the scrub is just ending: up to 0.54 the one read decided, and a filesystem
    # scrubbed the day before was scrubbed again. Only the unclear one is read again.
    monkeypatch.setattr(statbtrfs.time, "time",
                        lambda: statbtrfs.parse_scrub_time_to_epoch("Sat Nov  7 02:55:51 2026") + 24 * 3600)
    waits = []
    monkeypatch.setattr(statbtrfs.time, "sleep", waits.append)
    replies = {"/mnt/a": [SCRUB_OLD_FINISHED_OK], "/mnt/b": [unclear, SCRUB_OLD_FINISHED_OK]}
    asked = []

    def execute_commands(commands):
        asked.append([command[-1] for command in commands])
        return [reply(replies[command[-1]].pop(0)) for command in commands]

    monkeypatch.setattr(statbtrfs, "execute_commands", execute_commands)
    a, b = _fs("/mnt/a"), _fs("/mnt/b")
    assert statbtrfs.filter_recently_scrubbed([a, b], 7) == ([], [a, b])
    assert asked == [["/mnt/a", "/mnt/b"], ["/mnt/b"]]
    assert waits == [statbtrfs.REREAD_SECONDS]


def test_filter_recent_keeps_a_filesystem_whose_record_is_never_read(monkeypatch):
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda seconds: None)
    asked = []
    monkeypatch.setattr(statbtrfs, "execute_commands",
                        lambda commands: asked.append(1) or [reply(SCRUB_FAILED_LOCKED_WARNING) for _ in commands])
    fs = _fs("/mnt/a")
    assert statbtrfs.filter_recently_scrubbed([fs], 7) == ([fs], [])
    assert len(asked) == 1 + statbtrfs.REREAD_COUNT


def test_filter_recent_asks_a_sudo_that_refused_no_second_time(monkeypatch):
    # Each refusal is a line in sudo's log, on Debian a mail, and with sudo 1.9.9 a failed login (as in _unclear).
    monkeypatch.setattr(statbtrfs.time, "sleep", lambda seconds: None)
    asked = []
    monkeypatch.setattr(statbtrfs, "execute_commands",
                        lambda commands: asked.append(1) or [reply(["sudo: a password is required"]) for _ in commands])
    fs = _fs("/mnt/a")
    assert statbtrfs.filter_recently_scrubbed([fs], 7) == ([fs], [])
    assert len(asked) == 1


def test_filter_recent_skips_a_scrub_finished_after_a_resume(monkeypatch):
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024")
    monkeypatch.setattr(statbtrfs.time, "time", lambda: scrub_epoch + 2 * 24 * 3600)
    _serve_scrub_status(monkeypatch, {"/mnt/a": SCRUB_RESUMED})
    fs = _fs("/mnt/a")
    assert statbtrfs.filter_recently_scrubbed([fs], 7) == ([], [fs])


@pytest.mark.parametrize("ahead, skipped", [(10 * 365 * 24 * 3600, False), (25 * 3600, False), (9 * 3600, True)],
                         ids=["years", "over-a-day", "another-time-zone"])
def test_filter_recent_does_not_trust_a_scrub_dated_in_the_future(monkeypatch, ahead, skipped):
    # The clock was years ahead when it ran: up to 0.55 -d skipped that filesystem until then, "nothing to do", exit 0.
    scrub_epoch = statbtrfs.parse_scrub_time_to_epoch("Thu May  2 09:56:55 2024")
    monkeypatch.setattr(statbtrfs.time, "time", lambda: scrub_epoch - ahead)
    _serve_scrub_status(monkeypatch, {"/mnt/a": SCRUB_FINISHED_OK})
    fs = _fs("/mnt/a")
    assert statbtrfs.filter_recently_scrubbed([fs], 7) == (([], [fs]) if skipped else ([fs], []))
