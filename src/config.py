"""Application configuration: date computation and constants."""
from datetime import datetime, timedelta

_now = datetime.now()
TODAY = _now.strftime("%Y-%m-%d")
_yesterday = _now - timedelta(days=1)
TARGET_DATES = [
    _yesterday.strftime("%Y-%m-%d"),
    (_yesterday - timedelta(days=20)).strftime("%Y-%m-%d"),
    (_yesterday - timedelta(days=60)).strftime("%Y-%m-%d"),
    (_yesterday - timedelta(days=180)).strftime("%Y-%m-%d"),
]


def filename_date():
    """Convert TARGET_DATES[0] from YYYY-MM-DD to YYMMDD format."""
    dt = datetime.strptime(TARGET_DATES[0], "%Y-%m-%d")
    return dt.strftime("%y%m%d")
