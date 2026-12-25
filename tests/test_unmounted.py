"""A filesystem unmounted while -w or -s runs. Where its mount point lies on another btrfs (a btrfs root), that one answers
at the same path: 0.54 took its answer for the unmounted one's, healthy, and a queued -s scrubbed it a second time in the
other's name.

/mnt is a btrfs, and /mnt/usb and /mnt/usb2 are mounts of a second one, with corruption errors. The kernel is
fakes.FakeKernel; `btrfs scrub start` and `btrfs scrub status` answer for the filesystem that holds the path at that moment,
as btrfs-progs 6.14 does for a plain folder of a filesystem."""
import pytest

import statbtrfs
from fakes import NO_ERRORS, SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_RUNNING, FakeKernel, install_mounts, uuid_for

OUTER, USB = uuid_for(1), uuid_for(2)
SICK = (0, 0, 0, 40, 0)
execute_commands = statbtrfs.execute_commands


def _run(monkeypatch, capsys, tmp_path, argv, unmounted, counters=SICK, usb=("/mnt/usb",)):
    """main(argv) with unmounted (mount points of the second filesystem) unmounted after 3 s. A scrub runs for 5 s, and under -w
    one of /mnt runs from the start. Returns (code, rows of the last table, [(path, fsid) scrubbed], output lines, every
    command)."""
    kernel = FakeKernel(dict({"/mnt": OUTER}, **{mount: USB for mount in usb}), devices={
        OUTER: {1: ("/dev/sda2", NO_ERRORS)}, USB: {1: ("/dev/sdb1", counters)}})
    install_mounts(monkeypatch, statbtrfs, [f"/dev/sdx {mount} btrfs rw 0 0" for mount in kernel.mounts])
    kernel.install(monkeypatch, tmp_path)
    clock, scrubbed, commands, tables = [1_000_000.0], [], [], []
    ends = {OUTER: clock[0] + 5} if "-w" in argv else {}  # {fsid: when its scrub ends}

    def sleep(seconds):
        clock[0] += seconds
        if clock[0] >= 1_000_003:
            kernel.mounts.update({mount: OUTER for mount in unmounted})

    def start(command):
        fsid = kernel.mounts[command[-1]]
        scrubbed.append((command[-1], fsid))
        ends[fsid] = clock[0] + 5
        return 0, ""

    def answer(batch):
        commands.extend(batch)
        assert all(command[1:3] == ["scrub", "status"] for command in batch), batch
        replies = []
        for command in batch:
            end = ends.get(kernel.mounts[command[-1]])
            lines = SCRUB_NEVER if end is None else SCRUB_RUNNING if end > clock[0] else SCRUB_FINISHED_OK
            replies.append(statbtrfs.Reply(lines))
        return replies

    monkeypatch.setattr(statbtrfs, "execute_commands", answer)
    monkeypatch.setattr(statbtrfs, "run_detached", start)
    monkeypatch.setattr(statbtrfs, "is_read_only", lambda mount: False)
    monkeypatch.setattr(statbtrfs.time, "sleep", sleep)
    monkeypatch.setattr(statbtrfs.time, "time", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(statbtrfs.multiCMD, "pretty_format_table", lambda rows, **k: tables.append(rows) or "TABLE")
    monkeypatch.setattr(statbtrfs.sys, "argv", ["statbtrfs", "--color", "never", *argv])
    code = statbtrfs.main()
    return code, tables[-1], scrubbed, capsys.readouterr().out.splitlines(), commands


SCRUB = ["-s", "-m", "1", "-i", "1", "--scrub-command-lockout", "1"]
GONE = "Could not fetch complete info for /mnt/usb: no longer mounted. Skipping..."


@pytest.mark.parametrize("argv", [["-w", "-i", "1"], SCRUB], ids=["watch", "scrub"])
def test_a_filesystem_still_mounted_is_read_and_scrubbed(monkeypatch, capsys, tmp_path, argv):
    # The control for the two below: its errors are in the table and the exit code.
    code, rows, scrubbed, out, _commands = _run(monkeypatch, capsys, tmp_path, argv, unmounted=())
    assert code == statbtrfs.EXIT_PROBLEMS, out
    assert [(row[0], row[6]) for row in rows] == [("/mnt", "0"), ("/mnt/usb", "40")]
    assert scrubbed == ([] if "-w" in argv else [("/mnt", OUTER), ("/mnt/usb", USB)])


def test_watch_says_that_a_filesystem_is_no_longer_mounted(monkeypatch, capsys, tmp_path):
    code, rows, _scrubbed, out, _commands = _run(monkeypatch, capsys, tmp_path, ["-w", "-i", "1"], ["/mnt/usb"])
    assert code == statbtrfs.EXIT_FAILURE, out
    assert [row[0] for row in rows] == ["/mnt"]
    assert GONE in out


def test_a_queued_scrub_of_a_filesystem_no_longer_mounted_starts_on_no_other(monkeypatch, capsys, tmp_path):
    code, rows, scrubbed, out, _commands = _run(monkeypatch, capsys, tmp_path, SCRUB, ["/mnt/usb"])
    assert scrubbed == [("/mnt", OUTER)], out
    assert code == statbtrfs.EXIT_FAILURE, out
    assert [row[0] for row in rows] == ["/mnt"]
    assert "Could not start scrub on /mnt/usb: no longer mounted" in out
    assert "  /mnt/usb: failed to start: no longer mounted" in out


def test_a_filesystem_with_another_mount_left_is_read_and_scrubbed_through_that_one(monkeypatch, capsys, tmp_path):
    code, rows, scrubbed, out, commands = _run(monkeypatch, capsys, tmp_path, SCRUB, ["/mnt/usb"], usb=("/mnt/usb", "/mnt/usb2"),
                                               counters=NO_ERRORS)
    assert scrubbed == [("/mnt", OUTER), ("/mnt/usb2", USB)], out
    assert code == statbtrfs.EXIT_OK, out
    assert [row[0] for row in rows] == ["/mnt", "/mnt/usb, /mnt/usb2"]
    assert commands[-1][-1] == "/mnt/usb2"


def test_a_mount_the_kernel_cannot_be_asked_about_is_left_to_the_commands():
    # Behind the per-command sudo fallback a sudoers rule can name the filesystem's first mount, closed to the user.
    fs = {"uuid": USB, "mounts": ["/mnt/usb", "/mnt/usb2"]}
    assert statbtrfs.still_mounted(fs) == fs  # conftest: the kernel answers for no mount


def test_no_commands_at_all_is_no_reply():
    # Every filesystem of a poll no longer mounted.
    assert execute_commands([]) == []
