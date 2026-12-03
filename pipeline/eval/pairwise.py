import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def pool_scores():
    scores = {}
    for f in (ROOT / "data/papers").glob("2026-0[1-6]-*.json"):
        for p in json.load(open(f))["papers"]:
            for topic, tag in p["tags"].items():
                scores[(topic, f.stem, p["id"])] = tag.get("score", 0)
    return scores


def main():
    scores = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else None
    lookup = (lambda r: scores.get(f'{r["topic"]}/{r["batch"]}/{r["id"]}')) if scores else None
    if lookup is None:
        table = pool_scores()
        lookup = lambda r: table.get((r["topic"], r["batch"], r["id"]))
    rows = json.load(open(ROOT / "data/eval/value_sample.json"))["rows"]
    groups = collections.defaultdict(lambda: ([], []))
    for r in rows:
        s = lookup(r)
        if s is not None:
            groups[(r["topic"], r["batch"])][r["label"] == "unimportant"].append(s)
    result = collections.defaultdict(lambda: [0.0, 0])
    for (topic, _), (imp, unimp) in groups.items():
        for a in imp:
            for b in unimp:
                result[topic][0] += 1 if a > b else 0.5 if a == b else 0
                result[topic][1] += 1
    for topic, (win, n) in sorted(result.items()):
        print(f"{topic}\t{win / n:.3f}\t{n} pairs")


if __name__ == "__main__":
    main()
