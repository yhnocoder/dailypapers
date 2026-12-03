from datetime import date

import pytest

from arxiv_catalog import harvest, oai
from arxiv_catalog.kaggle import import_snapshot

from .conftest import FIXTURES

TODAY = date(2026, 12, 2)


@pytest.fixture
def imported(store, cfg):
    import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), TODAY)
    return store


@pytest.fixture
def entries(pages):
    return [e for page in pages for e in oai.parse_page(page)[0]]


def test_harvest_writes_only_new_versions_in_scope(imported, cfg, entries):
    outcome = harvest.run(entries, imported, cfg, TODAY)
    assert outcome.status == "ok"
    written = {(r["id"], r["version"]) for r in imported.read("daily/2026-12-02.parquet").to_pylist()}
    assert ("2611.00166", 3) in written
    assert ("2611.00166", 1) not in written and ("2611.00166", 2) not in written
    assert ("2611.37961", 1) in written
    assert not any(i in {"2004.12908", "2604.17934", "2611.99999"} for i, _ in written)
    state = imported.read_state()
    assert state["oai_last_datestamp"] == "2026-12-01"
    assert state["last_run"]["result"] == "ok"


def test_rerun_same_day_adds_nothing(imported, cfg, entries):
    harvest.run(entries, imported, cfg, TODAY)
    before = imported.read("daily/2026-12-02.parquet").num_rows
    outcome = harvest.run(entries, imported, cfg, TODAY)
    assert outcome.records == []
    assert imported.read("daily/2026-12-02.parquet").num_rows == before


def test_second_run_same_day_appends_to_the_daily_file(imported, cfg, entries):
    harvest.run(entries[:3], imported, cfg, TODAY)
    harvest.run(entries, imported, cfg, TODAY)
    rows = imported.read("daily/2026-12-02.parquet").to_pylist()
    keys = [(r["id"], r["version"]) for r in rows]
    assert len(keys) == len(set(keys)) and keys == sorted(keys)
    assert ("2611.37961", 1) in keys


def test_incomplete_oai_writes_nothing(imported, cfg, entries):
    state = imported.read_state()
    state["v1_counts"] = {"2026-11-03": 900, "2026-11-10": 950, "2026-11-17": 1000, "2026-11-24": 980}
    imported.write_state(state)
    outcome = harvest.run(entries, imported, cfg, TODAY)
    assert outcome.status == "incomplete"
    assert outcome.expected == 965
    assert not imported.exists("daily/2026-12-02.parquet")
    after = imported.read_state()
    assert after["oai_last_datestamp"] == state["oai_last_datestamp"]
    assert after["last_run"]["result"] == "incomplete"


def test_dry_run_writes_nothing(imported, cfg, entries):
    before = imported.read_state()
    outcome = harvest.run(entries, imported, cfg, TODAY, dry_run=True)
    assert outcome.records
    assert imported.read_state() == before
    assert imported.dailies() == []


def test_requires_state(store, cfg, entries):
    with pytest.raises(SystemExit):
        harvest.run(entries, store, cfg, TODAY)


def test_force_skips_the_completeness_check(imported, cfg, entries):
    state = imported.read_state()
    state["v1_counts"] = {"2026-11-03": 900, "2026-11-10": 950, "2026-11-17": 1000}
    imported.write_state(state)
    assert harvest.run(entries, imported, cfg, TODAY, force=True).status == "ok"


def test_record_without_title_is_reported_not_written(imported, cfg, pages):
    page = pages[1].replace(b"<title>", b"<title>  ", 1)
    start, end = page.index(b"<title>"), page.index(b"</title>")
    page = page[: start + len(b"<title>")] + page[end:]
    entries = [e for p in (pages[0], page) for e in oai.parse_page(p)[0]]
    outcome = harvest.run(entries, imported, cfg, TODAY)
    assert list(outcome.invalid) == ["2611.37961v1"]
    assert "title" in outcome.invalid["2611.37961v1"]
    keys = {(r["id"], r["version"]) for r in imported.read("daily/2026-12-02.parquet").to_pylist()}
    assert ("2611.37961", 1) not in keys and ("2611.00166", 3) in keys
