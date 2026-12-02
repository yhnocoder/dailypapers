import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMON = json.loads((ROOT / "config/_common.json").read_text())
VOCAB = {t: {x["id"] for x in json.loads((ROOT / f"config/{t}.json").read_text())["tags"]} for t in COMMON["topics"]}
ENUMS = {"type": COMMON["type_tags"], "real_env": COMMON["real_env"], "baseline": COMMON["baseline"], "scale_ok": COMMON["scale_ok"]}


def problems(inp: Path, out: Path) -> list[str]:
    ids = [p["id"] for p in json.loads(inp.read_text())]
    try:
        rows = json.loads(out.read_text())
    except Exception as e:
        return [f"invalid JSON: {e}"]
    errs = []
    if not isinstance(rows, list):
        return ["top level must be an array"]
    got = [r.get("id") for r in rows]
    if got != ids:
        missing = [i for i in ids if i not in got]
        extra = [i for i in got if i not in ids]
        errs.append(f"ids differ from input order: missing {missing[:10]} extra {extra[:10]}")
    for r in rows:
        pid = r.get("id")
        for k, allowed in ENUMS.items():
            if r.get(k) not in allowed:
                errs.append(f"{pid}: {k}={r.get(k)!r} not in {allowed}")
        topics = r.get("topics")
        if not isinstance(topics, dict):
            errs.append(f"{pid}: topics must be an object")
            continue
        for t, v in topics.items():
            if t not in VOCAB:
                errs.append(f"{pid}: unknown topic {t}")
                continue
            s = v.get("score")
            if not isinstance(s, (int, float)) or not 0 <= s <= 1:
                errs.append(f"{pid}/{t}: bad score {s!r}")
            for k in ("tags", "suggest"):
                if not isinstance(v.get(k, []), list) or not all(isinstance(x, str) for x in v.get(k, [])):
                    errs.append(f"{pid}/{t}: {k} must be a list of strings")
            if not isinstance(v.get("tags", []), list):
                continue
            bad = [x for x in v.get("tags", []) if x not in VOCAB[t]]
            if bad:
                errs.append(f"{pid}/{t}: tags not in vocabulary {bad}")
            if len(v.get("tags", [])) > 3:
                errs.append(f"{pid}/{t}: more than 3 tags")
    return errs


if __name__ == "__main__":
    errs = problems(Path(sys.argv[1]), Path(sys.argv[2]))
    print("\n".join(errs) if errs else "OK")
    sys.exit(1 if errs else 0)
