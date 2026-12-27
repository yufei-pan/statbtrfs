"""A filesystem unmounted while -w or -s runs. Where its mount point lies on another btrfs (a btrfs root), that one answers
at the same path: 0.54 took its answer for the unmounted one's, healthy, and a queued -s scrubbed it a second time in the
other's name.

/mnt is a btrfs, and /mnt/usb and /mnt/usb2 are mounts of a second one, with corruption errors. The kernel is
fakes.FakeKernel; `btrfs scrub start` and `btrfs scrub status` answer for the filesystem that holds the path at that moment,
as btrfs-progs 6.14 does for a plain folder of a filesystem."""
import pytest

import statbtrfs
from fakes import (NO_ERRORS, SCRUB_ABORTED, SCRUB_FINISHED_OK, SCRUB_NEVER, SCRUB_RUNNING, FakeKernel, install_mountinfo,
                   mountinfo_line, uuid_for)

OUTER, USB = uuid_for(1), uuid_for(2)
SICK = (0, 0, 0, 40, 0)
execute_commands = statbtrfs.execute_commands
# What answers at a mount point of the second filesystem once it is unmounted.
LEFT = ["on-a-btrfs-root", "on-an-xfs-root", "another-btrfs-mounted-there", "another-btrfs-mounted-over-it"]


def _run(monkeypatch, capsys, tmp_path, argv, unmounted, usb=("/mnt/usb",), left=LEFT[0], aborted=()):
    """main(argv) with unmounted (mount points of the second filesystem) unmounted after 3 s. A scrub runs for 5 s, and under -w
    one of /mnt runs from the start; the last one of a filesystem in aborted was cancelled. Returns (code, rows of the last
    table, [(path, fsid) scrubbed], output lines, every command)."""
    kernel = FakeKernel(dict({"/mnt": OUTER}, **{mount: USB for mount in usb}), devices={
        OUTER: {1: ("/dev/sda2", NO_ERRORS)}, USB: {1: ("/dev/sdb1", SICK)}})
    number = {OUTER: "0:50", USB: "0:51"}
    listed = {mount: [mountinfo_line(mount, n=n, device=number[fsid], parent=1 if mount == "/mnt" else 60)]
              for n, (mount, fsid) in enumerate(kernel.mounts.items(), 60)}
    monkeypatch.setattr(statbtrfs, "read_mountinfo", lambda: [line for lines in listed.values() for line in lines])
    kernel.install(monkeypatch, tmp_path)
    # the other filesystem has a device missing, so that nothing of it can be taken for the second one's
    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: (
        int(mount in usb and kernel.mounts.get(mount) != USB), [], True))
    clock, scrubbed, commands, tables = [1_000_000.0], [], [], []
    ends = {OUTER: clock[0] + 5} if "-w" in argv else {}  # {fsid: when its scrub ends}

    def sleep(seconds):
        clock[0] += seconds
        if clock[0] >= 1_000_003:
            for mount in unmounted:
                if left == "another-btrfs-mounted-over-it":
                    listed[mount] = listed[mount][:1] + [mountinfo_line(mount, n=70, parent=listed[mount][0].split()[0])]
                elif left != "another-btrfs-mounted-there":  # (that one got the number that was free again)
                    listed.pop(mount, None)
                if left == "on-an-xfs-root":
                    kernel.mounts.pop(mount, None)
                    kernel.not_btrfs.add(mount)
                else:
                    kernel.mounts[mount] = OUTER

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
            fsid = kernel.mounts[command[-1]]
            end = ends.get(fsid)
            lines = SCRUB_ABORTED if fsid in aborted else SCRUB_NEVER if end is None else SCRUB_RUNNING if end > clock[0] else SCRUB_FINISHED_OK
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
GONE = "Could not fetch complete info for /mnt/usb: no longer mounted, or hidden by another mount. Skipping..."


@pytest.mark.parametrize("argv", [["-w", "-i", "1"], SCRUB], ids=["watch", "scrub"])
def test_a_filesystem_still_mounted_is_read_and_scrubbed(monkeypatch, capsys, tmp_path, argv):
    # The control for the two below: its errors are in the table and the exit code.
    code, rows, scrubbed, out, _commands = _run(monkeypatch, capsys, tmp_path, argv, unmounted=())
    assert code == statbtrfs.EXIT_PROBLEMS, out
    assert [(row[0], row[6]) for row in rows] == [("/mnt", "0"), ("/mnt/usb", "40")]
    assert scrubbed == ([] if "-w" in argv else [("/mnt", OUTER), ("/mnt/usb", USB)])


