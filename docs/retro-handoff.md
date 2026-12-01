# 回顾刊交接手册

读者点名了一批 2026 年的重要论文，要求给每篇补出它当天的日报（「回顾刊」）。这件事在一个会话里做了开头，这份手册写给接手的会话。写于 2026-12-01。

## 任务是什么

- 每个主题选 2026 年的重要论文，把论文所在批次的那一期日报完整生成出来（入库 → 出刊），先做 LLM 和 AI Infra，其他四个主题以后再说。
- 名单是读者逐轮确认的，不设 10 篇上限。来源：全年 HF Daily 点赞、Sebastian Raschka 的 Ahead of AI、Anthropic / DeepMind / Google 的研究页面、ICML 与 ACL 2026 的奖项，以及读者给的一批 AI 系统方向的实验室和学者（按作者在 arXiv 检索）。读者明确说过不要只看 HF 点赞。
- 排期在 `data/retro_plan.json`：56 个批次、61 期（LLM 32，AI Infra 29）。`status` 为 `done` 的已发布，`pool` 的已入库未出刊，`todo` 的还没入库。**每做完一期就更新这个文件**（和那一期放在同一个 PR 里）。

## 读者定下的要求

- **subagent 不用 Fable**：打标签和中文摘要用 Sonnet（`model: 'sonnet'`），精读用 Opus（`model: 'opus'`）。出刊流程原文写的「精读 agent 不指定模型」在这里不适用，主会话是 Fable 时不指定就会继承 Fable。tongtu 的 fast 模式自己用 Sonnet，不受影响。
- **节奏**：每完成一期（或一两天的量）就合并 PR，不攒着。
- **点名的论文是 ⭐**，和保送一样不按「宁缺毋滥」否决，论文的问题照实写进精读。同一期里其他论文的 ⭐ 照常按标准选，不够格就不给。
- **打分复盘**：读者要求持续研究「点名的论文为什么入库时分低」，记在 `docs/scoring-review.md`。每入库一批就补一次（见下文）。

## 一期怎么做

流程写在 `CLAUDE.md` 的「回顾刊」一节，辅助脚本在 `pipeline/retro/`（见那里的 README）。按顺序：

1. `python3 pipeline/ingest.py fetch <batch> $SCRATCH/ingest-<batch>`，再 `split`。一批 900–1100 篇，分成 14–18 份。
2. 用 Workflow 跑 `pipeline/retro/wf_tagging.js`（`args: {work, n, repo}`）。18 份大约 10 分钟。
3. `SCRATCH=… pipeline/retro/ingest_pr.sh <batch> "<目标论文>"`：合成论文池、提 PR、合并。历史批次不做热度快照和热点榜。
4. `python3 pipeline/select.py topics/<topic>.json WORK <batch> --must <id> [--must <id> …]`。`--must` 的先后就是页面上的先后，第一篇是头条。论文没有本主题标签时写 `--must <id>:<方向代码>`。
5. `chunk_abs.py WORK`，`star_in.py` 写精读输入，后台启动 tongtu（每篇间隔 20 秒），再用 Workflow 跑 `wf_issue.js`。
6. 主会话审精读：数字回到 `WORK/star/pdf_<id>/paper.txt` 用 grep 核对；非点名的论文对照 ⭐ 标准，不够就删掉它的 `out.json`。
7. 写导读 `WORK/overview.json`，`merge_abs.py`，`upload_translations.py`，`assemble.py`。
8. 检查：`check_issue.js`（1280 / 400 两个宽度）；另外确认数据里每个 `[[术语]]` 都在术语表里、导读里每个 `[[@id|…]]` 都是本期入选的论文（页面对不认识的术语只显示原文，脚本查不出来）。
9. `issue_pr.sh` 提 PR 并合并，用 `gh api "repos/yhnocoder/dailypapers/actions/workflows/pages.yml/runs?per_page=2"` 确认部署（`gh run list` 在云端会话里用不了）。

两个主题落在同一个批次时（01-29、01-30、05-13、05-21、09-17）只入库一次。同一篇论文在两个主题里都是 ⭐ 时（2609.19969），精读和译文只做一次，第二期把 `star/<id>.out.json` 和 `translations.json` 里对应的一项拷过去。

## 这次改了流水线的什么

