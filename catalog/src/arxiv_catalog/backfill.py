import duckdb
import pyarrow as pa

from .record import SCHEMA
from .store import Store

CONTENT = ["title", "authors", "abstract", "comments", "cats", "license", "journal_ref", "doi"]


def _legacy(table: pa.Table) -> pa.Table:
    if "content_version" in table.column_names:
        return table.select(SCHEMA.names)
    versions = pa.array([None] * table.num_rows, pa.int32())
    return table.append_column("content_version", versions).select(SCHEMA.names)


def fill_content(store: Store, dry_run: bool = False) -> dict:
    names = store.names()
    tables = {name: _legacy(store.read_raw(name)) for name in names}
    con = duckdb.connect()
    con.register("rows", pa.concat_tables(tables.values(), promote_options="permissive"))
    con.sql(
        f"""
        create table latest as
        select id, version as content_version, {", ".join(CONTENT)}
        from rows where title is not null
        qualify row_number() over (partition by id order by version desc) = 1
        """
    )
    missing = con.sql("select count(distinct id) from rows anti join latest using (id)").fetchall()[0][0]
    if missing:
        raise SystemExit(f"{missing} papers have no version with content")
    changed = {}
    for index, (name, table) in enumerate(tables.items()):
        con.register(f"t{index}", table)
        filled = con.sql(
            f"""
            select t.id, t.version, t.submitted, t.announced, t.size,
                case when t.title is null then l.content_version else coalesce(t.content_version, t.version) end
                    as content_version,
                {", ".join(f"case when t.title is null then l.{c} else t.{c} end as {c}" for c in CONTENT)},
                t.source
            from t{index} t left join latest l using (id)
            order by t.id, t.version
            """
        ).to_arrow_table()
        before = table.column("content_version").null_count + table.column("title").null_count
        if before == 0:
            continue
        filled = filled.cast(SCHEMA)
        changed[name] = {"rows": filled.num_rows, "filled": table.column("title").null_count}
        if not dry_run:
            store.write(name, filled)
            if store.read(name, ["id"]).num_rows != filled.num_rows:
                raise SystemExit(f"{name} did not read back")
    return {"files": len(names), "changed": changed, "dry_run": dry_run}
