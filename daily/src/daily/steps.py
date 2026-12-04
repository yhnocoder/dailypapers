import json
import shutil
import subprocess
import time
from pathlib import Path

from . import check
from .config import Config
from .prepare import a_cap, chunks, earlier_a, split, survivors

STEPS = ["tier", "card", "final", "star", "review", "abstract", "guide"]
RECORD = {
    "tier": "tier.json",
    "card": "cards.json",
    "final": "final.json",
    "star": "star",
    "review": "review",
    "abstract": "abstracts.json",
    "guide": "guide.json",
}


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def load(path: Path):
    return json.loads(path.read_text())


class Run:
    def __init__(self, cfg: Config, batch: str, work: Path):
        self.cfg = cfg
        self.batch = batch
        self.work = work.resolve()
        self.data = cfg.batch_dir(batch)

    def need(self, step: str) -> Path:
        path = self.data / RECORD[step]
        if not path.exists():
            raise SystemExit(f"step {step} has not passed `daily check {step}` yet ({path} missing)")
        return path

    def screen(self) -> dict:
        path = self.data / "screen.json"
        if not path.exists():
            raise SystemExit(f"{path} missing: run `daily pull {self.batch}` (or `daily screen {self.batch}`) first")
        return load(path)

    def papers(self) -> dict[str, dict]:
        return {p["id"]: p for p in load(self.work / "papers.json")}

    def prepare(self, content: dict[str, dict]) -> dict:
        screen = self.screen()
        excluded = earlier_a(self.cfg.root / "data" / "daily", self.batch)
        primary = survivors(screen, excluded)
        missing = sorted(set(primary) - set(content))
        if missing:
            raise SystemExit(f"catalog has no content for {missing[:5]}… ({len(missing)})")
        parts = split(content, primary, self.cfg["split_size"], seed=self.batch)
        for old in (self.work / "split").glob("*.json"):
            old.unlink()
        for name, items in parts.items():
            dump(self.work / "split" / f"{name}.json", items)
        dump(self.work / "papers.json", [content[i] for i in sorted(primary)])
        dump(
            self.data / "papers.json",
            [{"id": i, "title": content[i]["title"], "topic": primary[i]} for i in sorted(primary)],
        )
        return {
            "survivors": len(primary),
            "excluded_seen": len(excluded & {r["id"] for r in screen["papers"]}),
            "parts": {name: len(items) for name, items in parts.items()},
        }

    def parts(self) -> dict[str, list[dict]]:
        return {p.stem: load(p) for p in sorted((self.work / "split").glob("*.json"))}

    def a_ids(self) -> list[str]:
        tier = load(self.need("tier"))
        return [pid for part in tier["order"].values() for pid in part]

    def fetch_pdfs(self, ids: list[str]) -> list[str]:
        folder = self.work / "pdf"
        folder.mkdir(parents=True, exist_ok=True)
        failed = []
        for pid in ids:
            text = folder / f"{pid}.txt"
            if text.exists() and text.stat().st_size > 2000:
                continue
            pdf = folder / f"{pid}.pdf"
            for attempt in range(3):
                result = subprocess.run(["curl", "-sSL", "-o", str(pdf), f"https://arxiv.org/pdf/{pid}"])
                if result.returncode == 0 and pdf.exists() and pdf.read_bytes()[:4] == b"%PDF":
                    break
                time.sleep(5 * (attempt + 1))
            subprocess.run(["pdftotext", "-layout", str(pdf), str(text)], capture_output=True)
            if not text.exists() or text.stat().st_size <= 2000:
                failed.append(pid)
            time.sleep(2)
        return failed

    def kept(self) -> list[str]:
        cards = load(self.need("card"))
        return [pid for pid in self.a_ids() if cards[pid].get("verdict") == "keep"]

    def stars(self) -> list[str]:
        return [row["id"] for row in load(self.need("final"))["star"]]

    def live_stars(self) -> list[str]:
        dropped = self.dropped()
        return [pid for pid in self.stars() if pid not in dropped]

    def dropped(self) -> dict[str, str]:
        path = self.data / "dropped.json"
        return load(path) if path.exists() else {}

    def inputs(self, step: str) -> dict:
        if step == "card":
            ids = self.a_ids()
            failed = self.fetch_pdfs(ids)
            return {"papers": len(ids), "pdf_failed": failed}
        if step == "final":
            tier = load(self.need("tier"))["papers"]
            cards = load(self.need("card"))
            papers = self.papers()
            rows = []
            for pid in self.kept():
                p = papers[pid]
                rows.append(
                    {
                        "id": pid,
                        "title": p["title"],
                        "abstract": p["abstract"],
                        "topic": tier[pid]["topic"],
                        "tier_reason": tier[pid]["reason"],
                        "card": cards[pid],
                    }
                )
            dump(self.work / "final_in.json", rows)
            return {"papers": len(rows)}
        if step == "star":
            final = load(self.need("final"))
            cards = load(self.need("card"))
            papers = self.papers()
            for k, row in enumerate(final["star"]):
                pid = row["id"]
                p = papers[pid]
                dump(
                    self.work / "star" / f"{pid}.in.json",
                    {
                        "id": pid,
                        "title": p["title"],
                        "abstract": p["abstract"],
                        "batch": self.batch,
                        "headline": k == 0,
                        "star_reason": row["reason"],
                        "card": cards[pid],
                        "pdf_text": str(self.work / "pdf" / f"{pid}.txt"),
                    },
                )
            return {"stars": len(final["star"])}
        if step == "abstract":
            ids = [row["id"] for row in load(self.need("final"))["order"]]
            papers = self.papers()
            rows = [
                {
                    "id": i,
                    "title": papers[i]["title"],
                    "abstract": papers[i]["abstract"],
                    "pdf": str(self.work / "pdf" / f"{i}.txt"),
                }
                for i in ids
            ]
            for old in (self.work / "abs_in").glob("*.json"):
                old.unlink()
            for k, chunk in enumerate(chunks(rows, self.cfg["abstract_batch"])):
                dump(self.work / "abs_in" / f"a{k}.json", chunk)
            return {"papers": len(rows)}
        if step in ("tier", "review", "guide"):
            return {}
        raise SystemExit(f"unknown step {step}")

    def jobs(self, step: str, missing_only: bool) -> list[dict]:
        w = self.work
        jobs = []
        if step == "tier":
            scope = scope_text(self.cfg)
            for name, items in self.parts().items():
                out = w / "tier" / f"{name}.json"
                cap = a_cap(len(items), self.cfg["tier_a_share"])
                jobs.append(
                    {
                        "label": f"tier {name}",
                        "out": str(out),
                        "task": (
                            f"输入文件 {w / 'split' / f'{name}.json'}"
                            f"（{len(items)} 篇，主 topic 是 {items[0]['topic']}），"
                            f"A 档上限 {cap} 篇。输出写到 {out}。范围说明：\n{scope}"
                        ),
                    }
                )
        elif step == "card":
            ids = self.a_ids()
            for k, group in enumerate(chunks(ids, self.cfg["card_batch"])):
                files = ", ".join(f"{pid}: {w / 'pdf' / f'{pid}.txt'}" for pid in group)
                jobs.append(
                    {
                        "label": f"card {k}",
                        "out": [str(w / "cards" / f"{pid}.json") for pid in group],
                        "task": f"论文和 PDF 文本：{files}。卡片写到目录 {w / 'cards'}。",
                    }
                )
        elif step == "final":
            jobs.append(
                {
                    "label": "final",
                    "out": str(w / "final.json"),
                    "task": f"输入文件 {w / 'final_in.json'}，输出写到 {w / 'final.json'}。"
                    f"A 档上限 {self.cfg['a_cap']} 篇，⭐ {self.cfg['stars'][0]}–{self.cfg['stars'][1]} 篇。",
                }
            )
        elif step == "star":
            for pid in self.live_stars():
                jobs.append(
                    {
                        "label": f"star {pid}",
                        "out": str(w / "star" / f"{pid}.out.json"),
                        "task": f"输入文件 {w / 'star' / f'{pid}.in.json'}，"
                        f"输出写到 {w / 'star' / f'{pid}.out.json'}。",
                    }
                )
        elif step == "review":
            for pid in self.live_stars():
                jobs.append(
                    {
                        "label": f"review {pid}",
                        "out": str(w / "star" / f"{pid}.review.json"),
                        "task": f"精读稿 {w / 'star' / f'{pid}.out.json'}，输入 {w / 'star' / f'{pid}.in.json'}"
                        f"（含 PDF 文本路径），审阅结果写到 {w / 'star' / f'{pid}.review.json'}。",
                    }
                )
        elif step == "abstract":
            for path in sorted((w / "abs_in").glob("*.json")):
                out = w / "abs" / path.name
                jobs.append(
                    {"label": f"abstract {path.stem}", "out": str(out), "task": f"输入文件 {path}，输出写到 {out}。"}
                )
        else:
            raise SystemExit(f"step {step} has no agent jobs")
        if missing_only:
            jobs = [j for j in jobs if not all(Path(o).exists() for o in as_list(j["out"]))]
        return jobs

    def check(self, step: str) -> check.Problems:
        w = self.work
        cfg = self.cfg
        if step == "tier":
            parts = self.parts()
            problems = check.Problems()
            outputs = {name: check.read_json(w / "tier" / f"{name}.json", problems) for name in parts}
            problems += check.check_tier(parts, outputs, cfg["tier_a_share"])
            if not problems:
                merged = {"papers": {}, "order": {}}
                for name, out in outputs.items():
                    topic = parts[name][0]["topic"]
                    for row in out["papers"]:
                        merged["papers"][row["id"]] = {k: v for k, v in row.items() if k != "id"} | {"topic": topic}
                    merged["order"][name] = out["order"]
                dump(self.data / "tier.json", merged)
            return problems
        if step == "card":
            problems = check.Problems()
            cards = {}
            for pid in self.a_ids():
                path = w / "cards" / f"{pid}.json"
                card = check.read_json(path, problems) if path.exists() else None
                problems += check.check_card(card, pid)
                cards[pid] = card
            if not problems:
                dump(self.data / "cards.json", cards)
            return problems
        if step == "final":
            problems = check.Problems()
            final = check.read_json(w / "final.json", problems)
            problems += check.check_final(final, self.kept(), cfg["a_cap"], tuple(cfg["stars"]))
            if not problems:
                dump(self.data / "final.json", final)
            return problems
        if step == "star":
            problems = check.Problems()
            live = self.live_stars()
            for pid in live:
                out = check.read_json(w / "star" / f"{pid}.out.json", problems)
                problems += check.check_star(out, pid, self.written_as_headline(pid), cfg)
            if not problems:
                folder = self.data / "star"
                if folder.exists():
                    shutil.rmtree(folder)
                for pid in live:
                    dump(folder / f"{pid}.json", load(w / "star" / f"{pid}.out.json"))
            return problems
        if step == "review":
            problems = check.Problems()
            for pid in self.live_stars():
                review = check.read_json(w / "star" / f"{pid}.review.json", problems)
                problems += check.check_review(review, pid)
            if not problems:
                folder = self.data / "review"
                for pid in self.live_stars():
                    dump(folder / f"{pid}.json", load(w / "star" / f"{pid}.review.json"))
            return problems
        if step == "abstract":
            problems = check.Problems()
            rows = []
            for path in sorted((w / "abs_in").glob("*.json")):
                out = check.read_json(w / "abs" / path.name, problems)
                if out is not None:
                    rows += out
            ids = [row["id"] for row in load(self.need("final"))["order"]]
            problems += check.check_abstracts(rows, ids)
            if not problems:
                order = {pid: k for k, pid in enumerate(ids)}
                dump(self.data / "abstracts.json", sorted(rows, key=lambda r: order[r["id"]]))
            return problems
        if step == "guide":
            problems = check.Problems()
            guide = check.read_json(w / "guide.json", problems)
            listed = {row["id"] for row in load(self.need("final"))["order"]}
            problems += check.check_guide(guide, self.live_stars(), listed)
            if not problems:
                dump(self.data / "guide.json", guide)
            return problems
        raise SystemExit(f"unknown step {step}")

    def written_as_headline(self, pid: str) -> bool:
        path = self.work / "star" / f"{pid}.in.json"
        if path.exists():
            return bool(load(path)["headline"])
        return pid == self.stars()[0]

    def drop_star(self, pid: str, reason: str) -> None:
        if pid not in self.stars():
            raise SystemExit(f"{pid} is not a nominated star")
        dropped = self.dropped()
        dropped[pid] = reason
        dump(self.data / "dropped.json", dropped)
        star = self.data / "star" / f"{pid}.json"
        if star.exists():
            star.unlink()

    def placeholder_card(self, pid: str, reason: str) -> None:
        if pid not in self.a_ids():
            raise SystemExit(f"{pid} is not an A paper")
        dump(
            self.work / "cards" / f"{pid}.json",
            {"id": pid, "placeholder": True, "placeholder_reason": reason, "verdict": "keep", "concerns": []},
        )


def as_list(x) -> list:
    return x if isinstance(x, list) else [x]


def scope_text(cfg: Config) -> str:
    questions = cfg.questions()["recall"]
    lines = []
    for topic in cfg.topics:
        q = questions[topic["id"]]
        lines.append(
            f"- {topic['name']}：{q['instructions']} 收：{q['criteria']['true']}。不收：{q['criteria']['false']}。"
        )
    return "\n".join(lines)
