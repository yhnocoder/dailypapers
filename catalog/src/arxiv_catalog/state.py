from datetime import date, datetime
from statistics import median

KEEP_COUNTS = 70
MIN_HISTORY = 3


def new_state(snapshot: date, cutoff: datetime) -> dict:
    return {
        "kaggle_snapshot": snapshot.isoformat(),
        "kaggle_cutoff": cutoff.isoformat(),
        "oai_last_datestamp": cutoff.date().isoformat(),
        "v1_counts": {},
        "last_run": None,
    }


def record_counts(state: dict, counts: dict[date, int]) -> None:
    merged = state["v1_counts"] | {d.isoformat(): n for d, n in counts.items()}
    state["v1_counts"] = dict(sorted(merged.items())[-KEEP_COUNTS:])


def baseline(state: dict, day: date, window: int = 10) -> float | None:
    same_weekday = [
        n
        for d, n in sorted(state["v1_counts"].items())
        if d < day.isoformat() and date.fromisoformat(d).weekday() == day.weekday()
    ][-window:]
    return median(same_weekday) if len(same_weekday) >= MIN_HISTORY else None
