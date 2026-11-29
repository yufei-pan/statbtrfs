import statbtrfs
from fakes import STATS_MULTI_DEVICE, STATS_NONZERO, STATS_SECOND_DEVICE_FAILED, STATS_SPACE_PATH, STATS_ZERO


def test_parse_device_stats_zero():
    d, devices = statbtrfs.parse_device_stats(STATS_ZERO)
    assert d["write_io_errs"] == 0
    assert d["read_io_errs"] == 0
    assert d["flush_io_errs"] == 0
    assert d["corruption_errs"] == 0
    assert d["generation_errs"] == 0


def test_parse_device_stats_skips_malformed_and_reads_nonzero():
    d, devices = statbtrfs.parse_device_stats(STATS_NONZERO)
    assert d["read_io_errs"] == 3
    assert d["corruption_errs"] == 12
    assert d["generation_errs"] == 1
    assert "not-a-stat-line" not in d


def test_parse_device_stats_sums_across_devices():
    d, devices = statbtrfs.parse_device_stats(STATS_MULTI_DEVICE)
    assert d == {
        "write_io_errs": 7,
        "read_io_errs": 1,
        "flush_io_errs": 2,
        "corruption_errs": 42,
        "generation_errs": 0,
    }


def test_parse_device_stats_skips_non_numeric_values():
    d, devices = statbtrfs.parse_device_stats([
        "[/dev/sda1].write_io_errs    n/a",
        "[/dev/sdb1].write_io_errs    5",
    ])
    assert d == {"write_io_errs": 5}


def test_parse_device_stats_empty():
    assert statbtrfs.parse_device_stats([]) == ({}, set())


def test_parse_device_stats_counts_the_devices_it_read():
    assert statbtrfs.parse_device_stats(STATS_MULTI_DEVICE)[1] == {"/dev/nvme0n1", "/dev/nvme1n1"}
    assert statbtrfs.parse_device_stats(STATS_SECOND_DEVICE_FAILED)[1] == {"/dev/nvme0n1"}


def test_parse_device_stats_reads_a_device_path_with_a_space():
    # Real btrfs-progs 4.9.1 output: a whitespace split gives three fields, which 0.46 skipped as no counter.
    d, devices = statbtrfs.parse_device_stats(STATS_SPACE_PATH)
    assert d == {"write_io_errs": 0, "read_io_errs": 4, "flush_io_errs": 0, "corruption_errs": 2, "generation_errs": 0}
    assert devices == {"/tmp/sample/dev dir/sample b"}
