# dailypapers

arXiv Daily：每天一份日报。当天 arXiv 批次里属于六个方向（LLM、Agent、AI Infra、Multimodal、Diffusion、Search & Rec）的论文混在一份里，同一篇只出现一次，页面上按方向筛选。页面部署在 GitHub Pages（`site/` → https://yhnocoder.github.io/dailypapers/），新页面是 `site/index.html`，读 `site/data/daily/`；`site/archive.html` 是旧版按主题的日报，只读保留，不再更新。

## 结构

| 部分 | 位置 | 做什么 |
|---|---|---|
| 元数据库 | `catalog/`，GitHub Actions `catalog-harvest.yml`（工作日 04:30 UTC） | OAI-PMH 增量入库到 R2 桶 `dailypapers-catalog`，见 `catalog/README.md` |
| 筛选 | `daily/`，GitHub Actions `daily-screen.yml`（harvest 成功后自动跑） | 取最新批次，用 Jev 做 Recall 和 Demotion，结果放进 R2 桶 `dailypapers-pool` 的 `screen/<batch>.json` |
| 出刊 | 定时会话（这份文件的「出刊流程」） | 第 4–13 步：去重、拆份、分档、卡片、终选、精读、审阅、摘要、导读、组装、提交 |

批次 = arXiv 截稿日（America/New_York）：批次 D 收 v1 提交时间在上一个批次 14:00 ET 到 D 14:00 ET 之间的论文；周末和 `topics/_ingest.json` 的 `no_announce` 不是批次。batch 也是分支名和页面里用的日期。

配置：`topics/_daily.json`（方向、阈值、各步上限、⭐ 数量、翻译上传地址）、`topics/jev_questions.json`（Jev 题目，改动要升级 `version`）、`topics/_ingest.json`（目标分类、不公布的日子）。

脚本是 `daily/` 这个 uv 包，在 `daily/` 目录下用 `uv run daily <命令>`（`uv run daily --help` 列出全部命令）。工作目录 `WORK` 放在会话的 scratchpad 里，每个批次一个新目录 `<scratchpad>/daily-<batch>`，不要放进仓库，也不要复用别的批次的目录。

## 出刊流程

每个模型步骤都是同样的四步：`daily inputs <step>` 准备输入 → `daily jobs <step>` 打印 workflow 参数 → 用 Workflow 工具运行名为 `daily` 的 workflow（`.claude/workflows/daily.js`），`args` 原样传 `daily jobs` 打印的 JSON → `daily check <step>` 检查。检查通过时它把这一步的结果记进 `data/daily/<batch>/`，下一步的 `daily inputs` 只认这些记录，所以不能跳步。检查不通过时按提示删掉有问题的输出文件，用 `daily jobs <step> --missing` 只补跑缺的那几份，再检查；不要手改 agent 的输出来通过检查。workflow 脚本不能运行命令、不能读文件，检查一律由主会话在 workflow 之后运行，不让 agent 自己报告是否通过。

下面的命令都省略了 `uv run`，`B` 是批次，`W` 是工作目录。

