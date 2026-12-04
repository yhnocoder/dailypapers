import json
import re
from datetime import date
from pathlib import Path

from .config import Config
from .figs import is_image, local_name

TERM = re.compile(r"\[\[([\w.-]+)(?:\|[^\]]*)?\]\]")
WEEKDAYS = "一二三四五六日"


def load(path: Path):
    return json.loads(path.read_text())


def card_view(card: dict) -> dict:
    return {
        "claim": card.get("claim", ""),
        "new": card.get("new", ""),
        "key": card.get("key_result", ""),
        "evidence": card.get("evidence", ""),
        "concerns": [c for c in card.get("concerns") or [] if c != "正文无法读取"],
        "placeholder": bool(card.get("placeholder")),
    }


def build_day(cfg: Config, batch: str) -> tuple[dict, list[str]]:
    data = cfg.batch_dir(batch)
    names = cfg.topic_names
    screen = load(data / "screen.json")
    papers = {p["id"]: p for p in load(data / "papers.json")}
    tier = load(data / "tier.json")["papers"]
    cards = load(data / "cards.json")
    final = load(data / "final.json")
    abstracts = {row["id"]: row for row in load(data / "abstracts.json")}
    guide = load(data / "guide.json")["guide"]
    dropped = load(data / "dropped.json") if (data / "dropped.json").exists() else {}
    translations = load(data / "translations.json") if (data / "translations.json").exists() else {}
    star_out = {p.stem: load(p) for p in sorted((data / "star").glob("*.json"))} if (data / "star").exists() else {}
    problems = []
    star_order = [row["id"] for row in final["star"] if row["id"] not in dropped]
    if set(star_order) != set(star_out):
        problems.append(f"{batch}: star files {sorted(star_out)} do not match live stars {star_order}")

    def base(pid: str) -> dict:
        return {"id": pid, "title": papers[pid]["title"], "topic": names[papers[pid]["topic"]]}

    a_rows, stars = [], []
    for rank, row in enumerate(final["order"], 1):
        pid = row["id"]
        s = star_out.get(pid)
        info = s or abstracts.get(pid, {})
        entry = base(pid) | {
            "rank": rank,
            "title_zh": s["title_zh"] if s else tier[pid]["title_zh"],
            "reason": row["reason"],
            "affiliation": info.get("affiliation", ""),
            "abstract_zh": info.get("abstract_zh", ""),
            "code": (s or {}).get("code"),
            "zh_pdf": translations.get(pid, {}).get("pdf") if s else None,
            "star": bool(s),
            "card": card_view(cards[pid]),
        }
        a_rows.append(entry)
        if s:
            figures = []
            for fig in s.get("figures") or []:
                view = {k: v for k, v in fig.items() if k not in ("src", "svg_id")}
                if not fig.get("svg_id"):
                    figures.append(view | {"src": fig["src"]})
                    continue
                name = local_name(pid, fig)
                if not is_image(cfg.site_dir / "fig" / name):
                    problems.append(f"{batch}: figure {name} not screenshotted (run `daily figs {batch}`)")
                figures.append(view | {"src": f"fig/{name}"})
            stars.append(
                entry
                | {
                    "analysis": s["analysis"],
                    "star_reasons": s["star_reasons"],
                    "figures": figures,
                    "glossary_new": s.get("glossary_new") or [],
                }
            )
    stars.sort(key=lambda e: star_order.index(e["id"]))
    for k, s in enumerate(stars):
        s["headline"] = k == 0
    shown = {row["id"] for row in final["order"]}
    b_rows = []
    for row in final["B"]:
        b_rows.append(base(row["id"]) | {"title_zh": tier[row["id"]].get("title_zh", ""), "intro": row["intro"]})
    for pid, t in tier.items():
        if pid in shown or pid in {b["id"] for b in b_rows}:
            continue
        if t["tier"] == "A" and cards.get(pid, {}).get("verdict") == "demote":
            b_rows.append(base(pid) | {"title_zh": t.get("title_zh", ""), "intro": cards[pid].get("new", "")})
        elif t["tier"] == "B":
            b_rows.append(base(pid) | {"title_zh": t.get("title_zh", ""), "intro": t.get("intro", "")})
    c_rows = [base(pid) for pid, t in tier.items() if t["tier"] == "C"]
    for pid in shown:
        if not abstracts.get(pid, {}).get("abstract_zh") and pid not in star_out:
            problems.append(f"{batch}: {pid} has no abstract_zh")
    day = {
        "batch": batch,
        "funnel": {"new": screen["counts"]["papers"], "relevant": len(papers), "a": len(a_rows), "stars": len(stars)},
        "guide": guide,
        "stars": stars,
        "A": a_rows,
        "B": b_rows,
        "C": c_rows,
        "dropped": sorted(dropped),
    }
    return day, problems


def terms_in(day: dict) -> set[str]:
    texts = list(day["guide"])
    for s in day["stars"]:
        texts += (
            s["analysis"] + s["star_reasons"] + [s["abstract_zh"]] + [f.get("caption_zh", "") for f in s["figures"]]
        )
    for a in day["A"]:
        texts.append(a["abstract_zh"])
    used = set()
    for text in texts:
        used |= {m for m in TERM.findall(text or "") if not m.startswith("@")}
    return used


def assemble(cfg: Config, batch: str) -> list[str]:
    day, problems = build_day(cfg, batch)
    if problems:
        return problems
    site = cfg.site_dir
    site.mkdir(parents=True, exist_ok=True)
    (site / f"{batch}.json").write_text(json.dumps(day, ensure_ascii=False, separators=(",", ":")))
    return rebuild_shared(cfg)


def rebuild_shared(cfg: Config) -> list[str]:
    site = cfg.site_dir
    days = sorted(p.stem for p in site.glob("2*.json"))
    base = {t["id"]: t for t in load(cfg.root / "site" / "data" / "glossary.json")["terms"]}
    used, index = set(), []
    for key in days:
        day = load(site / f"{key}.json")
        used |= terms_in(day)
        for s in day["stars"]:
            for t in s.get("glossary_new") or []:
                base.setdefault(t["id"], t)
        d = date.fromisoformat(key)
        index.append(
            {
                "key": key,
                "weekday": "周" + WEEKDAYS[d.weekday()],
                "a": day["funnel"]["a"],
                "stars": day["funnel"]["stars"],
            }
        )
    missing = sorted(t for t in used if t not in base)
    glossary = {
        k: {"term": base[k]["term"], "en": base[k].get("en", ""), "def": base[k]["def"]}
        for k in sorted(used)
        if k in base
    }
    (site / "glossary.json").write_text(json.dumps(glossary, ensure_ascii=False, separators=(",", ":")))
    index_data = {"topics": [t["name"] for t in cfg.topics], "days": index}
    (site / "index.json").write_text(json.dumps(index_data, ensure_ascii=False, indent=1) + "\n")
    return [f"glossary term [[{t}]] is used but defined nowhere" for t in missing]
