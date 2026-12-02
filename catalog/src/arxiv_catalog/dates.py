from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
CUTOFF = time(14, 0)


def month_of(day: date) -> str:
    return day.strftime("%Y-%m")


def previous_month(month: str) -> str:
    first = date.fromisoformat(f"{month}-01")
    return month_of(first - timedelta(days=1))


def expected_datestamp(submitted: datetime, no_announce: frozenset[date]) -> date:
    local = submitted.astimezone(ET)
    batch = local.date() + timedelta(days=local.time() >= CUTOFF)
    while batch.weekday() >= 5 or batch in no_announce:
        batch += timedelta(days=1)
    return batch + timedelta(days=3 if batch.weekday() == 4 else 1)