1. **要出哪几期**：`daily plan`，每行一个还没出过的批次，从旧到新。为空就结束。每个批次各做一遍下面的步骤，**每个批次一个分支 `daily/<batch>`、一个 PR**，开始前 `git checkout main && git pull`。
2. **取筛选结果**：`daily pull B`，把 Actions 的结果放到 `data/daily/B/screen.json`。退出码 3 表示还没有：先查 `daily-screen.yml` 这次有没有跑、harvest 是否成功；harvest 失败时这一批先不出，在汇报里说明。确认需要在会话里自己跑筛选时才用 `daily screen B`（要 `JEV_API_KEY`，每次最多 `jev.max_requests` 个请求，超过就停）。
3. **去重和拆份**：`daily prepare B W`。去掉之前任何一天已经进过 A 档的论文，从元数据库读其余存活论文的标题摘要，按主 topic 拆成每份不超过 75 篇，写到 `W/split/`。
4. **分档**（Sonnet，每份一个）：`daily jobs tier B W` → workflow → `daily check tier B W`。每份 A 档不超过 20%，A、B 档带中文标题，B 档带一句话介绍。
5. **卡片**（Sonnet，每 5 篇一个）：`daily inputs card B W`（下载 A 档论文的 PDF 并提取文本，打印下载失败的论文）→ jobs → workflow → `daily check card B W`。被 Sonnet 安全拦截、补跑一次仍然写不出的卡片，不再反复重试：`daily placeholder-card B W <id> --reason "…"` 写占位卡（按摘要判断），在 PR 描述里列出。
6. **终选**（Opus，全天一个）：`daily inputs final B W` → jobs → workflow → `daily check final B W`。A 档排序（上限 60）、B 档一句话介绍、提名 0–4 篇 ⭐，第一篇是头条。
7. **精读**（Opus，每篇 ⭐ 一个）：`daily inputs star B W` → jobs → workflow → `daily check star B W`。同时在后台做第 8 步的全文翻译。
8. **全文翻译（tongtu）**：对每篇 ⭐ 在后台运行 `tongtu run <id> --mode fast`，每篇间隔 20 秒启动。`tongtu` 不存在时先 `uv tool install git+https://github.com/yhnocoder/tongtu` 和 `tongtu doctor`。全部跑完后在仓库根目录执行 `python3 pipeline/upload_translations.py topics/_daily.json data/daily/B <id> …`，它生成 `data/daily/B/translations.json` 并打印每篇的 token 和费用：**把这张表原样写进 PR 描述和汇报**。某篇失败先原地重跑一次；仍然失败就放弃这篇的译文，不阻塞日报，写明失败的阶段和原因。只要某篇翻译失败过（包括重跑后成功的），都把它的 tongtu 工作目录（`tongtu status <id> --json` 的 `workdir`）打包成 `tongtu_<idv>_<B>.zip` 放在 scratchpad，发给用户调试。
9. **审阅**（Opus，每篇 ⭐ 一个，和写精读的不是同一个 agent）：jobs → workflow → `daily check review B W`。reviewer 按 `prompts/rank/review.md` 逐篇核对标题、数字、逻辑、配图、第一人称，判断核心结论是否站得住，写出 `W/star/<id>.review.json`，不改稿。
10. **主会话审改**：逐篇读 review.json 和精读稿，按 `fixes` 改 `W/star/<id>.out.json`。逐句读标题和正文：标题是不是通顺的完整句子，没读过论文的人能不能顺着读懂，数字有没有对上原文的实验组，写稿人自己的推测有没有用「我怀疑」标明，配图的 `after` 是否从 1 数。核心结论站不住（review 的 `core_claim_holds` 为 false 且你核对后同意，或者精读的保留意见说明提名理由依据的结论被夸大、有混淆、没测）就撤掉这篇的 ⭐：`daily drop-star B <id> --reason "…"`，**不要改写入选理由的措辞来保住它**。改完再运行一次 `daily check star B W`。
11. **中文摘要和机构**（Sonnet，每 20 篇一个）：`daily inputs abstract B W` → jobs → workflow → `daily check abstract B W`。
12. **导读**：主会话按 `prompts/writing.md`「今日导读」写 `W/guide.json`：`{"guide": ["段落", …]}`，约 600 字。没撤的 ⭐ 全部提到，非 ⭐ 只写当天 A 档的论文。然后 `daily check guide B W`。
13. **组装**：`daily figs B`（把页面里直接画的 SVG 配图截成图片，其他配图直接引用 arXiv），然后 `daily assemble B`，生成 `site/data/daily/B.json`，并从全部日期重新生成 `site/data/daily/index.json` 和 `glossary.json`。
14. **本地检查**：`cd site && python3 -m http.server 8766`，用 Playwright 在 1280 和 400 宽度下打开 `index.html#dB`，确认没有 pageerror、`scrollWidth` 等于视口宽度、图片都能加载、每个 `.term` 都在术语表里、导读里的论文链接都能跳到对应论文。
15. **提交**：按「提交约定」提 PR 并 squash merge，确认 Pages 部署成功。

