import json
import os
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Annotated

import typer

from . import assemble as assemble_mod
from . import figs as figs_mod
from . import pool
from .config import Config, load
from .jev import Jev
from .screen import screen as run_screen
from .steps import STEPS, Run, dump

app = typer.Typer(no_args_is_help=True, add_completion=False)

Batch = Annotated[str, typer.Argument(help="Batch date YYYY-MM-DD, or 'latest'")]
Work = Annotated[Path, typer.Argument(help="Work directory in the session scratchpad, one per batch")]
Step = Annotated[str, typer.Argument(help=" / ".join(STEPS))]


def no_announce(cfg: Config) -> frozenset[date]:
    from arxiv_catalog.config import load as load_catalog

    return load_catalog(cfg.root / "topics" / "_ingest.json").no_announce


def resolve(cfg: Config, batch: str) -> str:
    if batch == "latest":
        return pool.latest_batch(datetime.now(UTC), no_announce(cfg)).isoformat()
    return date.fromisoformat(batch).isoformat()


def connect():
    from arxiv_catalog.read import connect as catalog_connect
    from arxiv_catalog.store import Store

    con = catalog_connect(Store.open(None))
    con.execute("set enable_progress_bar = false")
    return con


def pool_fs():
    import pyarrow.fs as pafs

    def env(name: str) -> str:
        for key in (f"POOL_R2_{name}", f"DPC_POOL_R2_{name}"):
            if os.environ.get(key):
                return os.environ[key]
        if name == "ACCOUNT_ID":
            for key in ("R2_ACCOUNT_ID", "DPC_R2_ACCOUNT_ID"):
                if os.environ.get(key):
                    return os.environ[key]
        raise SystemExit(f"missing environment variable POOL_R2_{name} (or DPC_POOL_R2_{name})")

    return pafs.S3FileSystem(
        access_key=env("ACCESS_KEY_ID"),
        secret_key=env("SECRET_ACCESS_KEY"),
        endpoint_override=f"https://{env('ACCOUNT_ID')}.r2.cloudflarestorage.com",
        region="auto",
    )


def fail(problems: list[str]) -> None:
    for p in problems:
        print(p)
    raise typer.Exit(1)


@app.command()
def plan():
    """Batches from start_date to the latest announced one that have no published issue yet."""
    cfg = load()
    holidays = no_announce(cfg)
    last = pool.latest_batch(datetime.now(UTC), holidays)
    day = date.fromisoformat(cfg["start_date"])
    while day <= last:
        if pool.is_batch(day, holidays) and not (cfg.site_dir / f"{day.isoformat()}.json").exists():
            print(day.isoformat())
        day = date.fromordinal(day.toordinal() + 1)


@app.command()
def screen(
    batch: Batch,
    out: Annotated[Path | None, typer.Option(help="Default data/daily/<batch>/screen.json")] = None,
    upload: Annotated[bool, typer.Option(help="Also put the result into the pool bucket")] = False,
):
    """Recall and Demotion with Jev for every v1 paper of the batch. Resumes from an existing output."""
    cfg = load()
    batch = resolve(cfg, batch)
    out = out or cfg.batch_dir(batch) / "screen.json"
    papers = pool.fetch(connect(), date.fromisoformat(batch), no_announce(cfg))
    if not papers:
        print(f"{batch}: no papers in the catalog yet")
        raise typer.Exit(3)
    questions = cfg.questions()
    j = cfg["jev"]
    jev = Jev(j["url"], j["model"], j["max_requests"], j["concurrency"])
    previous = json.loads(out.read_text()) if out.exists() else None
    done = {r["id"]: r for r in previous["papers"]} if previous else {}
    todo = [
        p
        for p in papers
        if not (
            done.get(p["id"], {}).get("recall")
            and (
                done[p["id"]]["demotion"] is not None
                or max(done[p["id"]]["recall"].values()) <= cfg["recall_threshold"]
            )
        )
    ]
    result = run_screen(todo, jev, questions, cfg["recall_threshold"], cfg["demotion_threshold"])
    rows = {r["id"]: r for r in done.values()} | {r["id"]: r for r in result["papers"]}
    ordered = [rows[p["id"]] for p in papers]
    merged = {
        "batch": batch,
        "questions": questions.get("version"),
        "counts": {
            "papers": len(ordered),
            "relevant": sum(1 for r in ordered if r["recall"] and max(r["recall"].values()) > cfg["recall_threshold"]),
            "survivors": sum(r["survive"] for r in ordered),
        },
        "jev": result["jev"] | {"previous_runs": (previous or {}).get("jev")},
        "papers": ordered,
    }
    dump(out, merged)
    if upload:
        fs = pool_fs()
        with fs.open_output_stream(f"{cfg['pool_bucket']}/screen/{batch}.json") as stream:
            stream.write(out.read_bytes())
    print(json.dumps({"batch": batch, **merged["counts"], "jev": result["jev"]}, ensure_ascii=False))
    if result["jev"]["failed"]:
        print(f"{len(result['jev']['failed'])} papers got no Jev answer; run the same command again to retry them")
        raise typer.Exit(2)


