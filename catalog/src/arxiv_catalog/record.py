import re
from datetime import UTC, date, datetime

import pyarrow as pa
from pydantic import BaseModel, field_validator

START = datetime(2026, 1, 1, tzinfo=UTC)

SCHEMA = pa.schema(
    [
        ("id", pa.string()),
        ("version", pa.int32()),
        ("submitted", pa.timestamp("s", tz="UTC")),
        ("announced", pa.date32()),
        ("size", pa.int32()),
        pa.field("content_version", pa.int32(), nullable=False),
        pa.field("title", pa.string(), nullable=False),
        pa.field("authors", pa.string(), nullable=False),
        pa.field("abstract", pa.string(), nullable=False),
        ("comments", pa.string()),
        pa.field("cats", pa.list_(pa.string()), nullable=False),
        ("license", pa.string()),
        ("journal_ref", pa.string()),
        ("doi", pa.string()),
        ("source", pa.string()),
    ]
)

_SPACE = re.compile(r"\s+")


def squash(text: str | None) -> str | None:
    if text is None:
        return None
    text = _SPACE.sub(" ", text).strip()
    return text or None


def blank_to_none(text: str | None) -> str | None:
    if text is None:
        return None
    return text.strip() or None


class Record(BaseModel):
    id: str
    version: int
    submitted: datetime
    announced: date | None = None
    size: int | None = None
    content_version: int
    title: str
    authors: str
    abstract: str
    comments: str | None = None
    cats: list[str]
    license: str | None = None
    journal_ref: str | None = None
    doi: str | None = None
    source: str

    @field_validator("submitted")
    @classmethod
    def utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("submitted must be timezone-aware")
        return value.astimezone(UTC)

    @field_validator("version", "content_version")
    @classmethod
    def positive(cls, value: int) -> int:
        if value < 1:
            raise ValueError("version must be >= 1")
        return value

    @field_validator("title", "authors", "abstract")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be empty")
        return value

    @field_validator("cats")
    @classmethod
    def has_category(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("must list at least one category")
        return value

    @property
    def key(self) -> tuple[str, int]:
        return self.id, self.version


def to_table(records: list[Record]) -> pa.Table:
    return pa.Table.from_pylist([r.model_dump() for r in records], schema=SCHEMA)


def in_scope(cats: list[str] | None, v1_submitted: datetime, targets: frozenset[str]) -> bool:
    return v1_submitted >= START and bool(cats) and not targets.isdisjoint(cats)
