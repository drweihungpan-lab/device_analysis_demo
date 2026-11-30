"""Summarize daily device counts per device."""

import pandas as pd

from .logger_config import logger


def mean_daily_count(path):
    """Return the mean daily_count per device_id, read from a CSV file.

    `path` may be a file path or an open file object.
    """
    counts = pd.read_csv(path)
    if "daily_count" not in counts.columns:
        raise ValueError("no daily_count column in the CSV")
    logger.debug("Read %d rows", len(counts))
    return counts.groupby("device_id")["daily_count"].mean().to_dict()
