from daily import check

CFG = {"title_max": 35, "analysis_chars": {"headline": [10, 40], "other": [5, 20]}}


def tier_out(rows, order):
    return {"papers": rows, "order": order}


def test_tier_cap_coverage_and_fields():
    parts = {"llm-0": [{"id": f"p{i}"} for i in range(5)]}
    good = tier_out(
        [{"id": "p0", "tier": "A", "reason": "r0", "title_zh": "t"}]
        + [{"id": f"p{i}", "tier": "B", "reason": f"r{i}", "title_zh": "t", "intro": "i"} for i in range(1, 4)]
        + [{"id": "p4", "tier": "C", "reason": "r4"}],
        ["p0"],
    )
    assert check.check_tier(parts, {"llm-0": good}, 0.2) == []
    two_a = tier_out([dict(r, tier="A") if r["id"] == "p1" else r for r in good["papers"]], ["p0", "p1"])
    assert any("cap 1" in p for p in check.check_tier(parts, {"llm-0": two_a}, 0.2))
    missing = tier_out(good["papers"][:-1], ["p0"])
    assert any("wrongly" in p for p in check.check_tier(parts, {"llm-0": missing}, 0.2))
    same = tier_out([dict(r, reason="same") for r in good["papers"]], ["p0"])
    assert any("repeats" in p for p in check.check_tier(parts, {"llm-0": same}, 0.2))


def card(**kw):
    base = {f: "x" for f in check.CARD_FIELDS} | {
        "id": "p",
        "evidence": "reproducible",
        "verdict": "keep",
        "concerns": ["问题：数字对不上"],
    }
    return base | kw


def test_card_rules():
    assert check.check_card(card(), "p") == []
    assert check.check_card(card(concerns=["没写对照"]), "p")
    assert check.check_card(card(evidence="maybe"), "p")
    assert check.check_card(None, "p")
    assert (
        check.check_card({"id": "p", "placeholder": True, "verdict": "keep", "placeholder_reason": "拦截"}, "p") == []
    )


def test_final_rules():
    final = {"order": [{"id": "a", "reason": "r"}], "B": [{"id": "b", "intro": "i"}], "star": [{"id": "a"}]}
    assert check.check_final(final, ["a", "b"], 60, (0, 4)) == []
    assert check.check_final(final, ["a", "b", "c"], 60, (0, 4))
    assert check.check_final(final | {"star": [{"id": "b"}]}, ["a", "b"], 60, (0, 4))
    assert check.check_final(final, ["a", "b"], 0, (0, 4))


def star(**kw):
    base = {
        "id": "p",
        "title_zh": "一个通顺的标题",
        "analysis": ["一二三四五六七八"],
        "abstract_zh": "",
        "affiliation": "",
        "code": None,
        "star_reasons": ["a", "b"],
        "glossary_new": [],
        "figures": [],
    }
    return base | kw


def test_star_rules():
    assert check.check_star(star(), "p", False, CFG) == []
    assert check.check_star(star(analysis=["太短"]), "p", False, CFG)
    assert check.check_star(star(), "p", True, CFG)
    fig = {"src": "s", "ref": "Figure 1", "caption_zh": "c"}
    assert check.check_star(star(figures=[fig | {"after": 1}]), "p", False, CFG) == []
    assert check.check_star(star(figures=[fig | {"after": 0}]), "p", False, CFG)
    assert check.check_star(star(title_zh="字" * 36), "p", False, CFG)


def test_chars_counts_words_and_ignores_markup():
    assert check.chars("用 ==Vortex== 跑 3 个 [[kv-cache|KV cache]]") == 7


def test_abstracts_and_guide():
    rows = [{"id": "a", "abstract_zh": "中文摘要。", "affiliation": ""}]
    assert check.check_abstracts(rows, ["a"]) == []
    assert check.check_abstracts([rows[0] | {"abstract_zh": "中文,摘要"}], ["a"])
    guide = {"guide": ["[[@a|A]] 和 [[@b|B]]"]}
    assert check.check_guide(guide, ["a"], {"a", "b"}) == []
    assert check.check_guide(guide, ["a", "c"], {"a", "b"})
    assert check.check_guide(guide, ["a"], {"a"})
