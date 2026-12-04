from .jev import Jev


def primary(recall: dict[str, float]) -> str:
    return max(sorted(recall), key=lambda topic: recall[topic])


def survives(recall: dict[str, float] | None, demotion: dict[str, float] | None, recall_min: float, demote_at: float):
    if not recall or max(recall.values()) <= recall_min:
        return False
    return demotion is not None and max(demotion.values()) < demote_at


def screen(papers: list[dict], jev: Jev, questions: dict, recall_min: float, demote_at: float) -> dict:
    recall = jev.ask_all(papers, questions["recall"], with_comment=False)
    relevant = [p for p in papers if p["id"] in recall and max(recall[p["id"]].values()) > recall_min]
    demotion = jev.ask_all(relevant, questions["demotion"], with_comment=True)
    rows = []
    for paper in papers:
        pid = paper["id"]
        r, d = recall.get(pid), demotion.get(pid)
        rows.append(
            {
                "id": pid,
                "recall": r,
                "demotion": d,
                "primary": primary(r) if r else None,
                "survive": survives(r, d, recall_min, demote_at),
            }
        )
    return {
        "questions": questions.get("version"),
        "counts": {
            "papers": len(papers),
            "relevant": len(relevant),
            "survivors": sum(row["survive"] for row in rows),
        },
        "jev": jev.usage(),
        "papers": rows,
    }
