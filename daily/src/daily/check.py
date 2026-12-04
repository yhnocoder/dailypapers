import json
import re
from pathlib import Path

from .prepare import a_cap

TIERS = {"A", "B", "C"}
EVIDENCE = {"reproducible", "public_benchmark", "internal_only"}
VERDICTS = {"keep", "demote"}
CARD_FIELDS = [
    "id",
    "new",
    "claim",
    "evidence",
    "benchmarks",
    "baselines",
    "scale",
    "key_result",
    "real_hardware",
    "open_source",
    "concerns",
    "verdict",
    "verdict_reason",
]
STAR_FIELDS = [
    "id",
    "title_zh",
    "analysis",
    "abstract_zh",
    "affiliation",
    "code",
    "star_reasons",
    "glossary_new",
    "figures",
]
SLACK = 0.05
REVIEW_ITEMS = ["title", "numbers", "logic", "figures", "first_person"]
INLINE = re.compile(r"\[\[@?[\w.-]+\|([^\]]+)\]\]|\[\[([\w.-]+)\]\]|\*\*|==")
PAPER_LINK = re.compile(r"\[\[@([\w.]+)\|[^\]]+\]\]")
ASCII_WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+\-_/%]*")
CJK_ASCII_PUNCT = re.compile(r"[一-鿿][,;:?!]|[,;:?!][一-鿿]")


class Problems(list):
    def add(self, where: str, what: str) -> None:
        self.append(f"{where}: {what}")


def read_json(path: Path, problems: Problems):
    if not path.is_file():
        problems.add(path.name, "missing")
        return None
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as e:
        problems.add(path.name, f"invalid JSON ({e})")
        return None


def chars(text: str) -> int:
    plain = INLINE.sub(lambda m: m.group(1) or m.group(2) or "", text)
    words = ASCII_WORD.findall(plain)
    rest = ASCII_WORD.sub("", plain)
    return len(words) + sum(1 for c in rest if not c.isspace())


def check_tier(parts: dict[str, list[dict]], outputs: dict[str, dict | None], share: float) -> Problems:
    problems = Problems()
    reasons: dict[str, str] = {}
    for name, papers in parts.items():
        out = outputs.get(name)
        if out is None:
            problems.add(name, "no output")
            continue
        ids = [p["id"] for p in papers]
        got = {}
        for row in out.get("papers", []):
            if row.get("id") in got:
                problems.add(name, f"{row.get('id')} listed twice")
            got[row.get("id")] = row
        if set(got) != set(ids):
            problems.add(name, f"covers {sorted(set(got) ^ set(ids))} wrongly")
            continue
        a = [i for i in ids if got[i].get("tier") == "A"]
        for pid, row in got.items():
            if row.get("tier") not in TIERS:
                problems.add(name, f"{pid} tier {row.get('tier')!r}")
            if not row.get("reason"):
                problems.add(name, f"{pid} has no reason")
            elif row["reason"] in reasons:
                problems.add(name, f"{pid} repeats the reason of {reasons[row['reason']]}")
            else:
                reasons[row["reason"]] = pid
            if row.get("tier") in ("A", "B") and not row.get("title_zh"):
                problems.add(name, f"{pid} has no title_zh")
            if row.get("tier") == "B" and not row.get("intro"):
                problems.add(name, f"{pid} is B without intro")
        if len(a) > a_cap(len(ids), share):
            problems.add(name, f"{len(a)} A papers, cap {a_cap(len(ids), share)}")
        if sorted(out.get("order", [])) != sorted(a):
            problems.add(name, "order is not exactly the A papers")
    return problems


def check_card(card: dict | None, pid: str) -> Problems:
    problems = Problems()
    if card is None:
        problems.add(pid, "no card")
        return problems
    if card.get("id") != pid:
        problems.add(pid, f"card id {card.get('id')!r}")
    if card.get("placeholder"):
        if card.get("verdict") != "keep" or not card.get("placeholder_reason"):
            problems.add(pid, "placeholder card needs verdict keep and placeholder_reason")
        return problems
    for field in CARD_FIELDS:
        if field not in card:
            problems.add(pid, f"card lacks {field}")
    if card.get("evidence") not in EVIDENCE:
        problems.add(pid, f"evidence {card.get('evidence')!r}")
    if card.get("verdict") not in VERDICTS:
        problems.add(pid, f"verdict {card.get('verdict')!r}")
    for concern in card.get("concerns") or []:
        if not (concern.startswith("未披露：") or concern.startswith("问题：") or concern == "正文无法读取"):
            problems.add(pid, f"concern without 未披露：/问题： prefix: {concern[:30]}")
    if not card.get("claim") and card.get("concerns") != ["正文无法读取"]:
        problems.add(pid, "empty claim")
    return problems


