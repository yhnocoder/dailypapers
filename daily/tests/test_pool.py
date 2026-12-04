from datetime import UTC, date, datetime

from daily.pool import is_batch, latest_batch, prev_batch, window

HOLIDAYS = frozenset({date(2026, 11, 26)})


def test_monday_window_starts_friday_cutoff():
    start, end = window(date(2026, 6, 1), frozenset())
    assert start == datetime(2026, 5, 29, 18, 0, tzinfo=UTC)
    assert end == datetime(2026, 6, 1, 18, 0, tzinfo=UTC)


def test_holiday_is_not_a_batch_and_rolls_into_next():
    assert not is_batch(date(2026, 11, 26), HOLIDAYS)
    assert prev_batch(date(2026, 11, 27), HOLIDAYS) == date(2026, 11, 25)
    start, _ = window(date(2026, 11, 27), HOLIDAYS)
    assert start == datetime(2026, 11, 25, 19, 0, tzinfo=UTC)


def test_latest_batch_after_harvest():
    assert latest_batch(datetime(2026, 12, 8, 4, 30, tzinfo=UTC), frozenset()) == date(2026, 12, 7)
    assert latest_batch(datetime(2026, 12, 7, 4, 30, tzinfo=UTC), frozenset()) == date(2026, 12, 4)
    assert latest_batch(datetime(2026, 12, 5, 4, 30, tzinfo=UTC), frozenset()) == date(2026, 12, 4)
