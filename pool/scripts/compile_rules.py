import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def compile_rules() -> str:
    common = json.loads((ROOT / "config/_common.json").read_text())
    parts = [(ROOT / "prompts/classify.md").read_text(), "\n# Topic scopes and tag vocabularies\n"]
    for topic in common["topics"]:
        cfg = json.loads((ROOT / f"config/{topic}.json").read_text())
        parts.append((ROOT / f"prompts/scope/{topic}.md").read_text())
        parts.append(f"\nTag vocabulary for `{topic}` (id — name: definition):\n")
        parts.extend(f"- `{t['id']}` — {t['name']}: {t['def_zh']}" for t in cfg["tags"])
        parts.append("")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(compile_rules())