def check_final(final: dict | None, kept: list[str], cap: int, stars: tuple[int, int]) -> Problems:
    problems = Problems()
    if final is None:
        problems.add("final", "no output")
        return problems
    order = [row.get("id") for row in final.get("order", [])]
    b = [row.get("id") for row in final.get("B", [])]
    star = [row.get("id") for row in final.get("star", [])]
    if sorted(order + b) != sorted(kept):
        problems.add("final", f"order + B differ from input: {sorted(set(order + b) ^ set(kept))}")
    if len(order + b) != len(set(order + b)):
        problems.add("final", "duplicate ids")
    if len(order) > cap:
        problems.add("final", f"{len(order)} A papers, cap {cap}")
    for row in final.get("order", []):
        if not row.get("reason"):
            problems.add("final", f"{row.get('id')} has no reason")
    for row in final.get("B", []):
        if not row.get("intro"):
            problems.add("final", f"{row.get('id')} is B without intro")
    if not set(star) <= set(order):
        problems.add("final", f"stars outside A: {sorted(set(star) - set(order))}")
    if not stars[0] <= len(star) <= stars[1]:
        problems.add("final", f"{len(star)} stars, allowed {stars[0]}-{stars[1]}")
    return problems


def check_star(out: dict | None, pid: str, headline: bool, cfg) -> Problems:
    problems = Problems()
    if out is None:
        problems.add(pid, "no deep read")
        return problems
    for field in STAR_FIELDS:
        if field not in out:
            problems.add(pid, f"lacks {field}")
    if out.get("id") != pid:
        problems.add(pid, f"id {out.get('id')!r}")
    title = out.get("title_zh") or ""
    if not title or chars(title) > cfg["title_max"]:
        problems.add(pid, f"title_zh has {chars(title)} chars, max {cfg['title_max']}")
    low, high = cfg["analysis_chars"]["headline" if headline else "other"]
    n = sum(chars(p) for p in out.get("analysis") or [])
    if not low * (1 - SLACK) <= n <= high * (1 + SLACK):
        problems.add(pid, f"analysis has {n} chars, expected {low}-{high} (5% slack)")
    if not 2 <= len(out.get("star_reasons") or []) <= 3:
        problems.add(pid, "star_reasons must have 2-3 items")
    paragraphs = len(out.get("analysis") or [])
    for fig in out.get("figures") or []:
        for field in ("src", "ref", "caption_zh"):
            if not fig.get(field):
                problems.add(pid, f"figure lacks {field}")
        after = fig.get("after")
        if after is not None and not (isinstance(after, int) and 1 <= after <= paragraphs):
            problems.add(pid, f"figure {fig.get('ref')} after={after!r}, must be 1..{paragraphs}")
    for term in out.get("glossary_new") or []:
        if not all(term.get(k) for k in ("id", "term", "def")):
            problems.add(pid, f"glossary_new entry incomplete: {term}")
    return problems


def check_review(review: dict | None, pid: str) -> Problems:
    problems = Problems()
    if review is None:
        problems.add(pid, "no review")
        return problems
    for item in REVIEW_ITEMS:
        entry = review.get(item)
        if not isinstance(entry, dict) or entry.get("ok") not in (True, False) or not entry.get("note"):
            problems.add(pid, f"review item {item} must be {{ok, note}}")
    if not isinstance(review.get("core_claim_holds"), bool):
        problems.add(pid, "review lacks core_claim_holds")
    return problems


def check_abstracts(rows: list[dict], ids: list[str]) -> Problems:
    problems = Problems()
    got = {}
    for row in rows:
        got[row.get("id")] = row
    if set(got) != set(ids):
        problems.add("abstracts", f"cover {sorted(set(got) ^ set(ids))} wrongly")
    for pid, row in got.items():
        text = row.get("abstract_zh") or ""
        if not text:
            problems.add(pid, "empty abstract_zh")
        elif CJK_ASCII_PUNCT.search(text):
            problems.add(pid, "half-width punctuation next to Chinese text")
        if "affiliation" not in row:
            problems.add(pid, "lacks affiliation")
    return problems


def check_guide(guide: dict | None, stars: list[str], listed: set[str]) -> Problems:
    problems = Problems()
    if guide is None or not guide.get("guide"):
        problems.add("guide", "missing")
        return problems
    text = "\n".join(guide["guide"])
    linked = set(PAPER_LINK.findall(text))
    for pid in stars:
        if pid not in linked:
            problems.add("guide", f"star {pid} is not mentioned")
    for pid in sorted(linked - listed):
        problems.add("guide", f"links {pid}, which is not in today's A list")
    return problems
