import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SIGNALS = ROOT / "data/eval/paper_signals.json"
OUT = ROOT / "data/eval/value_sample.json"
POOLS = "2026-0[1-6]-*.json"
TOPICS = ["llm", "ai-infra", "search-rec", "vlm", "diffusion"]
MIN_SCORE = 0.45
TOP_SHARE = 0.05
MAX_CITES_UNIMPORTANT = 1


def human_picks():
    picks = collections.defaultdict(set)
    for issue in json.load(open(ROOT / "data/retro_plan.json"))["issues"]:
        if issue["key"] < "2026-07":
            for pid in issue["must"]:
                picks[(issue["topic"], pid)].add("点名")
    for f in (f for topic in TOPICS for f in (ROOT / "site/data" / topic).glob(POOLS)):
        d = json.load(open(f))
        for p in d["papers"]:
            if p.get("star"):
                picks[(d["topic"], p["id"])].add("⭐")
            if p.get("boosted"):
                picks[(d["topic"], p["id"])].add("boost")
    return picks


def percentile(values, x):
    return sum(v < x for v in values) / len(values)


def main():
    signals = json.load(open(SIGNALS))["papers"]
    picks = human_picks()
    rows = []
    for f in sorted((ROOT / "data/papers").glob(POOLS)):
        batch = f.stem
        for p in json.load(open(f))["papers"]:
            for topic, tag in p["tags"].items():
                if topic in TOPICS and tag.get("score", 0) >= MIN_SCORE:
                    s = signals.get(p["id"], {})
                    rows.append(
                        {
                            "topic": topic,
                            "batch": batch,
                            "id": p["id"],
                            "score": tag["score"],
                            "cites": s.get("cites"),
                            "hf": s.get("hf", 0),
                            "human": sorted(picks.get((topic, p["id"]), [])),
                        }
                    )
    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r["topic"], r["batch"][:7])].append(r)
    for rs in groups.values():
        cites = [r["cites"] or 0 for r in rs]
        hf = [r["hf"] for r in rs]
        for r in rs:
            r["signal"] = round(max(percentile(cites, r["cites"] or 0), percentile(hf, r["hf"])), 4)
        k = max(1, round(len(rs) * TOP_SHARE))
        cut = sorted(rs, key=lambda r: (-r["signal"], -(r["cites"] or 0)))[k - 1]["signal"]
        for r in rs:
            if r["human"]:
                r["label"], r["why"] = "important", "+".join(r["human"])
            elif r["cites"] is not None and r["signal"] >= cut:
                r["label"], r["why"] = "important", "signal_top5"
            elif r["cites"] is not None and r["cites"] <= MAX_CITES_UNIMPORTANT and r["hf"] == 0:
                r["label"], r["why"] = "unimportant", "cites<=1_no_hf"
    labeled = [{k: v for k, v in r.items() if k != "score"} for r in rows if r.get("label")]
    doc = {
        "_note": "打分评估用的价值样本，见 docs/value-sample.md。每行是一个 (topic, batch, id)，score 不存，评估时从论文池或新规则的结果取。",
        "signals_fetched": json.load(open(SIGNALS))["fetched"],
        "rows": labeled,
    }
    with open(OUT, "w") as f:
        f.write('{"_note":' + json.dumps(doc["_note"], ensure_ascii=False))
        f.write(',"signals_fetched":' + json.dumps(doc["signals_fetched"]) + ',"rows":[\n')
        f.write(",\n".join(json.dumps(r, ensure_ascii=False) for r in labeled))
        f.write("\n]}\n")
    c = collections.Counter((r["topic"], r["label"]) for r in labeled)
    for key in sorted(c):
        print(*key, c[key])


if __name__ == "__main__":
    main()
