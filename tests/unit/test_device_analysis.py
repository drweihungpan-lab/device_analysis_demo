import io
import re

import pytest

from device_analysis.device_analysis import (
    format_csv,
    format_summaries,
    format_table,
    mean_daily_count,
    read_counts,
    summarize_devices,
)


def csv_input(*rows, header="device_id,date,daily_count"):
    """Return an in-memory CSV stream with the header and the given rows."""
    return io.StringIO("\n".join([header, *rows]) + "\n")


# --- mean_daily_count -------------------------------------------------------


@pytest.mark.parametrize(
    "rows, expected",
    [
        # two days
        (["A,2025-01-01,1", "A,2025-01-02,2"], {"A": 1.5}),
        # one day
        (["A,2025-01-01,10"], {"A": 10}),
        # zeros count toward mean
        (["A,2025-01-01,0", "A,2025-01-02,0", "A,2025-01-03,3"], {"A": 1}),
        # two devices
        (["A,2025-01-01,1", "A,2025-01-02,2", "B,2025-01-01,10"], {"A": 1.5, "B": 10}),
        # interleaved rows
        (["B,2025-01-01,4", "A,2025-01-01,6", "B,2025-01-02,8"], {"A": 6, "B": 6}),
        # non terminating mean
        (["A,2025-01-01,1", "A,2025-01-02,2", "A,2025-01-03,2"], {"A": 5 / 3}),
    ],
)
def test_mean_daily_count(rows, expected):
    result = mean_daily_count(csv_input(*rows))
    assert result == {device: pytest.approx(mean) for device, mean in expected.items()}


def test_mean_daily_count_rejects_missing_daily_count_column():
    with pytest.raises(ValueError, match="daily_count"):
        mean_daily_count(csv_input("A,2025-01-01", header="device_id,date"))


# --- read_counts ------------------------------------------------------------


@pytest.mark.parametrize(
    "rows, expected",
    [
        # header only
        ([], {}),
        # one row
        (["A,2025-01-01,7"], {"A": [7]}),
        # keeps file order
        (["A,2025-01-01,3", "A,2025-01-02,1", "A,2025-01-03,2"], {"A": [3, 1, 2]}),
        # groups interleaved devices
        (
            ["B,2025-01-01,5", "A,2025-01-01,1", "B,2025-01-02,0"],
            {"B": [5, 0], "A": [1]},
        ),
        # keeps zeros
        (["A,2025-01-01,0", "A,2025-01-02,0"], {"A": [0, 0]}),
        # real device names
        (
            ["DEV-A,2025-01-01,170", "DEV-B,2025-01-01,200"],
            {"DEV-A": [170], "DEV-B": [200]},
        ),
        # same date twice is added together into one day
        (["A,2025-01-01,10", "A,2025-01-01,20", "A,2025-01-02,30"], {"A": [30, 30]}),
        # same date on different devices is not combined
        (["A,2025-01-01,10", "B,2025-01-01,20"], {"A": [10], "B": [20]}),
    ],
)
def test_read_counts(rows, expected):
    assert read_counts(csv_input(*rows)) == expected


def test_read_counts_ignores_extra_columns():
    stream = csv_input("A,x,2025-01-01,4", header="device_id,site,date,daily_count")
    assert read_counts(stream) == {"A": [4]}


@pytest.mark.parametrize(
    "header, row, missing",
    [
        # no count
        ("device_id,date", "A,2025-01-01", "daily_count"),
        # no device
        ("date,daily_count", "2025-01-01,4", "device_id"),
        # neither
        ("date", "2025-01-01", "device_id, daily_count"),
        # no date
        ("device_id,daily_count", "A,4", "date"),
    ],
)
def test_read_counts_rejects_missing_columns(header, row, missing):
    with pytest.raises(ValueError, match=f"missing column\\(s\\): {missing}"):
        read_counts(csv_input(row, header=header))


# --- summarize_devices ------------------------------------------------------


@pytest.mark.parametrize(
    "values, nonzero_days, median, mean",
    [
        # one day
        ([7], 1, 7.0, 7.0),
        # odd count
        ([1, 2, 3], 3, 2.0, 2.0),
        # even count median averages
        ([1, 2, 3, 10], 4, 2.5, 4.0),
        # zeros in median and mean
        ([2, 0, 0, 6], 2, 1.0, 2.0),
        # all zeros
        ([0, 0, 0], 0, 0.0, 0.0),
        # constant
        ([5, 5, 5, 5], 4, 5.0, 5.0),
        # fractional result
        ([1, 2], 2, 1.5, 1.5),
        # unsorted input
        ([3, 1, 2], 3, 2.0, 2.0),
    ],
)
def test_summarize_one_device(values, nonzero_days, median, mean):
    assert summarize_devices({"A": values}) == [
        {
            "device": "A",
            "nonzero_days": nonzero_days,
            "median_cycle": median,
            "mean_cycle": mean,
        }
    ]


