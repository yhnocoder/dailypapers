# sourced by ingest_pr.sh / issue_pr.sh.  rebase_main <redo-command>
# Rebases the current branch onto origin/main. On conflict takes main's topics.json / glossary.json / retro_plan.json
# (CLAUDE.md 提交约定), finishes the rebase, then runs <redo-command> (re-assemble / re-mark the plan) and commits its output.
rebase_main() {
  git fetch -q origin main
  if ! git rebase -q origin/main; then
    local bad
    bad=$(git diff --name-only --diff-filter=U | grep -v -x -e site/data/topics.json -e site/data/glossary.json -e data/retro_plan.json || true)
    if [ -n "$bad" ]; then echo "rebase conflict outside topics/glossary/retro_plan: $bad"; git rebase --abort; exit 1; fi
    for f in $(git diff --name-only --diff-filter=U); do git checkout -q origin/main -- "$f"; git add "$f"; done
    GIT_EDITOR=true git rebase --continue
    eval "$1"
  fi
  if [ -n "$(git status --porcelain site/data data/retro_plan.json)" ]; then
    git add site/data data/retro_plan.json
    git commit -q -m "rebase 后重新组装

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
  fi
}

# assign_pr <n>: best-effort assignee and review request for the PR
assign_pr() {
  gh api -X POST repos/yhnocoder/dailypapers/issues/$1/assignees -f 'assignees[]=yhnocoder' >/dev/null 2>&1 || true
  gh api -X POST repos/yhnocoder/dailypapers/pulls/$1/requested_reviewers -f 'reviewers[]=yhnocoder' >/dev/null 2>&1 || true
}
