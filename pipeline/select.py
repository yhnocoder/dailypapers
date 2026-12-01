"""Pick what an issue shows: the top `issue_cap` related papers, the rest folded.

  python3 pipeline/select.py topics/<topic>.json WORK <batch> [<batch> ...] [--must <id>[:<direction>] ...]

Writes WORK/selection.json:
  shown        ids shown in full (Chinese abstract), at most `issue_cap`, best first
  others       related papers that did not make the cut (shown folded, one line each)
  star_hint    shown papers Sonnet nominated for ⭐ (the main session decides)
and WORK/abstract_in.json: [{id, title, abstract}] of the shown papers, for the abstract agents.

--must puts a pool paper into `shown` whatever its score (a retrospective issue is published for
the sake of one paper; like a boost, the choice is the editor's, not the scorer's). A paper without a
usable tag for the topic needs a direction code (`<id>:<code>`) and gets the topic's `min_score`.
These papers are recorded in selection.json as `must`: {id: {direction, score}} for assemble.py.

Related = tagged for the topic with score ≥ `min_score` (topic config, default 0.45); weaker tags
are listed with the excluded papers.
Ranking = topic score + a small heat bonus (HF upvotes, HN points from the latest heat snapshot,
capped at +0.15; only for the batch's own arXiv papers, not for HF / HN extras). Diversity: first the best paper of each direction that scores ≥ 0.45 (at most
half of the slots), then the remaining slots by ranking.
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heat import latest  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_SCORE = 0.45  # a tagged paper counts as related only from this score on (topic config: `min_score`)


def heat_bonus(h):
    if not h:
        return 0.0
    hf = (h.get("hf") or {}).get("upvotes", 0)
    hn = max((x.get("points", 0) for x in h.get("hn", [])), default=0)
    return min(0.15, 0.04 * math.log2(1 + hf / 5) + 0.04 * math.log2(1 + hn / 20))


def main(topic_path, work, *args):
    batches, must, it = [], {}, iter(args)
    for a in it:
        if a == "--must":
            i, _, d = next(it).partition(":")
            must[i] = d
        else:
            batches.append(a)
    t = json.load(open(os.path.join(ROOT, topic_path)))
    tid, cap = t["id"], t["issue_cap"]
    min_score = t.get("min_score", MIN_SCORE)
    heat = latest().get("papers", {})
    rel, seen, forced = [], set(), {}
    codes = {d["code"] for d in t["directions"]}
    for b in batches:
        for p in json.load(open(os.path.join(ROOT, "data", "papers", f"{b}.json")))["papers"]:
            if p["id"] in must and p["id"] not in seen:
                tag = dict(p["tags"].get(tid) or {"score": min_score, "star_candidate": False})
                tag["direction"] = must[p["id"]] or tag.get("direction")
                tag["score"] = max(tag["score"], min_score)
                if tag["direction"] not in codes:
                    sys.exit(f"{p['id']} has no direction for {tid}: pass --must {p['id']}:<code>")
                p["tags"][tid] = tag
                forced[p["id"]] = {"direction": tag["direction"], "score": tag["score"]}
            if tid in p["tags"] and p["tags"][tid]["score"] >= min_score and p["id"] not in seen:
                seen.add(p["id"])
                tag = p["tags"][tid]
                rel.append({"id": p["id"], "title": p["title"], "abstract": p["abstract"], "dir": tag["direction"],
                            "score": tag["score"], "star": tag["star_candidate"],
                            # HF / HN extras are in the pool *because* they are hot; most are older papers.
                            # Only the batch's own arXiv papers get the heat bonus, extras compete on score.
                            "rank": tag["score"] + (heat_bonus(heat.get(p["id"])) if "arxiv" in p["src"] else 0)})
    if set(must) - set(forced):
        sys.exit(f"--must: not in the pool of {batches}: {sorted(set(must) - set(forced))}")
    rel.sort(key=lambda x: -x["rank"])
    pick = [x for x in rel if x["id"] in forced]
    dirs = {x["dir"] for x in pick}
    for x in rel:
        if len(pick) >= cap // 2:
            break
        if x not in pick and x["dir"] not in dirs and x["dir"] != "Z" and x["score"] >= 0.45:
            dirs.add(x["dir"])
            pick.append(x)
    for x in rel:
        if len(pick) >= cap:
            break
        if x not in pick:
            pick.append(x)
    pick.sort(key=lambda x: -x["rank"])
    shown = [x["id"] for x in pick]
    sel = {"topic": tid, "batches": list(batches), "shown": shown,
           "others": [x["id"] for x in rel if x["id"] not in shown],
           "star_hint": [x["id"] for x in pick if x["star"]]}
    if forced:
        sel["must"] = {i: forced[i] for i in must}
    os.makedirs(work, exist_ok=True)
    json.dump(sel, open(os.path.join(work, "selection.json"), "w"), ensure_ascii=False, indent=1)
    json.dump([{k: x[k] for k in ("id", "title", "abstract")} for x in pick],
              open(os.path.join(work, "abstract_in.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{tid} {batches}: {len(rel)} related → {len(shown)} shown, {len(sel['others'])} folded; "
          f"star hints {sel['star_hint']}")
    for x in pick:
        print(f"  {x['rank']:.2f} ({x['score']:.2f}) {x['dir']} {'★' if x['star'] else ' '} {x['id']} {x['title'][:70]}"
              + ("  ← must" if x["id"] in forced else ""))


if __name__ == "__main__":
    main(*sys.argv[1:])
