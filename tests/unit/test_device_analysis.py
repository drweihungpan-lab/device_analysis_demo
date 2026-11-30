import pytest

from device_analysis.device_analysis import mean_daily_count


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
