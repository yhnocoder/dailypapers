import datetime
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/eval/paper_signals.json"
POOLS = "2026-0[1-6]-*.json"
MIN_SCORE = 0.45
HF_FIRST, HF_LAST = datetime.date(2026, 1, 1), datetime.date(2026, 7, 31)


def get(url):
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dailypapers-eval"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            print("retry", url[:80], e, file=sys.stderr)
            time.sleep(3 * (attempt + 1))
    raise SystemExit(f"giving up on {url}")


def relevant_ids():
    ids = set()
    for f in sorted((ROOT / "data/papers").glob(POOLS)):
        for p in json.load(open(f))["papers"]:
            if any(v.get("score", 0) >= MIN_SCORE for v in p["tags"].values()):
                ids.add(p["id"])
    return sorted(ids)


def openalex_cites(ids):
    cites = {}
    for k in range(0, len(ids), 50):
        chunk = set(ids[k : k + 50])
        url = (
            "https://api.openalex.org/works?per-page=50&select=ids,doi,cited_by_count,locations&filter=doi:"
            + "|".join("10.48550/arxiv." + i for i in sorted(chunk))
        )
        for w in get(url)["results"]:
            for i in set(re.findall(r"(\d{4}\.\d{4,5})", json.dumps(w))) & chunk:
                cites[i] = w["cited_by_count"]
        time.sleep(0.15)
    return cites


def hf_upvotes():
    up = {}
    d = HF_FIRST
    while d <= HF_LAST:
        for x in get(f"https://huggingface.co/api/daily_papers?date={d.isoformat()}&limit=100"):
            pid = x["paper"]["id"]
            up[pid] = max(up.get(pid, 0), x["paper"].get("upvotes", 0))
        time.sleep(0.3)
        d += datetime.timedelta(1)
    return up


def main():
    ids = relevant_ids()
    cites = openalex_cites(ids)
    up = hf_upvotes()
    papers = {i: {"cites": cites.get(i), "hf": up.get(i, 0)} for i in ids}
    today = datetime.date.today().isoformat()
    doc = {
        "_note": f"OpenAlex cited_by_count 与 HF Daily 最高点赞，{today} 抓取；hf=0 表示没上 HF Daily。",
        "fetched": today,
        "papers": papers,
    }
    json.dump(doc, open(OUT, "w"), separators=(",", ":"), sort_keys=True)
    print(f"{len(ids)} papers, {sum(v is not None for v in cites.values())} with OpenAlex cites")


if __name__ == "__main__":
    main()
