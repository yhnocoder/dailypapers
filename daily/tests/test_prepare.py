import json

from daily.prepare import a_cap, chunks, earlier_a, split, survivors


def test_split_balances_parts_and_is_deterministic():
    papers = {f"{i:03d}": {"title": "t", "abstract": "a"} for i in range(160)}
    primary = {pid: ("llm" if int(pid) < 151 else "agent") for pid in papers}
    parts = split(papers, primary, 75, seed="2026-06-01")
    assert {k: len(v) for k, v in parts.items()} == {"agent-0": 9, "llm-0": 51, "llm-1": 51, "llm-2": 49}
    assert parts == split(papers, primary, 75, seed="2026-06-01")


def test_survivors_and_dedup(tmp_path):
    for day, ids in [("2026-06-01", ["a"]), ("2026-06-03", ["b"])]:
        (tmp_path / day).mkdir()
        (tmp_path / day / "final.json").write_text(json.dumps({"order": [{"id": i} for i in ids]}))
    seen = earlier_a(tmp_path, "2026-06-02")
    assert seen == {"a"}
    screen = {
        "papers": [
            {"id": "a", "survive": True, "primary": "llm"},
            {"id": "c", "survive": True, "primary": "agent"},
            {"id": "d", "survive": False, "primary": "llm"},
        ]
    }
    assert survivors(screen, seen) == {"c": "agent"}


def test_caps_and_chunks():
    assert [a_cap(n, 0.2) for n in (1, 4, 5, 15, 75)] == [1, 1, 1, 3, 15]
    assert chunks(list(range(7)), 5) == [[0, 2, 4, 6], [1, 3, 5]]
    assert chunks([], 5) == []