某一批失败了（筛选结果没有、某步反复检查不过）：放弃这一批，在汇报里写明卡在哪一步、原因是什么，继续做后面的批次；没出的批次下次运行会再列出来。

## 规则

- 外部 API：Jev 每次运行最多 `jev.max_requests`（2,500）个请求，超过就停；除此之外，会话里一次超过 100 个请求的 Jev 运行要先经用户批准。Jev 的 key 只放在 GitHub secret 和会话环境变量里，不写进仓库、记录或消息。
- 模型：分档、卡片、摘要用 Sonnet；终选、精读、审阅用 Opus；不用 Fable。
- 各步说明在 `prompts/rank/`：`tier.md`、`card.md`、`final.md`、`star.md`、`review.md`、`abstract.md`。精读和导读的写作规则在 `prompts/writing.md`（汇总了读者的反馈，修改要谨慎），中文摘要的翻译规则在 `prompts/abstract.md`。
- 「重要」的标准写在 `prompts/rank/final.md`：⭐ 只有在保留意见削弱了核心结论时才不提名；「未披露」的信息、不开源、只在一两个设置上验证，本身不是不提名的理由。
- 日报是公布当天的快照，发布后不改。热度、引用这类事后信号不进日报。
- tongtu 译文不放进本仓库：arXiv 论文的许可证不一定允许公开再分发。译文只存在 R2，见 `worker/README.md`。
- `data/daily/<batch>/` 里的每步结果都提交，用来复盘打分。`data/papers/`、`data/heat/`、`data/boosts.jsonl`、`site/data/<topic>/`、`site/data/hot/` 是旧版的存档，不再写入。旧的回顾刊记录在 `data/retro_plan.json` 和 `docs/retro-handoff.md`。

## 提交约定

- 不直接 push 到 `main`。每次改动都新建分支，提 PR，然后 **squash merge**。
- 分支命名：日报 `daily/<batch>`；改规则或模板用 `chore/…` / `feat/…`。
- 会话里 `gh pr create` 用不了（GraphQL 被拦截），改用 REST：
  - 建 PR：`gh api repos/yhnocoder/dailypapers/pulls -f title=… -f head=<branch> -f base=main -F body=@pr.md`
  - 合并（必须带上提交信息，否则署名会丢）：
    ```
    gh api -X PUT repos/yhnocoder/dailypapers/pulls/<n>/merge -f merge_method=squash \
      -f commit_title="<PR 标题> (#<n>)" \
      -f commit_message="<一句话说明>

    Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
    ```
- push 用 `git -c push.negotiate=true push -u origin <branch>`。合并前 main 已经前进时，`git pull --rebase origin main` 后再推；`site/data/daily/index.json` 或 `glossary.json` 冲突时取 main 的版本（`git checkout origin/main -- site/data/daily/index.json site/data/daily/glossary.json`），`git rebase --continue` 后重新运行 `daily assemble B` 并另提交一次，不要手工合并 JSON。
- 日报 PR 描述里写：漏斗数字（新论文、相关、A 档、⭐）、每篇 ⭐ 和提名理由、撤掉的 ⭐ 和原因、审阅意见里改了什么、占位卡片、配图与译文情况（含 tongtu 费用表）、新增的术语。
- commit 信息末尾必须原样带上这一行（squash merge 时也放进合并后的提交信息）：
  ```
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```
- 仓库已开启 merge 后自动删除分支，会话里不需要也无法删除分支。
- merge 后由 `.github/workflows/pages.yml` 自动部署（只在 `site/` 有改动时触发）。合并后用 `gh run list --workflow pages.yml` 确认这次合并触发的部署成功；如果失败，用 `gh run rerun <id>` 重跑一次。
