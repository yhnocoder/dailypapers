#!/bin/bash
# WORK=<issue work dir> issue_pr.sh <topic> <branch_prefix> <key> "<title>" <body.md> "<one-line message>"
# marks the issue done in retro_plan.json, commits it with site/data, rebases main (re-assembles from WORK on conflict), PR, squash merge
set -e
T=$1; BP=$2; K=$3; TITLE=$4; BODY=$5; MSG=$6
W=${WORK:?set WORK to the issue work directory (needed to re-assemble after a rebase conflict)}
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
test "$(git rev-parse --abbrev-ref HEAD)" = "$BP/$K" || { echo "not on $BP/$K"; exit 1; }
python3 pipeline/retro/plan_status.py done $K $T
git add site/data data/retro_plan.json && git commit -q -m "$TITLE

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
. pipeline/retro/rebase_main.sh
rebase_main "python3 pipeline/assemble.py topics/$T.json $K $W >/dev/null && python3 pipeline/retro/plan_status.py done $K $T"
git -c push.negotiate=true push -q --force-with-lease -u origin $BP/$K 2>&1 | grep -v '^remote:' || true
N=$(gh api repos/yhnocoder/dailypapers/pulls -f title="$TITLE" -f head=$BP/$K -f base=main -F body=@$BODY --jq .number)
assign_pr $N
gh api -X PUT repos/yhnocoder/dailypapers/pulls/$N/merge -f merge_method=squash -f commit_title="$TITLE (#$N)" -f commit_message="$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" --jq '"PR '$N' merged \(.merged) \(.sha)"'
git checkout -q main && git pull -q origin main
