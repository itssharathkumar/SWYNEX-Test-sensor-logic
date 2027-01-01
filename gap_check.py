"""Added in Task 03: detect whole samples that are missing from a sequence."""
from datetime import datetime, timedelta

INTERVAL = timedelta(hours=1)  # assumption based on the practice data


def parse(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def find_missing(records):
    """Return the timestamps that should exist between records but do not."""
    times = []
    for record in records:
        try:
            times.append(parse(record["timestamp"]))
        except (KeyError, TypeError, ValueError):
            continue
    times.sort()
    missing = []
    for previous, current in zip(times, times[1:]):
        expected = previous + INTERVAL
        while expected < current:
            missing.append(expected.strftime("%Y-%m-%dT%H:%M:%SZ"))
            expected += INTERVAL
    return missing
