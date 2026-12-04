from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

import pyarrow as pa
from pydantic import ValidationError

from .config import Config
from .oai import Entry
from .record import Record, in_scope, to_table
from .state import baseline, record_counts
from .store import Store

RECENT_V1 = timedelta(days=7)
INCOMPLETE_RATIO = 0.5


@dataclass
class Outcome:
    status: str
    latest: date | None = None
    new_v1: dict[date, int] = field(default_factory=dict)
    records: list[Record] = field(default_factory=list)
    expected: float | None = None
    file: str | None = None
    invalid: dict[str, str] = field(default_factory=dict)

    def summary(self) -> dict:
        return {
            "status": self.status,
            "latest_datestamp": self.latest and self.latest.isoformat(),
            "new_v1": {d.isoformat(): n for d, n in sorted(self.new_v1.items())},
            "expected_v1": self.expected,
            "records": len(self.records),
            "papers_new": sum(r.version == 1 for r in self.records),
            "file": self.file,
            "invalid": self.invalid,
        }


def existing_keys(store: Store) -> set[tuple[str, int]]:
    table = store.dataset().to_table(columns=["id", "version"])
    return set(zip(table["id"].to_pylist(), table["version"].to_pylist(), strict=True))


def new_v1_counts(entries: list[Entry]) -> dict[date, int]:
    counts = Counter(e.datestamp for e in entries if e.datestamp - e.v1.submitted.date() <= RECENT_V1)
    return dict(counts)


def plan(entries: Iterable[Entry], existing: set[tuple[str, int]], config: Config) -> Outcome:
    seen = list(entries)
    if not seen:
        return Outcome("empty")
    targets = [e for e in seen if not e.deleted and e.versions and in_scope(e.cats, e.v1.submitted, config.targets)]
    outcome = Outcome("ok", latest=max(e.datestamp for e in seen), new_v1=new_v1_counts(targets))
    added: set[tuple[str, int]] = set()
    for entry in sorted(targets, key=lambda e: e.datestamp):
        for version in entry.versions:
            key = (entry.id, version.number)
            if key in existing or key in added:
                continue
            try:
                record = entry.record(version)
            except ValidationError as error:
                outcome.invalid[f"{entry.id}v{version.number}"] = "; ".join(
                    f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in error.errors()
                )
                continue
            added.add(key)
            outcome.records.append(record)
    return outcome


def check(outcome: Outcome, state: dict) -> None:
    if outcome.latest is None:
        return
    outcome.expected = baseline(state, outcome.latest)
    found = outcome.new_v1.get(outcome.latest, 0)
    if outcome.expected is not None and found < INCOMPLETE_RATIO * outcome.expected:
        outcome.status = "incomplete"


def run(
    entries: Iterable[Entry], store: Store, config: Config, today: date, dry_run: bool = False, force: bool = False
) -> Outcome:
    state = store.read_state()
    if state is None:
        raise SystemExit("catalog/state.json not found; run import-kaggle first")
    outcome = plan(entries, existing_keys(store), config)
    if not force:
        check(outcome, state)
    if dry_run:
        return outcome
    if outcome.status == "ok":
        if outcome.records:
            outcome.file = f"daily/{today.isoformat()}.parquet"
            store.write(outcome.file, _append(store, outcome.file, to_table(outcome.records)))
        record_counts(state, outcome.new_v1)
        state["oai_last_datestamp"] = max(outcome.latest, date.fromisoformat(state["oai_last_datestamp"])).isoformat()
    state["last_run"] = {
        "command": "harvest",
        "result": outcome.status,
        "at": datetime.now().astimezone().isoformat(),
        "detail": outcome.summary(),
    }
    store.write_state(state)
    return outcome


def _append(store: Store, name: str, table: pa.Table) -> pa.Table:
    if not store.exists(name):
        return table
    combined = pa.concat_tables([store.read(name), table])
    return combined.sort_by([("id", "ascending"), ("version", "ascending")])
