"""arXiv API helpers for pipeline/ingest.py.

window(D): submission window of batch D, from the previous batch's cutoff (14:00 ET) to D 14:00 ET.
Monday's batch covers Fri 14:00 → Mon 14:00; the batch after an arXiv holiday also covers the holiday.
"""
import os, re, sys, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from batch_date import prev_batch  # noqa: E402

ET_TZ = ZoneInfo("America/New_York")
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
API = "https://export.arxiv.org/api/query"


MAX_RESULTS = 2000


def window(d: date):
    prev = prev_batch(d)
    to_utc = lambda x: datetime(x.year, x.month, x.day, 14, tzinfo=ET_TZ).astimezone(timezone.utc).strftime("%Y%m%d%H%M")
    return to_utc(prev), to_utc(d)


def query(q: str, id_list: str = ""):
    params = {"search_query": q, "max_results": MAX_RESULTS, "sortBy": "submittedDate"} if q else {"id_list": id_list, "max_results": 200}
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt, wait in enumerate((15, 45, 90, 180, None)):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                root = ET.fromstring(r.read())
            break
        except urllib.error.HTTPError as e:  # arXiv rate-limits bursts (429) and sometimes 503s
            if e.code not in (429, 503) or wait is None:
                raise
            print(f"arXiv API {e.code}, retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)
    time.sleep(3)  # arXiv API etiquette
    clean = lambda s: re.sub(r"\s+", " ", s or "").strip()
    entries = root.findall("a:entry", NS)
    if q and len(entries) >= MAX_RESULTS:  # no paging: a full page means the result was cut off
        raise RuntimeError(f"arXiv query returned {len(entries)} results (the max): split the query further")
    for e in entries:
        aid = re.sub(r"v\d+$", "", e.find("a:id", NS).text.split("/abs/")[-1])
        c = e.find("x:comment", NS)
        comment = clean(c.text) if c is not None else ""
        abstract = clean(e.find("a:summary", NS).text)
        code = re.findall(r"https?://github\.com/[^\s,;)]+", comment + " " + abstract)
        yield {
            "id": aid,
            "title": clean(e.find("a:title", NS).text),
            "authors": [a.find("a:name", NS).text for a in e.findall("a:author", NS)][:6],
            "cat": e.find("x:primary_category", NS).get("term"),
            "cats": [x.get("term") for x in e.findall("a:category", NS)],
            "comment": comment,
            "abstract": abstract,
            "code": code[0].rstrip(".") if code else None,
        }



# --- OAI-PMH fallback --------------------------------------------------------------------------
# The search API (export.arxiv.org/api/query) sometimes answers 403 for a whole egress IP for hours.
# arXiv's OAI-PMH endpoint is a separate service meant for bulk harvesting; its arXivRaw records carry
# every version's submission time, so the same submission window can be rebuilt from it.

OAI = "https://oaipmh.arxiv.org/oai"
ONS = {"o": "http://www.openarchives.org/OAI/2.0/", "r": "http://arxiv.org/OAI/arXivRaw/"}
OAI_PAUSE = 10  # seconds between OAI-PMH requests: one slow harvester, well under arXiv's 1 request / 3 s
_seen = {}  # every record parsed from ListRecords pages, so by-id lookups can skip a GetRecord


def _oai(params):
    url = OAI + "?" + urllib.parse.urlencode(params)
    for wait in (15, 45, 90, 180, None):
        try:
            t = time.time()
            with urllib.request.urlopen(url, timeout=180) as r:
                body = r.read()
            root = ET.fromstring(body)
            n = len(root.findall(".//o:record", ONS))
            print(f"  OAI {params.get('verb')}: {n} records, {len(body) // 1024} KB, {time.time() - t:.1f}s", file=sys.stderr)
            break
        except urllib.error.HTTPError as e:  # OAI-PMH asks harvesters to back off with 503 + Retry-After
            if e.code not in (429, 503) or wait is None:
                raise
            wait = int(e.headers.get("Retry-After") or wait)
            print(f"arXiv OAI-PMH {e.code}, retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)
    time.sleep(OAI_PAUSE)
    err = root.find("o:error", ONS)
    if err is not None and err.get("code") not in ("noRecordsMatch", "idDoesNotExist"):
        raise RuntimeError(f"arXiv OAI-PMH error {err.get('code')}: {err.text}")
    return root


def _raw(rec):
    """(paper dict in the same shape as query(), v1 submission time as 'YYYYMMDDHHMM' UTC)."""
    m = rec.find("o:metadata/r:arXivRaw", ONS)
    if m is None:  # deleted record
        return None, None
    clean = lambda s: re.sub(r"\s+", " ", s or "").strip()
    get = lambda tag: clean(m.findtext(f"r:{tag}", "", ONS))
    v1 = m.find("r:version[@version='v1']/r:date", ONS)
    v1 = datetime.strptime(v1.text.strip(), "%a, %d %b %Y %H:%M:%S %Z").strftime("%Y%m%d%H%M") if v1 is not None else ""
    comment, abstract = get("comments"), get("abstract")
    code = re.findall(r"https?://github\.com/[^\s,;)]+", comment + " " + abstract)
    cats = get("categories").split()
    authors = [x for x in re.split(r",\s*(?:and\s+)?|\s+and\s+", get("authors")) if x]
    return {
        "id": get("id"),
        "title": get("title"),
        "authors": authors[:6],
        "cat": cats[0] if cats else "",
        "cats": cats,
        "comment": comment,
        "abstract": abstract,
        "code": code[0].rstrip(".") if code else None,
    }, v1


def oai_window(cats, a, b):
    """Papers with any category in `cats` whose v1 was submitted in [a, b] (UTC 'YYYYMMDDHHMM')."""
    want, found = set(cats), {}
    since = f"{a[:4]}-{a[4:6]}-{a[6:8]}"  # records are stamped when announced, never before submission
    for s in sorted({c.split(".")[0] for c in cats}):
        params, pages = {"verb": "ListRecords", "metadataPrefix": "arXivRaw", "set": s, "from": since}, 0
        while params:
            root = _oai(params)
            pages += 1
            for rec in root.iterfind("o:ListRecords/o:record", ONS):
                p, v1 = _raw(rec)
                if p:
                    _seen[p["id"]] = p
                if p and a <= v1 <= b and want & set(p["cats"]):
                    found.setdefault(p["id"], p)
            tok = root.find("o:ListRecords/o:resumptionToken", ONS)
            params = {"verb": "ListRecords", "resumptionToken": tok.text} if tok is not None and tok.text else None
        print(f"arXiv OAI-PMH set {s}: {pages} pages", file=sys.stderr)
    return list(found.values())


def oai_ids(ids):
    hit = [i for i in ids if i in _seen]
    if hit:
        print(f"arXiv OAI-PMH: {len(hit)} of {len(ids)} ids already in harvested pages", file=sys.stderr)
    for i in ids:
        if i in _seen:
            yield _seen[i]
            continue
        root = _oai({"verb": "GetRecord", "metadataPrefix": "arXivRaw", "identifier": f"oai:arXiv.org:{i}"})
        rec = root.find("o:GetRecord/o:record", ONS)
        p = _raw(rec)[0] if rec is not None else None
        if p:
            yield p


def search(cats, a, b):
    """Papers in `cats` submitted in the window [a, b]: the search API, or OAI-PMH when the API answers 403."""
    w = f"submittedDate:[{a} TO {b}]"
    papers = []
    try:
        # arXiv's query string gets long with many OR terms; split into chunks of 6 categories
        for i in range(0, len(cats), 6):
            papers += list(query("(" + " OR ".join(f"cat:{x}" for x in cats[i:i + 6]) + f") AND {w}"))
        return papers
    except urllib.error.HTTPError as e:
        if e.code != 403:
            raise
        print("arXiv search API answered 403: falling back to OAI-PMH", file=sys.stderr)
        return oai_window(cats, a, b)


def by_ids(ids):
    """Papers by arXiv id: the API in chunks of 50, or OAI-PMH one by one when the API answers 403."""
    ids = list(ids)
    try:
        return [p for i in range(0, len(ids), 50) for p in query("", id_list=",".join(ids[i:i + 50]))]
    except urllib.error.HTTPError as e:
        if e.code != 403:
            raise
        print("arXiv API answered 403: fetching by id through OAI-PMH", file=sys.stderr)
        return list(oai_ids(ids))
