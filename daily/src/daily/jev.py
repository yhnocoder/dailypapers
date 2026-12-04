import json
import os
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor

KEY_ENV = "JEV_API_KEY"


class RequestCapExceeded(SystemExit):
    pass


Transport = Callable[[str, bytes, dict], dict]


def http_transport(url: str, body: bytes, headers: dict) -> dict:
    request = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


class Jev:
    def __init__(
        self,
        url: str,
        model: str,
        max_requests: int,
        concurrency: int = 12,
        key: str | None = None,
        transport: Transport = http_transport,
        retries: int = 5,
        backoff: float = 3.0,
    ):
        self.url = url
        self.model = model
        self.max_requests = max_requests
        self.concurrency = concurrency
        self.key = key if key is not None else os.environ.get(KEY_ENV, "")
        if not self.key:
            raise SystemExit(f"missing environment variable {KEY_ENV}")
        self.transport = transport
        self.retries = retries
        self.backoff = backoff
        self.requests = 0
        self.input_tokens = 0
        self.failed: list[str] = []
        self._lock = threading.Lock()

    def _reserve(self) -> None:
        with self._lock:
            if self.requests >= self.max_requests:
                raise RequestCapExceeded(
                    f"Jev request cap reached ({self.max_requests}); stopping. Raise jev.max_requests only if approved"
                )
            self.requests += 1

    def ask(self, paper_id: str, state: dict, questions: dict) -> dict[str, float] | None:
        body = json.dumps({"model": self.model, "state": {"paper": state}, "questions": questions}).encode()
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        for attempt in range(self.retries):
            self._reserve()
            try:
                result = self.transport(self.url, body, headers)
            except (urllib.error.URLError, TimeoutError, ValueError, OSError):
                time.sleep(self.backoff * (attempt + 1))
                continue
            with self._lock:
                self.input_tokens += result.get("usage", {}).get("input_tokens", 0)
            return {name: float(answer["noul"]) for name, answer in result["answers"].items()}
        with self._lock:
            self.failed.append(paper_id)
        return None

    def ask_all(self, papers: Iterable[dict], questions: dict, with_comment: bool) -> dict[str, dict[str, float]]:
        def one(paper: dict) -> tuple[str, dict[str, float] | None]:
            state = {"title": paper["title"], "abstract": paper["abstract"]}
            if with_comment:
                state["comment"] = paper.get("comment") or ""
            return paper["id"], self.ask(paper["id"], state, questions)

        with ThreadPoolExecutor(self.concurrency) as pool:
            results = list(pool.map(one, list(papers)))
        return {pid: answers for pid, answers in results if answers is not None}

    def usage(self) -> dict:
        return {"requests": self.requests, "input_tokens": self.input_tokens, "failed": sorted(self.failed)}
