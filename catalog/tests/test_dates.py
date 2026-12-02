from datetime import UTC, date, datetime

from arxiv_catalog.dates import expected_datestamp

HOLIDAY = frozenset({date(2026, 11, 26)})


def utc(*args):
    return datetime(*args, tzinfo=UTC)


def test_weekday_before_cutoff_appears_next_day():
    assert expected_datestamp(utc(2026, 11, 24, 18, 0), HOLIDAY) == date(2026, 11, 25)


def test_after_cutoff_moves_to_next_batch():
    assert expected_datestamp(utc(2026, 11, 24, 19, 30), HOLIDAY) == date(2026, 11, 26)


def test_friday_batch_appears_monday():
    assert expected_datestamp(utc(2026, 11, 20, 12, 0), HOLIDAY) == date(2026, 11, 23)


def test_weekend_and_holiday_roll_forward():
    assert expected_datestamp(utc(2026, 11, 28, 12, 0), HOLIDAY) == date(2026, 12, 1)
    assert expected_datestamp(utc(2026, 11, 25, 20, 0), HOLIDAY) == date(2026, 11, 30)
