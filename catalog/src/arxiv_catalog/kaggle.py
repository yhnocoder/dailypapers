import io
import json
import zipfile
from collections import Counter
from collections.abc import Iterator
from datetime import date, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

import duckdb

from .config import Config
from .dates import expected_datestamp, month_of
from .record import Record, blank_to_none, in_scope, squash, to_table
from .state import new_state, record_counts
from .store import Store

MEMBER = "arxiv-metadata-oai-snapshot.json"
FIRST_ID = "2512"


def lines(path: Path) -> Iterator[str]:
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as archive, archive.open(MEMBER) as raw:
            yield from io.TextIOWrapper(raw, encoding="utf-8")
    else:
        with path.open(encoding="utf-8") as handle:
            yield from handle


def maybe_recent(line: str) -> bool:
    head = line[7:11]
    return head.isdigit() and head >= FIRST_ID


def to_records(item: dict, snapshot: date, targets: frozenset[str]) -> list[Record]:
    versions = sorted(
        ((int(v["version"].lstrip("v")), parsedate_to_datetime(v["created"])) for v in item["versions"]),
    )
    cats = item["categories"].split() if item.get("categories") else None
    if not versions or not in_scope(cats, versions[0][1], targets):
        return []
    latest = versions[-1][0]
    content = {
        "title": squash(item.get("title")),
        "authors": squash(item.get("authors")),
        "abstract": squash(item.get("abstract")),
        "comments": squash(item.get("comments")),
        "cats": cats,
        "license": blank_to_none(item.get("license")),
        "journal_ref": blank_to_none(item.get("journal-ref")),
        "doi": blank_to_none(item.get("doi")),
    }
    source = f"kaggle:{snapshot.isoformat()}"
    return [
        Record(
            id=item["id"],
            version=number,
            submitted=submitted,
            content_version=latest,
            source=source,
            **content,
        )
        for number, submitted in versions
    ]


def read_snapshot(path: Path, snapshot: date, targets: frozenset[str]) -> tuple[list[Record], int]:
    records: list[Record] = []
    scanned = 0
    for line in lines(path):
        scanned += 1
        if maybe_recent(line):
            records.extend(to_records(json.loads(line), snapshot, targets))
    return records, scanned


def import_snapshot(path: Path, store: Store, config: Config, snapshot: date, today: date) -> dict:
    if store.read_state() is not None or store.names():
        raise SystemExit("store is not empty; import-kaggle only writes into an empty store")
    records, scanned = read_snapshot(path, snapshot, config.targets)
    if not records:
        raise SystemExit("no records matched")
    first_versions = [r for r in records if r.version == 1]
    cutoff: datetime = max(r.submitted for r in first_versions)
    counts = Counter(expected_datestamp(r.submitted, config.no_announce) for r in first_versions)
    table = to_table(records)
    con = duckdb.connect()
    con.register("records", table)
    daily = f"daily/{today.isoformat()}.parquet"
    tagged = con.sql(
        "select *, case when strftime(submitted, '%Y-%m') < $c"
        " then strftime(submitted, '%Y-%m') || '.parquet' else $d end as file from records",
        params={"c": month_of(today), "d": daily},
    ).to_arrow_table()
    con.register("tagged", tagged)
    written = {}
    for (name,) in con.sql("select distinct file from tagged order by file").fetchall():
        part = con.sql(
            "select * exclude (file) from tagged where file = $f order by id, version", params={"f": name}
        ).to_arrow_table()
        store.write(name, part)
        written[name] = part.num_rows
    state = new_state(snapshot, cutoff)
    record_counts(state, counts)
    summary = {
        "lines": scanned,
        "papers": len(first_versions),
        "records": len(records),
        "cutoff": cutoff.isoformat(),
        "files": written,
    }
    state["last_run"] = {
        "command": "import-kaggle",
        "result": "ok",
        "at": datetime.now().astimezone().isoformat(),
        "detail": summary,
    }
    store.write_state(state)
    return summary