@app.command()
def pull(batch: Batch):
    """Copy the screen result that GitHub Actions put into the pool bucket to data/daily/<batch>/screen.json."""
    cfg = load()
    batch = resolve(cfg, batch)
    fs = pool_fs()
    path = f"{cfg['pool_bucket']}/screen/{batch}.json"
    try:
        with fs.open_input_stream(path) as stream:
            data = stream.read()
    except FileNotFoundError:
        print(f"{path} not found: the screen workflow has not finished for {batch}")
        raise typer.Exit(3) from None
    target = cfg.batch_dir(batch) / "screen.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(json.dumps(json.loads(data)["counts"]))


@app.command()
def prepare(batch: Batch, work: Work):
    """Drop papers already in an earlier A list, read survivors from the catalog, split by primary topic."""
    cfg = load()
    batch = resolve(cfg, batch)
    run = Run(cfg, batch, work)
    ids = {r["id"] for r in run.screen()["papers"] if r["survive"]}
    content = {p["id"]: p for p in pool.fetch(connect(), date.fromisoformat(batch), no_announce(cfg)) if p["id"] in ids}
    print(json.dumps(run.prepare(content), ensure_ascii=False))


@app.command()
def inputs(step: Step, batch: Batch, work: Work):
    """Write the input files of a model step. Refuses until the previous step passed `daily check`."""
    cfg = load()
    print(json.dumps(Run(cfg, resolve(cfg, batch), work).inputs(step), ensure_ascii=False))


@app.command()
def jobs(
    step: Step,
    batch: Batch,
    work: Work,
    missing: Annotated[bool, typer.Option(help="Only jobs whose output files are missing")] = False,
):
    """Print the Workflow args for a model step: pass the printed JSON unchanged as the workflow's args."""
    cfg = load()
    run = Run(cfg, resolve(cfg, batch), work)
    print(json.dumps({"step": step, "jobs": run.jobs(step, missing)}, ensure_ascii=False))


@app.command()
def check(step: Step, batch: Batch, work: Work):
    """Check a step's outputs; when they pass, record them under data/daily/<batch>/."""
    cfg = load()
    problems = Run(cfg, resolve(cfg, batch), work).check(step)
    if problems:
        fail(problems)
    print(f"{step}: ok")


@app.command("drop-star")
def drop_star(batch: Batch, paper: str, reason: Annotated[str, typer.Option()]):
    """Withdraw a nominated ⭐ after review (the reason is kept in data/daily/<batch>/dropped.json)."""
    cfg = load()
    Run(cfg, resolve(cfg, batch), Path(".")).drop_star(paper, reason)


@app.command("placeholder-card")
def placeholder_card(batch: Batch, work: Work, paper: str, reason: Annotated[str, typer.Option()]):
    """Write a placeholder card for a paper whose card agent was refused (judged from the abstract)."""
    cfg = load()
    Run(cfg, resolve(cfg, batch), work).placeholder_card(paper, reason)


@app.command()
def figs(batch: Batch):
    """Screenshot the inline-SVG ⭐ figures into site/data/daily/fig/ (other figures link to arXiv)."""
    cfg = load()
    batch = resolve(cfg, batch)
    folder = cfg.batch_dir(batch) / "star"
    stars = {p.stem: json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))}
    failed = figs_mod.fetch(stars, cfg.site_dir / "fig")
    if failed:
        fail(["figure failed: " + f for f in failed])
    print(f"figures ok for {len(stars)} stars")


@app.command()
def assemble(batch: Batch):
    """Build site/data/daily/<batch>.json, index.json and glossary.json from data/daily/<batch>/."""
    cfg = load()
    problems = assemble_mod.assemble(cfg, resolve(cfg, batch))
    if problems:
        fail(problems)
    print("assembled")


def main():
    app(prog_name="daily")


if __name__ == "__main__":
    sys.exit(main())
