import json
from dataclasses import dataclass
from pathlib import Path

CONFIG = Path("topics/_daily.json")


def repo_root(start: Path | None = None) -> Path:
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        if (folder / CONFIG).is_file():
            return folder
    raise SystemExit(f"{CONFIG} not found above {here}")


@dataclass(frozen=True)
class Config:
    root: Path
    raw: dict

    @property
    def topics(self) -> list[dict]:
        return self.raw["topics"]

    @property
    def topic_ids(self) -> list[str]:
        return [t["id"] for t in self.topics]

    @property
    def topic_names(self) -> dict[str, str]:
        return {t["id"]: t["name"] for t in self.topics}

    def __getitem__(self, key: str):
        return self.raw[key]

    def questions(self) -> dict:
        return json.loads((self.root / self.raw["jev"]["questions"]).read_text())

    def batch_dir(self, batch: str) -> Path:
        return self.root / "data" / "daily" / batch

    @property
    def site_dir(self) -> Path:
        return self.root / "site" / "data" / "daily"


def load(root: Path | None = None) -> Config:
    root = root or repo_root()
    return Config(root=root, raw=json.loads((root / CONFIG).read_text()))
