from datetime import UTC, date, datetime

from arxiv_catalog import oai


def test_parse_page_reads_versions_content_and_token(pages):
    entries, token = oai.parse_page(pages[0])
    assert token and "skip%3D3" in token
    multi = next(e for e in entries if e.id == "2611.00166")
    assert [v.number for v in multi.versions] == [1, 2, 3]
    assert multi.v1.submitted == datetime(2026, 10, 30, 11, 39, 8, tzinfo=UTC)
    assert multi.latest.size == 1403
    assert multi.datestamp == date(2026, 12, 1)
    assert multi.cats == ["cs.AI"]
    assert multi.content["title"].startswith("Early Stopping in Large Reasoning Models")
    assert "  " not in multi.content["abstract"]


def test_last_page_has_no_token_and_keeps_deleted(pages):
    entries, token = oai.parse_page(pages[1])
    assert token is None
    deleted = [e for e in entries if e.deleted]
    assert [e.id for e in deleted] == ["2611.99999"]


def test_every_version_carries_latest_content(pages):
    entries, _ = oai.parse_page(pages[0])
    multi = next(e for e in entries if e.id == "2611.00166")
    v2 = multi.record(multi.versions[1])
    v3 = multi.record(multi.versions[2])
    assert v2.title == v3.title and v2.abstract == v3.abstract
    assert v2.content_version == 3 and v3.content_version == 3
    assert v2.announced is None and v2.size == 2263
    assert v3.announced == date(2026, 12, 1) and v3.source == "oai:2026-12-01"


def test_fetch_pauses_between_pages_and_follows_token(monkeypatch, pages):
    calls, sleeps = [], []

    class FakeResponse:
        def __init__(self, raw):
            self.raw = raw.decode()

    def fake_list_records(self, **params):
        calls.append(params)
        return iter(FakeResponse(p) for p in pages)

    monkeypatch.setattr(oai.Sickle, "ListRecords", fake_list_records)
    monkeypatch.setattr(oai.time, "sleep", sleeps.append)
    entries = list(oai.fetch(date(2026, 12, 1), pause=3.0))
    assert calls == [{"metadataPrefix": "arXivRaw", "set": "cs", "from": "2026-12-01"}]
    assert len(entries) == 6
    assert sleeps == [3.0]
