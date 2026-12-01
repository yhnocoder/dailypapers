#!/bin/bash
# ingest_pr.sh <batch> "<target papers note>"  : build pool from WORK, mark retro_plan pool, commit on daily/ingest/<batch>, rebase main, PR, squash merge
set -e
B=$1; NOTE=$2
S=${SCRATCH:?set SCRATCH to the session scratchpad directory}
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
test -z "$(git status --porcelain)" || { echo "dirty tree"; git status -s; exit 1; }
git checkout -q main && git pull -q origin main && git checkout -q -B daily/ingest/$B
OUT=$(python3 pipeline/ingest.py build $B $S/ingest-$B); echo "$OUT"
STATS=$(python3 - <<PY
import json
P=json.load(open('data/papers/$B.json'))
ps=P['papers']; w=P['window_utc']
f=lambda s:f"{s[:4]}-{s[4:6]}-{s[6:8]} {s[8:10]}:{s[10:12]}"
per={}
star={}
for p in ps:
    for t,v in p['tags'].items():
        per[t]=per.get(t,0)+1
        if v['star_candidate']: star.setdefault(t,[]).append(p['id'])
print(f"- 批次：$B（窗口 {f(w[0])} – {f(w[1])} UTC）")
print(f"- 候选：{len(ps)} 篇（arXiv {P['n_arxiv']} / 当时的 HF、HN 热门补充 {len(ps)-P['n_arxiv']}）")
print("- 打上标签的篇数："+"，".join(f"{t} {n}" for t,n in sorted(per.items(),key=lambda x:-x[1])))
print("- Sonnet 提名的 ⭐ 候选："+("；".join(f"{t}：{'、'.join(v)}" for t,v in star.items()) or "无"))
PY
)
WARN=$(echo "$OUT" | grep -c WARNING || true)
cat > $S/pr_ingest.md <<MD
${PR_HEAD:-}
## 入库 $B（回顾批次）

为 2026 年重要论文的回顾刊补的历史批次，本批的目标论文：$NOTE。

$STATS
- build ${WARN} 条 WARNING
- 历史批次不做热度快照和热点榜。

${PR_FOOT:-🤖 Generated with [Claude Code](https://claude.com/claude-code)}
MD
python3 pipeline/retro/plan_status.py pool $B
git add data/papers/$B.json data/retro_plan.json
git commit -q -m "入库 $B（回顾）

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
. pipeline/retro/rebase_main.sh
rebase_main "python3 pipeline/retro/plan_status.py pool $B"
git -c push.negotiate=true push -q --force-with-lease -u origin daily/ingest/$B 2>&1 | grep -v '^remote:' || true
N=$(gh api repos/yhnocoder/dailypapers/pulls -f title="入库 $B（回顾）" -f head=daily/ingest/$B -f base=main -F body=@$S/pr_ingest.md --jq .number)
assign_pr $N
gh api -X PUT repos/yhnocoder/dailypapers/pulls/$N/merge -f merge_method=squash -f commit_title="入库 $B（回顾） (#$N)" -f commit_message="回顾批次的论文池。

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" --jq '"merged PR '$N': \(.merged)"'
git checkout -q main && git pull -q origin main
cat $S/pr_ingest.md | grep '^- '
