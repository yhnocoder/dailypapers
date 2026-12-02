from datetime import date, datetime

import pyarrow as pa

from .dates import month_of
from .store import Store


def pending_months(store: Store, today: date) -> list[str]:
    current = month_of(today)
    return sorted({n.removeprefix("daily/")[:7] for n in store.dailies()} - {current})


def merge_month(store: Store, month: str, today: date) -> dict:
    if month >= month_of(today):
        raise SystemExit(f"{month} is not over yet")
    if month in store.months():
        raise SystemExit(f"{month}.parquet already exists")
    names = [n for n in store.dailies() if n.removeprefix("daily/")[:7] == month]
    if not names:
        raise SystemExit(f"no daily files for {month}")
    table = pa.concat_tables([store.read(n) for n in names]).sort_by([("id", "ascending"), ("version", "ascending")])
    keys = set(zip(table["id"].to_pylist(), table["version"].to_pylist(), strict=True))
    if len(keys) != table.num_rows:
        raise SystemExit("duplicate (id, version) across daily files")
    store.write(f"{month}.parquet", table)
    if store.read(f"{month}.parquet", ["id"]).num_rows != table.num_rows:
        raise SystemExit(f"{month}.parquet did not read back; daily files kept")
    for name in names:
        store.delete(name)
    summary = {"month": month, "records": table.num_rows, "daily_files": names}
    state = store.read_state() or {}
    state["last_run"] = {
        "command": "merge",
        "result": "ok",
        "at": datetime.now().astimezone().isoformat(),
        "detail": summary,
    }
    store.write_state(state)
    return summary
