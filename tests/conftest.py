import os
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def _assume_root(monkeypatch):
    """main() would otherwise re-exec the test run under sudo on a non-root machine."""
    import statbtrfs

    monkeypatch.setattr(statbtrfs, "_is_root", lambda: True, raising=False)


@pytest.fixture(autouse=True)
def _environment_restored(monkeypatch):
    """main() adds the sbin folders to PATH, and acquire_root() run as root (every main() under _assume_root) sets
    LIBC_FATAL_STDERR_, in this process's environment: put both back as they were after each test. The folders added are
    none that this machine has, so that its own btrfs is never found through them."""
    import statbtrfs

    monkeypatch.setattr(statbtrfs, "SBIN_PATH", "/nonexistent/sbin", raising=False)
    monkeypatch.delenv("COLUMNS", raising=False)  # it cuts a table in a pipe, and pytest-xdist sets it for its workers
    saved = {name: os.environ.get(name) for name in ("LIBC_FATAL_STDERR_", "PATH")}
    yield
    for name, value in saved.items():
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value


@pytest.fixture(autouse=True)
def _assume_btrfs_installed(monkeypatch):
    """Tests fake the btrfs output; an empty fake must not make main() probe for a real btrfs
    (GitHub's runners may not have btrfs-progs)."""
    import statbtrfs

    monkeypatch.setattr(statbtrfs, "btrfs_not_found", lambda: False, raising=False)


@pytest.fixture(autouse=True)
def _mounts_are_read_write(monkeypatch):
    """-s asks statvfs() whether a mount is read-only: /mnt/... paths of the tests are fake and read-write unless a
    test says otherwise, never what the real /mnt/a happens to be."""
    import types

    import statbtrfs

    real = statbtrfs.os.statvfs

    def statvfs(path):
        if str(path).startswith("/mnt/"):
            return types.SimpleNamespace(f_flag=0)
        return real(path)

    monkeypatch.setattr(statbtrfs.os, "statvfs", statvfs)


@pytest.fixture(autouse=True)
def _no_mount_is_forced_read_only(monkeypatch):
    """Read /proc/self/mountinfo as listing no btrfs, never what the test host happens to have mounted."""
    import statbtrfs

    monkeypatch.setattr(statbtrfs, "read_mountinfo", lambda path=None: [], raising=False)


@pytest.fixture(autouse=True)
def _kernel_devices_unknown(monkeypatch):
    """The kernel's count and list of a filesystem's devices can't be read, never what the test host has mounted."""
    import statbtrfs

    monkeypatch.setattr(statbtrfs, "kernel_devices", lambda mount: None, raising=False)
    # Nor its fsid: discovery then asks `btrfs filesystem show`, which the tests fake.
    monkeypatch.setattr(statbtrfs, "kernel_fs_info", lambda mount: None, raising=False)
    # Nor its devices and counters: a read then runs `btrfs filesystem show` and `btrfs device stats`, which the tests
    # fake (fakes.FakeKernel answers the kernel's calls where a test asks for them).
    monkeypatch.setattr(statbtrfs, "kernel_reading", lambda mount: None, raising=False)


@pytest.fixture(autouse=True)
def _never_start_real_scrubs(monkeypatch):
    """-s tests must fake start_scrub(); never let one reach a real `btrfs scrub start`."""
    import statbtrfs

    real = getattr(statbtrfs, "run_detached", None)
    if real is None:
        return

    def guarded(command):
        if "btrfs" in command:
            pytest.fail(f"test tried to run {command}: fake statbtrfs.start_scrub")
        return real(command)

    monkeypatch.setattr(statbtrfs, "run_detached", guarded)


@pytest.fixture(autouse=True)
def _restore_colors():
    """main() switches colours off when stdout is not a terminal (as under pytest)."""
    import statbtrfs

    saved = (statbtrfs.RED, statbtrfs.GREEN, statbtrfs.YELLOW, statbtrfs.RESET)
    yield
    statbtrfs.RED, statbtrfs.GREEN, statbtrfs.YELLOW, statbtrfs.RESET = saved


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "live: soft smoke against real host btrfs (status only)",
    )


def skip_unless_live_btrfs():
    if sys.platform != "linux":
        pytest.skip("Linux only")
    if not shutil.which("btrfs"):
        pytest.skip("btrfs binary required")
    if os.geteuid() != 0:
        pytest.skip("live btrfs queries need root (run pytest -m live as root)")
    import statbtrfs

    if not statbtrfs.find_btrfs_mounts():
        pytest.skip("no btrfs mounts")
