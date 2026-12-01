# star_in.py <topic> <WORK> <batch> <headline_id> <id> [<id> ...]   writes WORK/star/<id>.in.json
import json, os, sys
topic, W, batch, head, *ids = sys.argv[1:]
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = {p["id"]: p for p in json.load(open(f"{R}/data/papers/{batch}.json"))["papers"]}
t = json.load(open(f"{R}/topics/{topic}.json"))
must = json.load(open(f"{W}/selection.json")).get("must", {})
os.makedirs(f"{W}/star", exist_ok=True)
for i in ids:
    p = P[i]; tag = must.get(i) or p["tags"][topic]
    d = {k: p[k] for k in ("id", "title", "authors", "cat", "cats", "comment", "abstract", "code", "title_zh", "summary_zh", "affiliation")}
    name = next(x["name"] for x in t["directions"] if x["code"] == tag["direction"])
    d.update(topic=topic, direction=f"{tag['direction']} {name}", score=tag["score"], headline=(i == head), abstract_zh="")
    json.dump(d, open(f"{W}/star/{i}.in.json", "w"), ensure_ascii=False, indent=1)
    print(i, d["direction"], "headline" if i == head else "")
