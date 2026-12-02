import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
WORK = Path(sys.argv[1])
DEST = Path(sys.argv[2])
RUN_ID = sys.argv[3]
MODEL = "claude-sonnet-5-5"
COMMON = json.loads((ROOT / "config/_common.json").read_text())
CFG = {t: json.loads((ROOT / f"config/{t}.json").read_text()) for t in COMMON["topics"]}
LINK = re.compile(r"(github\.com|gitlab\.com|huggingface\.co|hf\.co)/", re.I)
WEIGHT = re.compile(r"(weights?|checkpoints?|models?) (are |is )?(publicly )?(available|released)|huggingface\.co/(?!datasets)", re.I)
DATA = re.compile(r"(dataset|data|benchmark)s? (is |are |will be )?(publicly )?(available|released)|huggingface\.co/datasets", re.I)


def opens(p):
    text = f"{p.get('abstract') or ''} {p.get('comment') or ''}"
    return bool(LINK.search(text)), bool(DATA.search(text)), bool(WEIGHT.search(text))


def main():
    now = datetime.now(UTC).replace(microsecond=0)
    papers, topics = [], []
    for out in sorted((WORK / "out").glob("b*.json")):
        inp = {p["id"]: p for p in json.loads((WORK / "in" / out.name).read_text())}
        for r in json.loads(out.read_text()):
            code, data, weights = opens(inp[r["id"]])
            papers.append({"id": r["id"], "version": 1, "common_rules": COMMON["common_rules"], "topics_judged": COMMON["topics"], "type_tag": r["type"], "real_env": r["real_env"], "baseline": r["baseline"], "scale_ok": r["scale_ok"], "open_code": code, "open_data": data, "open_weights": weights, "known_authors": [], "model": MODEL, "run_id": RUN_ID, "created_at": now})
            for t, v in r["topics"].items():
                topics.append({"id": r["id"], "version": 1, "topic": t, "rules_version": CFG[t]["rules_version"], "taxonomy_version": CFG[t]["taxonomy_version"], "score": round(float(v["score"]), 2), "tags": v.get("tags", []), "suggested_tags": v.get("suggest", []), "star_candidate": bool(v.get("star")), "star_why": v.get("why") or None, "model": MODEL, "run_id": RUN_ID, "created_at": now})
    ts = pa.timestamp("s", tz="UTC")
    paper_schema = pa.schema([("id", pa.string()), ("version", pa.int32()), ("common_rules", pa.string()), ("topics_judged", pa.list_(pa.string())), ("type_tag", pa.string()), ("real_env", pa.string()), ("baseline", pa.string()), ("scale_ok", pa.string()), ("open_code", pa.bool_()), ("open_data", pa.bool_()), ("open_weights", pa.bool_()), ("known_authors", pa.list_(pa.string())), ("model", pa.string()), ("run_id", pa.string()), ("created_at", ts)])
    topic_schema = pa.schema([("id", pa.string()), ("version", pa.int32()), ("topic", pa.string()), ("rules_version", pa.string()), ("taxonomy_version", pa.string()), ("score", pa.float32()), ("tags", pa.list_(pa.string())), ("suggested_tags", pa.list_(pa.string())), ("star_candidate", pa.bool_()), ("star_why", pa.string()), ("model", pa.string()), ("run_id", pa.string()), ("created_at", ts)])
    screen = json.loads((WORK / "screen.json").read_text())
    for r in screen["rows"]:
        r.pop("batch", None)
        r["model_version"] = RUN_ID
        r["created_at"] = now
    screen_schema = pa.schema([("id", pa.string()), ("version", pa.int32()), ("topic", pa.string()), ("model_version", pa.string()), ("score", pa.float32()), ("passed", pa.bool_()), ("audited", pa.bool_()), ("created_at", ts)])
    for sub, rows, schema in (("labels/paper", papers, paper_schema), ("labels/topic", topics, topic_schema), ("screen", screen["rows"], screen_schema)):
        (DEST / sub).mkdir(parents=True, exist_ok=True)
        pq.write_table(pa.Table.from_pylist(rows, schema=schema), DEST / sub / f"{RUN_ID}.parquet")
    print(f"paper {len(papers)} topic {len(topics)} screen {len(screen['rows'])}")


main()
