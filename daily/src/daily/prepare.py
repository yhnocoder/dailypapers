import json
import math
import random
from pathlib import Path


def earlier_a(daily_dir: Path, batch: str) -> set[str]:
    seen: set[str] = set()
    for final in sorted(daily_dir.glob("*/final.json")):
        if final.parent.name < batch:
            seen |= {row["id"] for row in json.loads(final.read_text())["order"]}
    return seen


def survivors(screen: dict, exclude: set[str]) -> dict[str, str]:
    return {row["id"]: row["primary"] for row in screen["papers"] if row["survive"] and row["id"] not in exclude}


def split(papers: dict[str, dict], primary: dict[str, str], size: int, seed: str) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for pid in sorted(primary):
        p = papers[pid]
        groups.setdefault(primary[pid], []).append(
            {
                "id": pid,
                "title": p["title"],
                "abstract": p["abstract"],
                "comment": p.get("comment") or "",
                "topic": primary[pid],
            }
        )
    rng = random.Random(seed)
    parts: dict[str, list[dict]] = {}
    for topic in sorted(groups):
        items = groups[topic]
        rng.shuffle(items)
        k = math.ceil(len(items) / size)
        n = math.ceil(len(items) / k)
        for j in range(k):
            parts[f"{topic}-{j}"] = items[j * n : (j + 1) * n]
    return parts


def a_cap(n: int, share: float) -> int:
    return max(1, int(n * share + 1e-9))


def chunks(items: list, size: int) -> list[list]:
    k = math.ceil(len(items) / size) if items else 0
    return [items[j::k] for j in range(k)]