@pytest.mark.parametrize("left", LEFT)
def test_watch_says_that_a_filesystem_is_no_longer_mounted(monkeypatch, capsys, tmp_path, left):
    code, rows, _scrubbed, out, _commands = _run(monkeypatch, capsys, tmp_path, ["-w", "-i", "1"], ["/mnt/usb"], left=left)
    assert code == statbtrfs.EXIT_FAILURE, out
    assert [row[0] for row in rows] == ["/mnt"]
    assert GONE in out


@pytest.mark.parametrize("left", LEFT)
def test_a_queued_scrub_of_a_filesystem_no_longer_mounted_starts_on_no_other(monkeypatch, capsys, tmp_path, left):
    code, rows, scrubbed, out, _commands = _run(monkeypatch, capsys, tmp_path, SCRUB, ["/mnt/usb"], left=left)
    assert scrubbed == [("/mnt", OUTER)], out
    assert code == statbtrfs.EXIT_FAILURE, out
    assert [row[0] for row in rows] == ["/mnt"]
    assert "Could not start scrub on /mnt/usb: no longer mounted, or hidden by another mount" in out
    assert "  /mnt/usb: failed to start: no longer mounted, or hidden by another mount" in out


@pytest.mark.parametrize("left", LEFT)
def test_a_filesystem_with_another_mount_left_is_read_and_scrubbed_through_that_one(monkeypatch, capsys, tmp_path, left):
    # Its devices, its errors and its scrub: its own, all through the mount that is left.
    code, rows, scrubbed, out, commands = _run(monkeypatch, capsys, tmp_path, SCRUB, ["/mnt/usb"],
                                               usb=("/mnt/usb", "/mnt/usb2"), left=left)
    assert scrubbed == [("/mnt", OUTER), ("/mnt/usb2", USB)], out
    assert code == statbtrfs.EXIT_PROBLEMS, out
    assert [(row[0], row[1], row[6]) for row in rows] == [
        ("/mnt", "/dev/sda2", "0"), ("/mnt/usb, /mnt/usb2", "/dev/sdb1", "40")]
    assert commands[-1][-1] == "/mnt/usb2"


@pytest.mark.parametrize("left", LEFT)
def test_the_advice_to_resume_a_scrub_names_a_mount_that_is_still_there(monkeypatch, capsys, tmp_path, left):
    # Up to 0.55 it named /mnt/usb to the end: a command that fails, or, on a btrfs root, one about the scrub of that.
    _code, _rows, _scrubbed, out, _commands = _run(monkeypatch, capsys, tmp_path, ["-w", "-i", "1"], ["/mnt/usb"],
                                                  usb=("/mnt/usb", "/mnt/usb2"), left=left, aborted=[USB])
    advice = [line for line in out if "did not complete: continue it with" in line]
    assert advice[0].endswith(" `btrfs scrub resume /mnt/usb`.")
    assert advice[-1].endswith(" `btrfs scrub resume /mnt/usb2`."), out


@pytest.mark.parametrize("usb, held", [
    ([mountinfo_line("/mnt/usb", n=61, device="0:51")], ["/mnt/usb", "/mnt/usb2"]),
    ([mountinfo_line("/mnt/usb", n=61, device="0:52")], ["/mnt/usb2"]),
    ([mountinfo_line("/mnt/usb", n=61, device="0:51"), mountinfo_line("/mnt/usb", n=63, parent=61, fstype="xfs")], ["/mnt/usb2"]),
], ids=["the-same", "another", "covered"])
@pytest.mark.parametrize("uuid", [USB, None])
def test_a_mount_the_kernel_cannot_be_asked_about_is_told_by_its_number(monkeypatch, usb, held, uuid):
    # Behind the per-command sudo fallback a sudoers rule can name the filesystem's first mount, closed to the user (conftest: the
    # kernel answers for no mount). Up to 0.55 any btrfs mounted there by then was taken for it.
    fs = {"uuid": uuid, "device": "0:51", "mounts": ["/mnt/usb", "/mnt/usb2"]}
    install_mountinfo(monkeypatch, statbtrfs, usb + [mountinfo_line("/mnt/usb2", n=62, device="0:51")])
    assert statbtrfs.still_mounted(fs, statbtrfs.find_btrfs_mounts())["mounts"] == held


def test_no_commands_at_all_is_no_reply():
    # Every filesystem of a poll no longer mounted.
    assert execute_commands([]) == []
