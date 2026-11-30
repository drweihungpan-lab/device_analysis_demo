import pytest

from device_analysis.device_analysis import (
    format_summaries,
    format_table,
    mean_daily_count,
    read_counts,
    summarize_devices,
)


def write_counts(path, counts):
    """Write one device "A" with the given daily counts to a CSV."""
    rows = [f"A,2025-01-{day:02d},{count}" for day, count in enumerate(counts, start=1)]
    path.write_text(
        "device_id,date,daily_count\n" + "\n".join(rows) + "\n", encoding="utf-8"
    )
    return path


def test_mean_daily_count_per_device(tmp_path):
    path = tmp_path / "counts.csv"
    path.write_text(
        "device_id,date,daily_count\n"
        "A,2025-01-01,1\n"
        "A,2025-01-02,2\n"
        "B,2025-01-01,10\n",
        encoding="utf-8",
    )
    assert mean_daily_count(path) == {
        "A": pytest.approx(1.5),
        "B": pytest.approx(10),
    }


@pytest.mark.parametrize(
    "counts, expected",
    [
        ([1, 2], 1.5),
        ([10], 10),
        ([0, 0, 3], 1),
    ],
)
def test_mean_of_one_device(tmp_path, counts, expected):
    path = write_counts(tmp_path / "counts.csv", counts)
    assert mean_daily_count(path)["A"] == pytest.approx(expected)


def test_missing_daily_count_column_is_rejected(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("device_id,date\nA,2025-01-01\n", encoding="utf-8")
    with pytest.raises(ValueError, match="daily_count"):
        mean_daily_count(bad)


def test_read_counts_groups_counts_per_device_in_file_order(tmp_path):
    path = tmp_path / "counts.csv"
    path.write_text(
        "device_id,date,daily_count\n"
        "B,2025-01-01,5\n"
        "A,2025-01-01,1\n"
        "B,2025-01-02,0\n",
        encoding="utf-8",
    )
    assert read_counts(path) == {"B": [5, 0], "A": [1]}


def test_read_counts_rejects_missing_columns(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("device_id,date\nA,2025-01-01\n", encoding="utf-8")
    with pytest.raises(ValueError, match="daily_count"):
        read_counts(bad)


def test_summarize_devices_counts_nonzero_days_and_includes_zeros_in_stats():
    summaries = summarize_devices({"B": [0, 4, 8], "A": [2, 0, 0, 6]})
    assert summaries == [
        {"device": "A", "nonzero_days": 2, "median_cycle": 1.0, "mean_cycle": 2.0},
        {"device": "B", "nonzero_days": 2, "median_cycle": 4.0, "mean_cycle": 4.0},
    ]


def test_summarize_devices_skips_devices_without_counts():
    assert summarize_devices({"A": []}) == []


SUMMARIES = [
    {"device": "A", "nonzero_days": 2, "median_cycle": 1.0, "mean_cycle": 2.0},
    {"device": "DEV-B", "nonzero_days": 12, "median_cycle": 150.5, "mean_cycle": 3.25},
]


def test_format_summaries_writes_tab_separated_lines():
    assert format_summaries(SUMMARIES) == (
        "device\tnonzero_days\tmedian_cycle\tmean_cycle\n"
        "A\t2\t1.00\t2.00\n"
        "DEV-B\t12\t150.50\t3.25\n"
    )


def test_format_summaries_without_devices_is_only_the_header():
    assert format_summaries([]) == "device\tnonzero_days\tmedian_cycle\tmean_cycle\n"


def test_format_table_aligns_columns():
    assert format_table(SUMMARIES).split("\n") == [
        "device  nonzero_days  median_cycle  mean_cycle",
        "------  ------------  ------------  ----------",
        "A                  2          1.00        2.00",
        "DEV-B             12        150.50        3.25",
    ]
