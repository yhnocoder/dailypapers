import json
import pickle
import random
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from screen import TOPICS, Screener, important, labels, load_pools  # noqa: E402

SCRATCH = Path(sys.argv[1])
WORK = Path(sys.argv[2])
MONTH = sys.argv[3]
TRAIN = sys.argv[4].split(",")
BATCH_SIZE = 64


def paper_view(p):
    return {"id": p["id"], "title": p["title"], "abstract": p["abstract"], "comment": p.get("comments") or p.get("comment"), "cats": p["cats"]}


def main():
    v1 = pickle.load(open(SCRATCH / "v1.pkl", "rb"))
    old = load_pools({MONTH})
    old_batches = sorted({p["batch"] for p in old})
    cat = [r for r in v1 if r["batch"] in old_batches]
    cat_ids = {r["id"] for r in cat}
    hot = [dict(p, comments=p.get("comment")) for p in old if not set(p.get("src", ["arxiv"])) & {"arxiv"} and p["id"] not in cat_ids]
    train = load_pools(set(TRAIN))
    y = labels(train, important(set(TRAIN)))
    sc = Screener().fit(train, y, oof=True)
    scores = sc.score([dict(r, comment=r["comments"]) for r in cat])
    rng = random.Random(20261202)
    passed, audit, screen_rows = [], [], []
    for i, r in enumerate(cat):
        hit = [t for t in TOPICS if scores[t][i] >= sc.th[t]]
        is_audit = not hit and rng.random() < 0.02
        for t in TOPICS:
            screen_rows.append({"id": r["id"], "version": 1, "topic": t, "score": float(scores[t][i]), "passed": t in hit, "audited": is_audit, "batch": r["batch"]})
        if hit:
            passed.append(r)
        elif is_audit:
            audit.append(r)
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "screen.json").write_text(json.dumps({"thresholds": sc.th, "rows": screen_rows}))
    pickle.dump(sc, open(WORK / "screener.pkl", "wb"))
    todo = [("p", r) for r in passed] + [("h", r) for r in hot] + [("a", r) for r in audit]
    (WORK / "in").mkdir(exist_ok=True)
    meta = {}
    for k in range(0, len(todo), BATCH_SIZE):
        chunk = todo[k : k + BATCH_SIZE]
        (WORK / "in" / f"b{k // BATCH_SIZE:03d}.json").write_text(json.dumps([paper_view(r) for _, r in chunk], ensure_ascii=False))
        for kind, r in chunk:
            meta[r["id"]] = {"kind": kind, "batch": r["batch"]}
    (WORK / "meta.json").write_text(json.dumps(meta))
    print(f"batches {len(old_batches)} catalog {len(cat)} passed {len(passed)} ({len(passed) / len(cat):.1%}) hot {len(hot)} audit {len(audit)} files {(len(todo) + BATCH_SIZE - 1) // BATCH_SIZE}")
    print("thresholds", {t: round(v, 3) for t, v in sc.th.items()})


main()
