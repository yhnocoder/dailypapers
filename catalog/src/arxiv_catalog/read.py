import duckdb

from .store import Store

CONTENT = ["title", "authors", "abstract", "comments", "cats", "license", "journal_ref", "doi"]

PAPERS = f"""
create or replace view papers as
with content as (
    select id, version as content_version, source as content_source, {", ".join(CONTENT)}
    from catalog
    where title is not null
    qualify row_number() over (partition by id order by version desc) = 1
),
summary as (
    select
        id,
        max(version) as latest_version,
        min(submitted) filter (where version = 1) as first_submitted,
        max(submitted) as latest_submitted,
        min(announced) filter (where version = 1) as first_announced,
        min(announced) as earliest_announced,
        arg_max(size, version) as latest_size
    from catalog
    group by id
)
select summary.*, content.* exclude (id)
from summary left join content using (id)
"""


def connect(store: Store) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.register("catalog", store.dataset())
    con.sql(PAPERS)
    return con
