import json
import os
from pathlib import Path

import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.fs as pafs
import pyarrow.parquet as pq

from .record import SCHEMA

PREFIX = "catalog"
BUCKET = "dailypapers-catalog"


def _env(name: str) -> str:
    for key in (f"R2_{name}", f"DPC_R2_{name}"):
        if os.environ.get(key):
            return os.environ[key]
    raise SystemExit(f"missing environment variable R2_{name} (or DPC_R2_{name})")


class Store:
    def __init__(self, fs: pafs.FileSystem, base: str):
        self.fs = fs
        self.base = base.rstrip("/")

    @classmethod
    def open(cls, root: Path | None) -> "Store":
        if root is not None:
            root.mkdir(parents=True, exist_ok=True)
            return cls(pafs.LocalFileSystem(), str(root.resolve()))
        fs = pafs.S3FileSystem(
            access_key=_env("ACCESS_KEY_ID"),
            secret_key=_env("SECRET_ACCESS_KEY"),
            endpoint_override=f"https://{_env('ACCOUNT_ID')}.r2.cloudflarestorage.com",
            region="auto",
        )
        return cls(fs, os.environ.get("R2_BUCKET", BUCKET))

    def path(self, name: str) -> str:
        return f"{self.base}/{PREFIX}/{name}"

    def exists(self, name: str) -> bool:
        return self.fs.get_file_info(self.path(name)).type == pafs.FileType.File

    def _list(self, sub: str) -> list[str]:
        selector = pafs.FileSelector(self.path(sub).rstrip("/"), allow_not_found=True)
        prefix = self.path("")
        return sorted(
            info.path.removeprefix(prefix)
            for info in self.fs.get_file_info(selector)
            if info.type == pafs.FileType.File and info.path.endswith(".parquet")
        )

    def months(self) -> list[str]:
        return [name.removesuffix(".parquet") for name in self._list("")]

    def dailies(self) -> list[str]:
        return self._list("daily")

    def names(self) -> list[str]:
        return [f"{m}.parquet" for m in self.months()] + self.dailies()

    def read(self, name: str, columns: list[str] | None = None) -> pa.Table:
        return pq.read_table(self.path(name), filesystem=self.fs, columns=columns, schema=SCHEMA)

    def read_raw(self, name: str) -> pa.Table:
        return pq.read_table(self.path(name), filesystem=self.fs)

    def read_dailies(self, columns: list[str] | None = None) -> pa.Table:
        tables = [self.read(name, columns) for name in self.dailies()]
        if not tables:
            schema = SCHEMA if columns is None else pa.schema([SCHEMA.field(c) for c in columns])
            return schema.empty_table()
        return pa.concat_tables(tables)

    def _ensure_parent(self, name: str) -> None:
        if isinstance(self.fs, pafs.LocalFileSystem):
            Path(self.path(name)).parent.mkdir(parents=True, exist_ok=True)

    def write(self, name: str, table: pa.Table) -> None:
        table = table.select(SCHEMA.names)
        empty = [f.name for f in SCHEMA if not f.nullable and table.column(f.name).null_count]
        if empty:
            raise SystemExit(f"{name}: required columns have nulls: {empty}")
        self._ensure_parent(name)
        pq.write_table(table.cast(SCHEMA), self.path(name), filesystem=self.fs, compression="zstd")

    def put_file(self, name: str, source: Path) -> None:
        self._ensure_parent(name)
        with self.fs.open_output_stream(self.path(name)) as stream:
            stream.write(source.read_bytes())

    def delete(self, name: str) -> None:
        self.fs.delete_file(self.path(name))

    def read_state(self) -> dict | None:
        if not self.exists("state.json"):
            return None
        with self.fs.open_input_stream(self.path("state.json")) as stream:
            return json.loads(stream.read())

    def write_state(self, state: dict) -> None:
        self._ensure_parent("state.json")
        with self.fs.open_output_stream(self.path("state.json")) as stream:
            stream.write(json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True).encode())

    def dataset(self) -> ds.Dataset:
        return ds.dataset([self.path(n) for n in self.names()], schema=SCHEMA, format="parquet", filesystem=self.fs)


def upload_tree(source: Path, store: Store, overwrite: bool = False) -> list[tuple[str, int]]:
    local = source.resolve() / PREFIX
    files = sorted(p for p in local.rglob("*") if p.is_file())
    if not files:
        raise SystemExit(f"no files under {local}")
    names = [p.relative_to(local).as_posix() for p in files]
    taken = [n for n in names if store.exists(n)]
    if taken and not overwrite:
        raise SystemExit(f"already in the store: {taken}")
    for path, name in zip(files, names, strict=True):
        store.put_file(name, path)
    return [(n, p.stat().st_size) for p, n in zip(files, names, strict=True)]
