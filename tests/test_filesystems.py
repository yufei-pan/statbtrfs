import pytest

import statbtrfs
from fakes import CommandMap, FakeKernel, install_mounts, mountinfo_line, reply, uuid_for


def _discover(lines):
    return statbtrfs.discover_filesystems(statbtrfs.parse_mountinfo(lines))


# The numbers are the filesystems': /, /home and /var/log are subvolumes of one.
LINES = [mountinfo_line("/", n=1, parent=0, device="0:30"), mountinfo_line("/mnt/pool", n=40, device="0:31"),
         mountinfo_line("/var/log", n=41, device="0:30"), mountinfo_line("/home", n=42, device="0:30")]


def test_the_mounts_of_one_filesystem_are_told_by_its_number(monkeypatch, tmp_path):
    # Whether or not they open for this user. Up to 0.55 a mount that did not was asked `btrfs filesystem show`, and where sudo
    # refused that, or btrfs aborted twice, it was a filesystem of its own: two rows, and a second scrub of it under -s.
    FakeKernel({"/": uuid_for(1)}, closed=["/home", "/mnt/pool", "/var/log"]).install(monkeypatch, tmp_path)
    monkeypatch.setattr(statbtrfs, "execute_commands", lambda commands: pytest.fail(f"ran {commands}"))
    for lines in (LINES, LINES[::-1]):
        filesystems = _discover(lines)
        assert [(fs["device"], fs["uuid"], fs["hidden"]) for fs in filesystems] == [
            ("0:30", uuid_for(1), False), ("0:31", None, False)]
        assert [sorted(fs["mounts"]) for fs in filesystems] == [["/", "/home", "/var/log"], ["/mnt/pool"]]


def test_a_filesystem_keeps_the_uuid_of_any_mount_that_opens(monkeypatch, tmp_path):
    FakeKernel({"/var/log": uuid_for(1)}, closed=["/", "/home", "/mnt/pool"]).install(monkeypatch, tmp_path)
    assert [fs["uuid"] for fs in _discover(LINES)] == [uuid_for(1), None]


def test_no_mounts_are_no_filesystem():
    assert _discover([]) == []


def test_select_filesystems_matches_any_mountpoint():
    filesystems = [
        {"uuid": uuid_for(1), "mounts": ["/", "/home", "/var/log"]},
        {"uuid": uuid_for(2), "mounts": ["/mnt/pool"]},
    ]
    assert statbtrfs.select_filesystems(filesystems, []) == filesystems
    assert statbtrfs.select_filesystems(filesystems, ["home"]) == filesystems[:1]
    assert statbtrfs.select_filesystems(filesystems, ["pool", "log"]) == filesystems
    assert statbtrfs.select_filesystems(filesystems, ["nothing"]) == []


@pytest.mark.parametrize("patterns, selected", [
    (["/"], ["/"]),  # up to 0.54 each of them: `-s /` scrubbed every pool
    (["/mnt/pool1"], ["/mnt/pool1"]),
    (["/mnt/pool1/"], ["/mnt/pool1"]),  # as completion writes it; up to 0.54 none
    (["/home"], ["/"]),  # another mount of the same filesystem
    (["/mnt/pool10", "old"], ["/mnt/pool10", "/srv/mnt/pool1-old"]),
    # any other is found anywhere in a mount point, as before
    (["pool1"], ["/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
    (["ool1?"], ["/mnt/pool10", "/srv/mnt/pool1-old"]),
    (["/mnt/*"], ["/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
    (["/mnt/pool"], ["/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
    (["/srv/mnt/pool1"], ["/srv/mnt/pool1-old"]),  # not mounted: the beginning of a neighbour's name
    (["/srv/mnt/pool1/"], []),  # with the slash it is not
    (["*"], ["/", "/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
    ([""], ["/", "/mnt/pool1", "/mnt/pool10", "/srv/mnt/pool1-old"]),
], ids=" ".join)
def test_a_pattern_that_is_a_mount_point_selects_its_filesystem_alone(patterns, selected):
    filesystems = [{"uuid": None, "mounts": mounts} for mounts in
                   (["/", "/home"], ["/mnt/pool1"], ["/mnt/pool10"], ["/srv/mnt/pool1-old"])]
    assert [fs["mounts"][0] for fs in statbtrfs.select_filesystems(filesystems, patterns)] == selected


def test_a_root_that_is_not_btrfs_is_a_part_of_every_name():
    filesystems = [{"uuid": None, "mounts": [mount]} for mount in ("/mnt/pool1", "/mnt/pool2")]
    assert statbtrfs.select_filesystems(filesystems, ["/"]) == filesystems  # as before


class Replies(CommandMap):
    """CommandMap whose mapping gives each command its replies in turn (the last repeats); the default for any other."""

    def __init__(self, mapping, default=None):
        super().__init__({command: list(replies) for command, replies in mapping.items()}, default)
        self.asked = {}

    def _lookup(self, command):
        key = self._norm(command)
        if key not in self.mapping:
            return reply(self.default)
        n = self.asked[key] = self.asked.get(key, 0) + 1
        replies = self.mapping[key]
        return reply(replies[min(n, len(replies)) - 1])

