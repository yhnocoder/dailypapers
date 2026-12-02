import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

CONFIG = Path("topics/_ingest.json")


@dataclass(frozen=True)
class Config:
    targets: frozenset[str]
    no_announce: frozenset[date]


def find_config(start: Path | None = None) -> Path:
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        if (folder / CONFIG).is_file():
            return folder / CONFIG
    raise SystemExit(f"{CONFIG} not found above {here}; pass --config")


def load(path: Path | None = None) -> Config:
    data = json.loads((path or find_config()).read_text())
    return Config(
        targets=frozenset(data["catalog_categories"]),
        no_announce=frozenset(date.fromisoformat(d) for d in data.get("no_announce", [])),
    )
