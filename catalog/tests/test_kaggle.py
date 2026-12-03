from datetime import date

import pytest

from arxiv_catalog.kaggle import import_snapshot

from .conftest import FIXTURES


def test_import_filters_by_year_and_category_and_splits_by_month(store, cfg):
    summary = import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), date(2026, 12, 2))
    assert summary["papers"] == 2
    assert summary["records"] == 3
    assert summary["files"] == {"2026-01.parquet": 1, "2026-10.parquet": 1, "2026-11.parquet": 1}
    rows = store.read("2026-11.parquet").to_pylist()
    assert rows[0]["id"] == "2611.00166" and rows[0]["version"] == 2 and rows[0]["title"]
    v1 = store.read("2026-10.parquet").to_pylist()[0]
    assert v1["title"] == rows[0]["title"] and v1["content_version"] == 2
    assert v1["announced"] is None and v1["source"] == "kaggle:2026-11-28"
    state = store.read_state()
    assert state["kaggle_snapshot"] == "2026-11-28"
    assert state["oai_last_datestamp"] == "2026-10-30"
    assert state["v1_counts"] == {"2026-01-13": 1, "2026-11-02": 1}


def test_current_month_goes_to_a_daily_file(store, cfg):
    summary = import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), date(2026, 11, 29))
    assert summary["files"] == {"2026-01.parquet": 1, "2026-10.parquet": 1, "daily/2026-11-29.parquet": 1}


def test_refuses_non_empty_store(store, cfg):
    import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), date(2026, 12, 2))
    with pytest.raises(SystemExit):
        import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), date(2026, 12, 2))
