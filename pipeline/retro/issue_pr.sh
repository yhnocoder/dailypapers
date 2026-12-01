#!/bin/bash
# issue_pr.sh <topic> <branch_prefix> <key> "<title>" <body.md> "<one-line message>"
set -e
T=$1; BP=$2; K=$3; TITLE=$4; BODY=$5; MSG=$6
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
git add site/data && git commit -q -m "$TITLE

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git -c push.negotiate=true push -q -u origin $BP/$K 2>&1 | grep -v '^remote:' || true
N=$(gh api repos/yhnocoder/dailypapers/pulls -f title="$TITLE" -f head=$BP/$K -f base=main -F body=@$BODY --jq .number)
gh api -X PUT repos/yhnocoder/dailypapers/pulls/$N/merge -f merge_method=squash -f commit_title="$TITLE (#$N)" -f commit_message="$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" --jq '"PR '$N' merged \(.merged) \(.sha)"'
git checkout -q main && git pull -q origin main
