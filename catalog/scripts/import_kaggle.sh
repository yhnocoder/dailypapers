#!/usr/bin/env bash
# Usage: catalog/scripts/import_kaggle.sh <snapshot-date YYYY-MM-DD>
# Needs: uv; KAGGLE_API_TOKEN; R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY (read-write).
set -euo pipefail

SNAPSHOT_DATE="${1:?snapshot date (Kaggle lastUpdated, YYYY-MM-DD)}"
: "${KAGGLE_API_TOKEN:?set KAGGLE_API_TOKEN}"
: "${R2_ACCOUNT_ID:?set R2_ACCOUNT_ID}" "${R2_ACCESS_KEY_ID:?set R2_ACCESS_KEY_ID}" "${R2_SECRET_ACCESS_KEY:?set R2_SECRET_ACCESS_KEY}"

cd "$(dirname "$0")/.."
WORK="$(mktemp -d "${TMPDIR:-/tmp}/catalog-import.XXXXXX")"
echo "work dir: $WORK"

uvx --with six --from kaggle kaggle datasets list -s Cornell-University/arxiv | head -3
uvx --with six --from kaggle kaggle datasets download Cornell-University/arxiv -p "$WORK"

uv run arxiv-catalog import-kaggle "$WORK/arxiv.zip" --snapshot-date "$SNAPSHOT_DATE" --root "$WORK/out"
uv run arxiv-catalog upload "$WORK/out"
uv run arxiv-catalog sql "select count(*) records, count(distinct id) papers from catalog"
uv run arxiv-catalog state

echo "done; remove $WORK when you no longer need it"
