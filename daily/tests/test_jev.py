import pytest

from daily.jev import Jev, RequestCapExceeded
from daily.screen import primary, screen, survives

QUESTIONS = {"recall": {"llm": {}, "agent": {}}, "demotion": {"industry": {}}}


def fake(answers):
    calls = []

    def transport(url, body, headers):
        import json

        payload = json.loads(body)
        calls.append(payload)
        pid = payload["state"]["paper"]["title"]
        names = list(payload["questions"])
        values = answers[pid]
        if isinstance(values, Exception):
            raise values
        return {"answers": {n: {"noul": values.get(n, 0.0)} for n in names}, "usage": {"input_tokens": 10}}

    return transport, calls


def paper(pid):
    return {"id": pid, "title": pid, "abstract": "a", "comment": "c"}


def test_screen_keeps_relevant_and_not_demoted():
    transport, calls = fake(
        {
            "p1": {"llm": 0.9, "agent": 0.1, "industry": 0.1},
            "p2": {"llm": 0.2, "agent": 0.1},
            "p3": {"llm": 0.3, "agent": 0.8, "industry": 0.7},
        }
    )
    jev = Jev("u", "m", 100, key="k", transport=transport)
    result = screen([paper("p1"), paper("p2"), paper("p3")], jev, QUESTIONS, 0.25, 0.5)
    rows = {r["id"]: r for r in result["papers"]}
    assert rows["p1"]["survive"] and rows["p1"]["primary"] == "llm"
    assert not rows["p2"]["survive"] and rows["p2"]["demotion"] is None
    assert not rows["p3"]["survive"] and rows["p3"]["primary"] == "agent"
    assert result["counts"] == {"papers": 3, "relevant": 2, "survivors": 1}
    demotion_calls = [c for c in calls if "industry" in c["questions"]]
    assert {c["state"]["paper"]["title"] for c in demotion_calls} == {"p1", "p3"}
    assert all("comment" in c["state"]["paper"] for c in demotion_calls)


def test_retries_then_records_failure():
    transport, _ = fake({"p1": OSError("down")})
    jev = Jev("u", "m", 100, key="k", transport=transport, retries=3, backoff=0)
    assert jev.ask_all([paper("p1")], {"llm": {}}, with_comment=False) == {}
    assert jev.usage()["failed"] == ["p1"] and jev.requests == 3


def test_request_cap_stops_the_run():
    transport, _ = fake({f"p{i}": {"llm": 0.5} for i in range(5)})
    jev = Jev("u", "m", 3, concurrency=1, key="k", transport=transport)
    with pytest.raises(RequestCapExceeded):
        jev.ask_all([paper(f"p{i}") for i in range(5)], {"llm": {}}, with_comment=False)


def test_missing_key_refuses(monkeypatch):
    monkeypatch.delenv("JEV_API_KEY", raising=False)
    with pytest.raises(SystemExit):
        Jev("u", "m", 1)


def test_primary_and_survives_edges():
    assert primary({"b": 0.5, "a": 0.5}) == "a"
    assert not survives({"a": 0.25}, {"x": 0.0}, 0.25, 0.5)
    assert not survives({"a": 0.3}, {"x": 0.5}, 0.25, 0.5)
    assert survives({"a": 0.3}, {"x": 0.49}, 0.25, 0.5)
