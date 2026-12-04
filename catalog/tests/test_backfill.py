from datetime import UTC, datetime

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from arxiv_catalog.backfill import fill_content
from arxiv_catalog.store import Store

LEGACY = pa.schema(
    [
        ("id", pa.string()),
        ("version", pa.int32()),
        ("submitted", pa.timestamp("s", tz="UTC")),
        ("announced", pa.date32()),
        ("size", pa.int32()),
        ("title", pa.string()),
        ("authors", pa.string()),
        ("abstract", pa.string()),
        ("comments", pa.string()),
        ("cats", pa.list_(pa.string())),
        ("license", pa.string()),
        ("journal_ref", pa.string()),
        ("doi", pa.string()),
        ("source", pa.string()),
    ]
)


def row(id_, version, title=None, source="kaggle:2026-11-28"):
    content = title is not None
    return {
        "id": id_,
        "version": version,
        "submitted": datetime(2026, 6, version, tzinfo=UTC),
        "announced": None,
        "size": None,
        "title": title,
        "authors": "A. Author" if content else None,
        "abstract": f"abstract of {title}" if content else None,
        "comments": None,
        "cats": ["cs.LG"] if content else None,
        "license": None,
        "journal_ref": None,
        "doi": None,
        "source": source,
    }


def write_legacy(store: Store, name: str, rows: list[dict]) -> None:
    path = store.path(name)
    store._ensure_parent(name)
    pq.write_table(pa.Table.from_pylist(rows, schema=LEGACY), path)


@pytest.fixture
def legacy(tmp_path) -> Store:
    store = Store.open(tmp_path / "r2")
    write_legacy(store, "2026-06.parquet", [row("2606.1", 1), row("2606.1", 2), row("2606.2", 1, "Only")])
    write_legacy(store, "2026-07.parquet", [row("2606.1", 3, "Third")])
    write_legacy(store, "daily/2026-12-02.parquet", [row("2606.3", 1), row("2606.3", 2, "New", "oai:2026-12-01")])
    return store


def test_fills_old_versions_from_latest_content_across_files(legacy):
    summary = fill_content(legacy)
    assert summary["changed"]["2026-06.parquet"]["filled"] == 2
    june = legacy.read("2026-06.parquet").to_pylist()
    assert [(r["id"], r["version"], r["title"], r["content_version"]) for r in june] == [
        ("2606.1", 1, "Third", 3),
        ("2606.1", 2, "Third", 3),
        ("2606.2", 1, "Only", 1),
    ]
    daily = legacy.read("daily/2026-12-02.parquet").to_pylist()
    assert daily[0]["title"] == "New" and daily[0]["content_version"] == 2


def test_is_idempotent(legacy):
    fill_content(legacy)
    assert fill_content(legacy)["changed"] == {}


def test_dry_run_writes_nothing(legacy):
    summary = fill_content(legacy, dry_run=True)
    assert summary["changed"]
    assert pq.read_table(legacy.path("2026-06.parquet")).column("title").null_count == 2


def test_refuses_when_a_paper_has_no_content(tmp_path):
    store = Store.open(tmp_path / "r2")
    write_legacy(store, "2026-06.parquet", [row("2606.9", 1)])
    with pytest.raises(SystemExit):
        fill_content(store)


def test_store_refuses_rows_without_required_content(tmp_path):
    store = Store.open(tmp_path / "r2")
    table = pa.Table.from_pylist([row("2606.1", 1)], schema=LEGACY).append_column(
        "content_version", pa.array([1], pa.int32())
    )
    with pytest.raises(SystemExit, match="title"):
        store.write("2026-06.parquet", table)