| PR | 改动 |
|---|---|
| #64 | `ingest.py`：HN 热门补充的时间窗按批次算，去重只看批次之前的论文池。页面：热点榜和这一期相差超过 7 天就不显示。 |
| #67 | `select.py --must`：把点名的论文放进入选；`assemble.py` 给它带上 `boosted`；`CLAUDE.md` 增加「回顾刊」。 |
| #68 | `assemble.py`：`must` 里的论文按点名顺序排在同组最前。 |

## 已知的问题和要留意的地方

- **点名的论文可能分很低**。BDH-CQ（2608.09888）入库时 0.48，在 233 篇相关论文里排第 175。所以每一期都要带 `--must`，不要指望它自己排进前 15。原因分析见 `docs/scoring-review.md`。
- **2606.19348 DeepSeek-V4 的日期可疑**：编号是 6 月的，arXiv API 给的 v1 提交时间是 4 月 26 日，排期里暂放 04-27。抓取 04-27 后看它在不在论文池里；不在就查它实际在哪个批次，改排期。
- **两篇论文 v1 的标题和现在不同**：2601.19092 的 v1 叫「Axe: A Simple Unified Layout Abstraction…」（现名 TIRx），2604.17172 的 v1 叫「CCCL」（现名 UCCL-Zip）。是同一篇。
- **tongtu 遇到超高的 `[H]` 图会无限分页**。2608.09867 两次都在 precompile 超时：附录里一张 940 × 1467 pt 的 `\begin{figure}[H]` 图加图注超过版心，xelatex 不停开新页（日志排到 9 万多页）。重跑没用，直接放弃这篇的译文；`tongtu status` 一直停在 precompile、`build/sandbox/tex/main.log` 里页码疯涨就是这个问题，不用等满 600 秒。工作目录已发给读者，tongtu 修好之前同类论文都会这样。
- **连续抓取几个历史批次时，热门补充会重复**：`fetch` 只跳过已经有论文池的批次里的论文，先抓完几批再逐批 `build` 时，前一批的 HF / HN 热门论文会被后一批再收一次。`ingest.py build` 现在会去掉已经在更早论文池里的热门补充（#80 之前入库的 01-12、01-29 已按此重建）。按日期先后 `build`、合并即可。
- **PR 脚本**（#72）：`ingest_pr.sh` 和 `issue_pr.sh` 会顺带更新 `retro_plan.json` 的状态，push 前 rebase main，`topics.json` / `glossary.json` / `retro_plan.json` 冲突时取 main 的版本再重新组装。`issue_pr.sh` 要在 `<branch_prefix>/<key>` 分支上运行，并设 `WORK`。
- **先上传译文再组装**：`upload_translations.py` 要在 `assemble.py` 之前跑完，否则这一期不带译文链接（之后补跑 `assemble.py` 即可）。
- **arXiv API 会限流（429）**。`fetch_arxiv.py` 自带重试；不要同时跑两个 `fetch`，也不要在 `fetch` 期间另外批量查 API。
- **2026 年的 arXiv 假期没有录入**：`no_announce` 里只有 11-26。如果某个批次 `fetch` 出来候选数异常（过少，或者是平时的两倍），先查 https://info.arxiv.org/help/availability.html 。
- **打标签的 agent 会在 scratchpad 根目录留下临时脚本**（`mk_b0.py` 之类）。看过，是把手写的标签用 Python 写成 JSON，不是按关键词打标签。
- **Motif 3（2608.09119）在 08-10 这一期没有给 ⭐**：它是 Sonnet 提名的，写完精读后只满足「大型技术报告」一条。以后各期里非点名的 ⭐ 候选照这个尺度处理；为了省一次 Opus 精读和一次 tongtu，可以先看摘要判断它有没有可能满足两条，再决定要不要写。
- **规模**：每批入库约 15 个 Sonnet agent（约 150–200 万 token），每期精读每篇约 10–15 万 token（Opus），tongtu 每篇 0.6–2 美元。剩下 54 个批次、59 期。一期从抓取到合并大约一小时，主要在等打标签和 tongtu；可以在等一期的精读和译文时入库下一批。
- **MSRA 系统组没有覆盖到**：按人名检索基本没有命中。读者关心的话需要换办法找。
- **其他四个主题（Search & Rec、VLM、Diffusion、Embodied AI）还没有选论文**。读者的原话是「可以先从 llm + ai infra 开始」。

