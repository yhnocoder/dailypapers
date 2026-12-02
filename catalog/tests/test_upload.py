from datetime import date
from pathlib import Path

import pytest

from arxiv_catalog.kaggle import import_snapshot
from arxiv_catalog.store import Store, upload_tree

from .conftest import FIXTURES


def test_upload_copies_tree_and_refuses_overwrite(tmp_path: Path, cfg):
    source = tmp_path / "import"
    import_snapshot(FIXTURES / "kaggle_sample.jsonl", Store.open(source), cfg, date(2026, 11, 28), date(2026, 12, 2))
    target = Store.open(tmp_path / "bucket")
    uploaded = upload_tree(source, target)
    assert {name for name, _ in uploaded} == {"2026-01.parquet", "2026-10.parquet", "2026-11.parquet", "state.json"}
    assert target.read_state() == Store.open(source).read_state()
    assert target.dataset().count_rows() == 3
    with pytest.raises(SystemExit):
        upload_tree(source, target)
    assert len(upload_tree(source, target, overwrite=True)) == 4