@pytest.mark.parametrize(
    "values, bad_value",
    [
        # a word
        (["a"], "a"),
        # number written as text
        (["1", "2"], "1"),
        # missing value
        ([1, None, 3], None),
        # text mixed with numbers
        ([1, "x"], "x"),
        # True/False are not counts
        ([True, False], True),
        # a list inside the list
        ([1, [2]], [2]),
    ],
)
def test_summarize_one_device_rejects_non_numeric_values(values, bad_value):
    with pytest.raises(TypeError, match=f"device A.*{re.escape(repr(bad_value))}"):
        summarize_devices({"A": values})


@pytest.mark.parametrize(
    "rows, expected_nonzero_days",
    [
        # every date different, all non-zero
        (["A,2025-01-01,10", "A,2025-01-02,20", "A,2025-01-03,30"], 3),
        # zero days are not counted
        (["A,2025-01-01,10", "A,2025-01-02,0", "A,2025-01-03,30"], 2),
        # all zero
        (["A,2025-01-01,0", "A,2025-01-02,0"], 0),
        # same date twice: still one day
        (["A,2025-01-01,10", "A,2025-01-01,20", "A,2025-01-02,30"], 2),
        # same date three times: still one day
        (["A,2025-01-01,5", "A,2025-01-01,5", "A,2025-01-01,5"], 1),
        # repeated date next to a zero day
        (["A,2025-01-01,10", "A,2025-01-01,10", "A,2025-01-02,0"], 1),
    ],
)
def test_nonzero_days_counts_each_date_once(rows, expected_nonzero_days):
    [result] = summarize_devices(read_counts(csv_input(*rows)))
    assert result["nonzero_days"] == expected_nonzero_days


def test_summarize_one_device_accepts_decimal_values():
    [result] = summarize_devices({"A": [1.5, 2]})
    assert result["mean_cycle"] == 1.75


@pytest.mark.parametrize(
    "counts, expected_order",
    [
        # no devices
        ({}, []),
        # sorted by name
        ({"B": [1], "A": [2]}, ["A", "B"]),
        # skips empty device
        ({"A": [], "B": [5]}, ["B"]),
        # only empty device
        ({"A": []}, []),
        # three devices
        ({"DEV-C": [1], "DEV-A": [1], "DEV-B": [1]}, ["DEV-A", "DEV-B", "DEV-C"]),
    ],
)
def test_summarize_devices_order_and_skipping(counts, expected_order):
    assert [s["device"] for s in summarize_devices(counts)] == expected_order


def test_summarize_devices_returns_floats():
    [summary] = summarize_devices({"A": [2, 4]})
    assert isinstance(summary["median_cycle"], float)
    assert isinstance(summary["mean_cycle"], float)


# --- formatters -------------------------------------------------------------


def summary(device, nonzero_days, median, mean):
    return {
        "device": device,
        "nonzero_days": nonzero_days,
        "median_cycle": median,
        "mean_cycle": mean,
    }


SUMMARIES = [summary("A", 2, 1.0, 2.0), summary("DEV-B", 12, 150.5, 3.25)]


@pytest.mark.parametrize(
    "summaries, expected_rows",
    [
        # no devices
        ([], []),
        # one device
        ([summary("A", 2, 1.0, 2.0)], ["A,2.00,1.00,2"]),
        # two devices
        (SUMMARIES, ["A,2.00,1.00,2", "DEV-B,3.25,150.50,12"]),
        # rounds to 2dp
        ([summary("A", 3, 2 / 3, 3.14159)], ["A,3.14,0.67,3"]),
        # all zero
        ([summary("A", 0, 0.0, 0.0)], ["A,0.00,0.00,0"]),
        # large values
        ([summary("A", 365, 1234.5, 999.999)], ["A,1000.00,1234.50,365"]),
    ],
)
def test_format_csv(summaries, expected_rows):
    lines = ["device,mean,median,nonzero_days", *expected_rows]
    assert format_csv(summaries) == "\n".join(lines) + "\n"


@pytest.mark.parametrize(
    "summaries, expected_rows",
    [
        # no devices
        ([], []),
        # two
        (SUMMARIES, ["A\t2\t1.00\t2.00", "DEV-B\t12\t150.50\t3.25"]),
        # rounds
        ([summary("A", 3, 2 / 3, 3.14159)], ["A\t3\t0.67\t3.14"]),
    ],
)
def test_format_summaries(summaries, expected_rows):
    lines = ["device\tnonzero_days\tmedian_cycle\tmean_cycle", *expected_rows]
    assert format_summaries(summaries) == "\n".join(lines) + "\n"


def test_format_table_aligns_columns():
    assert format_table(SUMMARIES).split("\n") == [
        "device  nonzero_days  median_cycle  mean_cycle",
        "------  ------------  ------------  ----------",
        "A                  2          1.00        2.00",
        "DEV-B             12        150.50        3.25",
    ]


def test_format_table_without_devices_is_header_and_separator():
    assert format_table([]).split("\n") == [
        "device  nonzero_days  median_cycle  mean_cycle",
        "------  ------------  ------------  ----------",
    ]
