import time
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime
from email.utils import parsedate_to_datetime

from lxml import etree
from sickle import Sickle
from sickle.iterator import OAIResponseIterator
from sickle.oaiexceptions import NoRecordsMatch

from .record import Record, blank_to_none, squash

OAI_URL = "https://oaipmh.arxiv.org/oai"
NS = {"oai": "http://www.openarchives.org/OAI/2.0/", "raw": "http://arxiv.org/OAI/arXivRaw/"}


@dataclass(frozen=True)
class Version:
    number: int
    submitted: datetime
    size: int | None


@dataclass(frozen=True)
class Entry:
    id: str
    datestamp: date
    deleted: bool
    versions: tuple[Version, ...]
    content: dict

    @property
    def latest(self) -> Version:
        return self.versions[-1]

    @property
    def v1(self) -> Version:
        return self.versions[0]

    @property
    def cats(self) -> list[str] | None:
        return self.content.get("cats")

    def record(self, version: Version) -> Record:
        latest = version.number == self.latest.number
        return Record(
            id=self.id,
            version=version.number,
            submitted=version.submitted,
            announced=self.datestamp if latest else None,
            size=version.size,
            content_version=self.latest.number,
            source=f"oai:{self.datestamp.isoformat()}",
            **self.content,
        )


def _text(node, tag: str) -> str | None:
    found = node.find(f"raw:{tag}", NS)
    return None if found is None else found.text


def _size_kb(text: str | None) -> int | None:
    if not text or not text.endswith("kb"):
        return None
    return int(text[:-2])


def parse_record(element) -> Entry | None:
    header = element.find("oai:header", NS)
    datestamp = date.fromisoformat(header.findtext("oai:datestamp", namespaces=NS))
    identifier = header.findtext("oai:identifier", namespaces=NS)
    if header.get("status") == "deleted":
        return Entry(identifier.removeprefix("oai:arXiv.org:"), datestamp, True, (), {})
    raw = element.find("oai:metadata/raw:arXivRaw", NS)
    if raw is None:
        return None
    versions = sorted(
        (
            Version(
                int(v.get("version").lstrip("v")),
                parsedate_to_datetime(_text(v, "date")),
                _size_kb(_text(v, "size")),
            )
            for v in raw.findall("raw:version", NS)
        ),
        key=lambda v: v.number,
    )
    categories = _text(raw, "categories")
    content = {
        "title": squash(_text(raw, "title")),
        "authors": squash(_text(raw, "authors")),
        "abstract": squash(_text(raw, "abstract")),
        "comments": squash(_text(raw, "comments")),
        "cats": categories.split() if categories else None,
        "license": blank_to_none(_text(raw, "license")),
        "journal_ref": blank_to_none(_text(raw, "journal-ref")),
        "doi": blank_to_none(_text(raw, "doi")),
    }
    return Entry(_text(raw, "id"), datestamp, False, tuple(versions), content)


def parse_page(xml: bytes) -> tuple[list[Entry], str | None]:
    root = etree.fromstring(xml)
    entries = [e for e in map(parse_record, root.iterfind(".//oai:record", NS)) if e is not None]
    token = root.findtext(".//oai:resumptionToken", namespaces=NS)
    return entries, token or None


def fetch(from_date: date, pause: float = 3.0, url: str = OAI_URL) -> Iterator[Entry]:
    client = Sickle(url, iterator=OAIResponseIterator, max_retries=5, default_retry_after=30, timeout=120)
    try:
        responses = client.ListRecords(metadataPrefix="arXivRaw", set="cs", **{"from": from_date.isoformat()})
    except NoRecordsMatch:
        return
    for response in responses:
        entries, token = parse_page(response.raw.encode("utf-8"))
        yield from entries
        if token:
            time.sleep(pause)
