from datetime import date

import pytest

from arxiv_catalog import harvest, oai
from arxiv_catalog.kaggle import import_snapshot
from arxiv_catalog.merge import merge_month, pending_months

from .conftest import FIXTURES


@pytest.fixture
def harvested(store, cfg, pages):
    import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), date(2026, 12, 2))
    entries = [e for page in pages for e in oai.parse_page(page)[0]]
    harvest.run(entries[:3], store, cfg, date(2026, 12, 2))
    harvest.run(entries, store, cfg, date(2026, 12, 3))
    return store


def test_merge_combines_last_month_daily_files(harvested):
    assert pending_months(harvested, date(2027, 1, 1)) == ["2026-12"]
    total = sum(harvested.read(n).num_rows for n in harvested.dailies())
    summary = merge_month(harvested, "2026-12", date(2027, 1, 1))
    assert summary["records"] == total
    assert harvested.dailies() == []
    keys = [(r["id"], r["version"]) for r in harvested.read("2026-12.parquet").to_pylist()]
    assert keys == sorted(keys)
    assert harvested.read_state()["last_run"]["command"] == "merge"


def test_merge_refuses_current_or_existing_month(harvested):
    with pytest.raises(SystemExit):
        merge_month(harvested, "2026-12", date(2026, 12, 20))
    with pytest.raises(SystemExit):
        merge_month(harvested, "2026-11", date(2027, 1, 1))


def test_dataset_sees_every_file_without_duplicates(harvested):
    table = harvested.dataset().to_table(columns=["id", "version"])
    keys = list(zip(table["id"].to_pylist(), table["version"].to_pylist(), strict=True))
    assert len(keys) == len(set(keys))
