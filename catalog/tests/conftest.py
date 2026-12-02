import json
from pathlib import Path

import pytest

from arxiv_catalog import config
from arxiv_catalog.store import Store

FIXTURES = Path(__file__).parent / "fixtures"
TARGETS = ["cs.AI", "cs.CL", "cs.LG", "cs.CV", "cs.IR", "cs.RO", "cs.AR"]


@pytest.fixture
def cfg(tmp_path: Path) -> config.Config:
    path = tmp_path / "topics" / "_ingest.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"catalog_categories": TARGETS, "no_announce": ["2026-11-26"]}))
    return config.load(path)


@pytest.fixture
def store(tmp_path: Path) -> Store:
    return Store.open(tmp_path / "r2")


@pytest.fixture
def pages() -> list[bytes]:
    return [(FIXTURES / f"oai_page{i}.xml").read_bytes() for i in (1, 2)]
