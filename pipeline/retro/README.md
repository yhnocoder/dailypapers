# pipeline/retro

回顾刊用的辅助脚本，流程见 `docs/retro-handoff.md` 和 `CLAUDE.md`「回顾刊」。都在仓库根目录运行；`SCRATCH` 是会话的 scratchpad 目录。

| 文件 | 用途 |
|---|---|
| `wf_tagging.js` | Workflow 脚本：一个批次的打标签，每 64 篇一个 Sonnet agent。`args: {work, n, repo}` |
| `wf_issue.js` | Workflow 脚本：一期的中文摘要（Sonnet，每 10 篇一个）和 ⭐ 精读（Opus，每篇一个）。`args: {work, topic, chunks, stars, repo}` |
| `ingest_pr.sh <batch> "<目标论文>"` | `ingest.py build` → 提交到 `daily/ingest/<batch>` → 建 PR → squash merge |
| `star_in.py <topic> WORK <batch> <头条 id> <id>…` | 给每篇 ⭐ 写 `WORK/star/<id>.in.json` |
| `chunk_abs.py WORK` / `merge_abs.py WORK` | 把 `abstract_in.json` 切成每 10 篇一份（`WORK/abs/in<i>.json`）；把 `abs/out<i>.json` 合成 `abstracts.json` |
| `check_issue.js <topic> <key> [id…]` | Playwright 本地检查（先 `cd site && python3 -m http.server 8766`） |
| `issue_pr.sh <topic> <branch_prefix> <key> "<标题>" <body.md> "<一句话>"` | 提交 `site/data` → 推到 `<branch_prefix>/<key>` → 建 PR → squash merge |
