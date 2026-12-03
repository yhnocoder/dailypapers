from datetime import date

from arxiv_catalog import harvest, oai
from arxiv_catalog.kaggle import import_snapshot
from arxiv_catalog.read import connect

from .conftest import FIXTURES


def test_papers_view_puts_latest_content_on_every_paper(store, cfg, pages):
    import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), date(2026, 12, 2))
    con = connect(store)
    empty_v1 = con.sql("select count(*) from catalog where version = 1 and title is null").fetchall()[0][0]
    assert empty_v1 == 0
    row = con.sql(
        "select latest_version, content_version, first_submitted, title from papers where id = '2611.00166'"
    ).fetchall()[0]
    assert row[0] == 2 and row[1] == 2 and row[2].date() == date(2026, 10, 30) and row[3].startswith("Early Stopping")
    assert con.sql("select count(*) from papers where title is null").fetchall()[0][0] == 0


def test_papers_view_follows_new_versions_from_oai(store, cfg, pages):
    import_snapshot(FIXTURES / "kaggle_sample.jsonl", store, cfg, date(2026, 11, 28), date(2026, 12, 2))
    entries = [e for page in pages for e in oai.parse_page(page)[0]]
    harvest.run(entries, store, cfg, date(2026, 12, 2))
    row = (
        connect(store)
        .sql("select latest_version, content_version, content_source, latest_size from papers where id = '2611.00166'")
        .fetchall()[0]
    )
    assert row == (3, 3, "oai:2026-12-01", 1403)
