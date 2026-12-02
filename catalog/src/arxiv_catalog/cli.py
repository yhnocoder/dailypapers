import json
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Annotated

import duckdb
import pyarrow.fs as pafs
import typer

from . import config as cfg
from . import harvest as harvest_mod
from . import oai
from .kaggle import import_snapshot
from .merge import merge_month, pending_months
from .store import Store

app = typer.Typer(no_args_is_help=True, add_completion=False)

Root = Annotated[Path | None, typer.Option(help="Local directory instead of R2 (holds catalog/...)")]
ConfigPath = Annotated[Path | None, typer.Option("--config", help="Path to topics/_ingest.json")]
Today = Annotated[str | None, typer.Option(help="Override today's date (YYYY-MM-DD, UTC)")]


def _today(value: str | None) -> date:
    return date.fromisoformat(value) if value else datetime.now(UTC).date()


def _print(data: dict) -> None:
    typer.echo(json.dumps(data, ensure_ascii=False, indent=1, default=str))


@app.command("import-kaggle")
def import_kaggle(
    snapshot_file: Path,
    snapshot_date: Annotated[str, typer.Option(help="Kaggle dataset version date (YYYY-MM-DD)")],
    root: Root = None,
    config_path: ConfigPath = None,
    today: Today = None,
) -> None:
    summary = import_snapshot(
        snapshot_file, Store.open(root), cfg.load(config_path), date.fromisoformat(snapshot_date), _today(today)
    )
    _print(summary)


@app.command()
def harvest(
    root: Root = None,
    config_path: ConfigPath = None,
    today: Today = None,
    dry_run: Annotated[bool, typer.Option(help="Fetch and check, write nothing")] = False,
    force: Annotated[bool, typer.Option(help="Skip the completeness check (after a human looked)")] = False,
    pause: float = 3.0,
) -> None:
    store = Store.open(root)
    state = store.read_state()
    if state is None:
        raise SystemExit("catalog/state.json not found; run import-kaggle first")
    since = date.fromisoformat(state["oai_last_datestamp"])
    entries = list(oai.fetch(since, pause=pause))
    outcome = harvest_mod.run(entries, store, cfg.load(config_path), _today(today), dry_run=dry_run, force=force)
    _print({"from": since.isoformat(), "fetched": len(entries), "dry_run": dry_run} | outcome.summary())
    if outcome.status == "incomplete":
        typer.echo("OAI looks incomplete for the latest datestamp; nothing written, retry later", err=True)
        raise typer.Exit(3)


@app.command()
def merge(
    month: Annotated[
        str | None, typer.Argument(help="YYYY-MM; defaults to every finished month with daily files")
    ] = None,
    root: Root = None,
    today: Today = None,
) -> None:
    store = Store.open(root)
    now = _today(today)
    months = [month] if month else pending_months(store, now)
    if not months:
        typer.echo("nothing to merge")
    for item in months:
        _print(merge_month(store, item, now))


@app.command()
def upload(
    source: Annotated[Path, typer.Argument(help="Local root holding catalog/... (as written with --root)")],
    overwrite: bool = False,
) -> None:
    store = Store.open(None)
    local = Path(source).resolve() / "catalog"
    files = sorted(p for p in local.rglob("*") if p.is_file())
    names = [p.relative_to(local).as_posix() for p in files]
    taken = [n for n in names if store.exists(n)]
    if taken and not overwrite:
        raise SystemExit(f"already in R2: {taken}")
    for path, name in zip(files, names, strict=True):
        pafs.copy_files(
            str(path), store.path(name), source_filesystem=pafs.LocalFileSystem(), destination_filesystem=store.fs
        )
        typer.echo(f"uploaded {name} ({path.stat().st_size} bytes)")


@app.command()
def sql(query: str, root: Root = None) -> None:
    store = Store.open(root)
    con = duckdb.connect()
    con.register("catalog", store.dataset())
    con.sql(query).show(max_rows=200, max_width=200)


@app.command()
def state(root: Root = None) -> None:
    _print(Store.open(root).read_state() or {})
