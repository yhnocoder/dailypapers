#!/usr/bin/env bash
# Usage: catalog/scripts/upload_import.sh [branch]   (run inside a dailypapers checkout)
# Uploads catalog-import/catalog/* from the import branch to R2. Needs uv and read-write
# R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY. Refuses to overwrite existing objects.
set -euo pipefail

BRANCH="${1:-tmp/catalog-import-2026-11-28}"
: "${R2_ACCOUNT_ID:?set R2_ACCOUNT_ID}" "${R2_ACCESS_KEY_ID:?set R2_ACCESS_KEY_ID}" "${R2_SECRET_ACCESS_KEY:?set R2_SECRET_ACCESS_KEY}"

cd "$(git rev-parse --show-toplevel)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/catalog-import.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

git fetch origin "$BRANCH"
git archive FETCH_HEAD catalog-import | tar -x -C "$WORK"
ls -l "$WORK/catalog-import/catalog"

cd catalog
uv run arxiv-catalog upload "$WORK/catalog-import"
uv run arxiv-catalog sql "select count(*) records, count(distinct id) papers from catalog"
uv run arxiv-catalog state