## 打分复盘怎么续

打分复盘由一个单独的长期线程负责：月度线程每合并一个入库 PR，就把批次和点名的论文告诉它。`docs/scoring-review.md` 截至 2026-12-01 分析了 105 篇（66 篇点名、31 篇 Search & Rec 清单、1 篇读者 boost、7 篇热点保送）。每入库一批，复盘线程让一个 Opus subagent 按同样的格式补上这一批里点名的论文：它的标签和分数、在本主题相关论文里的排名和第 15 名的分数、低分的原因（引用 scope 文件的原文和摘要的原文）、同批排在它前面的论文长什么样、改规则能不能救回来以及会放进哪些误报。只读论文池，不下载 PDF（要看的是打标签时能看到什么）。顶部的汇总随着证据更新。攒够一定数量后再向读者提改 `prompts/scope/*.md` 的建议，改之前要读者同意，并升级 `rules_version`。

## 排期

| 批次 | 主题 | 点名的论文 | 状态 |
|---|---|---|---|
| 2026-01-08 | llm | 2601.05242 GDPO: Group reward-Decoupled Normalization P | todo |
| 2026-01-12 | llm | 2601.07372 Conditional Memory via Scalable Lookup: A Ne | todo |
| 2026-01-27 | ai-infra | 2601.19092 Axe: A Simple Unified Layout Abstraction for | todo |
| 2026-01-29 | ai-infra | 2601.22076 Where Do the Joules Go? Diagnosing Inference | todo |
| 2026-01-29 | llm | 2601.21204 Scaling Embeddings Outperforms Scaling Exper | todo |
| 2026-01-30 | ai-infra | 2601.22813 Quartet II: Accurate LLM Pre-Training in NVF | todo |
| 2026-01-30 | llm | 2601.23045 The Hot Mess of AI: How Does Misalignment Sc | todo |
| 2026-02-05 | ai-infra | 2602.06036 DFlash: Block Diffusion for Flash Speculativ | todo |
| 2026-02-11 | llm | 2602.10604 Step 3.5 Flash: Open Frontier-Level Intellig | todo |
| 2026-02-16 | llm | 2602.14080 Empty Shelves or Lost Keys? Recall Is the Bo | todo |
| 2026-02-17 | llm | 2602.15763 GLM-5: from Vibe Coding to Agentic Engineeri；2602.15515 The Obfuscation Atlas: Mapping Where Honesty | todo |
| 2026-02-23 | ai-infra | 2602.18568 RPU -- A Reasoning Processing Unit | todo |
| 2026-02-25 | ai-infra | 2602.21548 DualPath: Breaking the Storage Bandwidth Bot | todo |
| 2026-02-26 | llm | 2602.22661 dLLM: Simple Diffusion Language Modeling | todo |
| 2026-02-27 | ai-infra | 2602.24286 CUDA Agent: Large-Scale Agentic RL for High- | todo |
| 2026-03-05 | llm | 2603.05498 The Spike, the Sparse and the Sink: Anatomy  | todo |
| 2026-03-12 | ai-infra | 2603.12201 IndexCache: Accelerating Sparse Attention vi | todo |
| 2026-03-16 | llm | 2603.14473 AI Can Learn Scientific Taste；2603.15031 Attention Residuals；2603.15569 Mamba-3: Improved Sequence Modeling using St | todo |
| 2026-03-27 | llm | 2603.26164 DataFlex: A Unified Framework for Data-Centr | todo |
| 2026-04-03 | llm | 2604.03128 Self-Distilled RLVR | todo |
| 2026-04-06 | ai-infra | 2604.04921 TriAttention: Efficient Long Reasoning with  | todo |
| 2026-04-07 | ai-infra | 2604.05091 MegaTrain: Full Precision Training of 100B+  | todo |
| 2026-04-08 | ai-infra | 2604.06664 Foundry: Template-Based CUDA Graph Context M | todo |
| 2026-04-09 | llm | 2604.07729 Emotion Concepts and their Function in a Lar | todo |
| 2026-04-14 | llm | 2604.12374 Nemotron 3 Super: Open, Efficient Mixture-of | todo |
| 2026-04-15 | ai-infra | 2604.13327 Event Tensor: A Unified Abstraction for Comp | todo |
| 2026-04-20 | ai-infra | 2604.17172 CCCL: In-GPU Compression-Coupled Collective  | todo |
| 2026-04-21 | ai-infra | 2604.19241 UniEP: Unified Expert-Parallel MoE MegaKerne | todo |
| 2026-04-27 | llm | 2606.19348 DeepSeek-V4: Towards Highly Efficient Millio | todo |
| 2026-04-30 | ai-infra | 2604.27085 Efficient Training on Multiple Consumer GPUs | todo |
| 2026-05-01 | llm | 2605.00768 Characterizing the Expressivity of Local Att | todo |
| 2026-05-04 | llm | 2605.02087 Model Spec Midtraining: Improving How Alignm | todo |
| 2026-05-05 | ai-infra | 2605.03375 Tutti: Making SSD-Backed KV Cache Practical  | todo |
| 2026-05-13 | ai-infra | 2605.13779 MinT: Managed Infrastructure for Training an | todo |
| 2026-05-13 | llm | 2605.13301 Achieving Gold-Medal-Level Olympiad Reasonin | todo |
| 2026-05-18 | ai-infra | 2605.17613 VeriCache: Turning Lossy KV Cache into Lossl | todo |
| 2026-05-21 | ai-infra | 2605.22781 DeltaBox: Scaling Stateful AI Agents with Mi | todo |
| 2026-05-21 | llm | 2605.22791 Gated DeltaNet-2: Decoupling Erase and Write | todo |
| 2026-05-26 | llm | 2605.26494 The MiniMax-M2 Series: Mini Activations Unle | todo |
| 2026-06-04 | llm | 2606.05405 Agents' Last Exam | todo |
| 2026-06-11 | llm | 2606.13392 MiniMax Sparse Attention | todo |
| 2026-06-15 | llm | 2606.15007 Nemotron 3 Ultra: Open, Efficient Mixture-of | todo |
| 2026-06-29 | ai-infra | 2606.30560 TraceLab: Characterizing Coding Agent Worklo | todo |
| 2026-07-03 | llm | 2607.02770 Gemma 4 Technical Report | todo |
| 2026-07-06 | llm | 2607.05394 Weak-to-Strong Generalization via Direct On- | todo |
| 2026-07-16 | ai-infra | 2607.14952 LongStraw: Long-Context RL Beyond 2M Tokens  | todo |
| 2026-07-17 | llm | 2607.15495 Verbalizable Representations Form a Global W | todo |
| 2026-07-27 | llm | 2607.24653 Kimi K3: Open Frontier Intelligence | done |
| 2026-08-03 | ai-infra | 2608.01526 An Internet for the KV Cache: Rethinking Cla；2608.01707 On Topology's Role in ML Training Performanc | todo |
| 2026-08-10 | llm | 2608.09888 BDH-CQ: In-Context Learning with Recurrent L；2608.09867 Stealing Reasoning Traces from Proprietary L | done |
| 2026-09-01 | llm | 2609.01343 SMELT: Scaling Laws for Compute-Matched MoE  | todo |
| 2026-09-10 | llm | 2609.10715 NCP-ArchPreview Technical Report: Moving tow | todo |
| 2026-09-17 | ai-infra | 2609.19969 DeepSeek-V4.1-Flash: Pushing the Limits of K | todo |
| 2026-09-17 | llm | 2609.19969 DeepSeek-V4.1-Flash: Pushing the Limits of K | todo |
| 2026-09-22 | ai-infra | 2609.26333 Disaggregated Quantization: Specializing LLM | todo |
| 2026-09-29 | ai-infra | 2609.36954 Purlin: Separating Orchestration from the Da | todo |
| 2026-09-30 | ai-infra | 2609.39131 Characterizing High Bandwidth Flash for LLM  | todo |
| 2026-10-06 | llm | 2610.08077 Self-Retrospection Distillation: Turning Pos | todo |
| 2026-10-08 | ai-infra | 2610.12242 TokenRouter: Efficient Serving System for To | todo |
| 2026-10-16 | ai-infra | 2610.23064 BaGuaLu-2: Taming Dynamic Memory Fluctuation | todo |
| 2026-10-20 | ai-infra | 2610.28577 Cache Engineering for Agents | todo |

已发布的两期：LLM 2026-07-27（#69，Kimi K3）、LLM 2026-08-10（#70，BDH-CQ、Stealing Reasoning Traces）。
