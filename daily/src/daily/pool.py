from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
CUTOFF = time(14, 0)
ANNOUNCE = time(20, 0)

COLUMNS = ["id", "title", "abstract", "comments", "authors", "cats", "latest_version", "first_submitted"]


def is_batch(day: date, no_announce: frozenset[date]) -> bool:
    return day.weekday() < 5 and day not in no_announce


def prev_batch(day: date, no_announce: frozenset[date]) -> date:
    day -= timedelta(days=1)
    while not is_batch(day, no_announce):
        day -= timedelta(days=1)
    return day


def latest_batch(now: datetime, no_announce: frozenset[date]) -> date:
    local = now.astimezone(ET)
    day = local.date()
    if local.time() < ANNOUNCE:
        day -= timedelta(days=1)
    if day.weekday() == 6:
        day -= timedelta(days=2)
    while not is_batch(day, no_announce):
        day -= timedelta(days=1)
    return day


def window(batch: date, no_announce: frozenset[date]) -> tuple[datetime, datetime]:
    start = datetime.combine(prev_batch(batch, no_announce), CUTOFF, ET)
    end = datetime.combine(batch, CUTOFF, ET)
    return start.astimezone(UTC), end.astimezone(UTC)


def fetch(con, batch: date, no_announce: frozenset[date]) -> list[dict]:
    start, end = window(batch, no_announce)
    rel = con.sql(
        f"select {', '.join(COLUMNS)} from papers "
        "where first_submitted >= $start and first_submitted < $end order by id",
        params={"start": start, "end": end},
    )
    rows = [dict(zip(COLUMNS, r, strict=True)) for r in rel.fetchall()]
    for row in rows:
        row["comment"] = row.pop("comments") or ""
        row["first_submitted"] = row["first_submitted"].isoformat()
    return rows
