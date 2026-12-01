# 入库打分复盘：读者手选的 2026 年重要论文为什么分低

数据来源：`origin/main` 上的论文池 `data/papers/<batch>.json`（打标签的 Sonnet 只看到标题、分类、comment、摘要）、`prompts/scope/<topic>.md`、`pipeline/select.py` 的排序规则。「我推测」标出的是我的推断，其余是池子里的数据。

排名的算法照 `select.py`：相关 = 本主题 `score ≥ min_score`（0.45）；按 `score` 降序（复盘时 `data/heat/` 只有最近的快照，这几篇都没有热度加分，等于只按分数排）；每个方向先取最高的一篇（最多占一半名额），再按分数补满 `issue_cap`。同分时保持论文池里的顺序，池子按 arXiv 编号降序排，所以同分里**编号大的（投稿晚的）排前面**。

## 汇总（截至 2026-12-01，已分析 2 个批次、3 篇）

| | 篇数 | 论文 |
|---|---|---|
| 已分析 | 3 | 2607.24653、2608.09867、2608.09888 |
| 打分正确（≥0.75） | 1 | Kimi K3（0.95） |
| 低于 0.75 | 2 | 2608.09867（0.60）、BDH-CQ（0.48） |
| 落在切线上、靠同分顺序才进前 15 | 1 | 2608.09867 |
| 低于切线 | 1 | BDH-CQ（第 175 / 233） |

按原因归类（一篇可能有多个原因）：

1. **0.75 这条线除了技术报告基本够不着**（2 / 2 低分篇都受影响）。两个批次里 A（技术报告与模型发布）之外各方向的最高分：2026-07-27 是 0.68，2026-08-10 是 0.66。评分表 0.70–0.84 一档要求「rigorous evidence at real scale plus something reusable or surprising」，而 `score` 的权重项「scale and rigour (real models at meaningful size…)」「released weights/data/code」「technical reports from major labs」几乎都是训练侧的标准。非技术报告的论文实际上被压在 0.55–0.68 之间。
2. **分数扎堆，切线附近的排序是随意的**（1 篇）。2026-08-10 有 16 篇是 0.60、9 篇是 0.62，第 15 名正好落在 16 篇 0.60 里，进不进前 15 取决于 arXiv 编号的大小。
3. **评分表只认「规模、基线、开源」，不认新架构 / 新范式本身**（1 篇：BDH-CQ）。scope 的打分项里没有「新颖性」，小模型直接命中 0.45–0.54 一档的「small models only」「one benchmark」。
4. **安全类论文的价值维度不在评分表里**（1 篇：2608.09867）。对线上产品的实际攻击、真实泄露数据这类证据，评分表没有对应的一档。
5. **重要性来自摘要之外**（1 篇：BDH-CQ）。入库时 `src` 只有 `arxiv`，没有 HF / HN 信号；它是不是某条已知研究线的后续，摘要里也看不出来。

到目前为止的建议（细节见各篇）：

- 不改分数也能救切线附近的论文：同分时不按编号排，而用次级信号（有代码 / 数据发布、comment 里的会议或页数）打破平局，或者要求打分时在一批里拉开分差。这只能救 2 类问题。
- 给非训练类的强证据开一条通往 0.70+ 的路：安全方向加一句「在已部署的前沿产品上实际演示、并负责任披露的漏洞 / 攻击」可到 0.70–0.80。2026-08-10 用这个条件筛，只有 2608.09867 一篇命中。
- 给「小规模但新的架构或推理范式」一个例外：在公开、难的榜单上刷新记录（或成本—准确率前沿）并发布代码时，不套「small models only」那一行，可到 0.62–0.70。2026-08-10 只有 BDH-CQ 命中，同类的 ReLIT、Full-bandwidth transformer 不命中。
- 热度信号入库时还没有（HF Daily Papers 通常晚一天才出现，我推测，依据是入库在截稿当晚 21:07 ET 跑）。现有的热点榜保送（`hot.py`）在日常运行中能把这类论文补进来；复盘的一期要靠 `--must`。

---

## LLM（`llm`）

### 2607.24653 Kimi K3: Open Frontier Intelligence（批次 2026-07-27）——打分正确

- **标签**：A（技术报告与模型发布），score 0.95，`star_candidate` true，star_why「2.8T MoE 旗舰开放模型技术报告，含新注意力与 RL」；另有 vlm A 0.60。`affiliation` 为 Moonshot AI。
- **排名**：相关 120 篇中第 1；第 15 名（切线）0.58。第 2 名只有 0.68。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要把评分表顶档要的东西全写了——「2.8T parameter Mixture-of-Experts」「We release the full Kimi K3 model weights」「frontier-level performance」，comment 写「K3 tech report」，正好对上 0.85–1.00 一档的「A flagship model's technical report from a major lab」。这类论文评分表的规则写得最清楚，没有歧义。

### 2608.09867 Stealing Reasoning Traces from Proprietary LLM APIs（批次 2026-08-10）——落在切线上

- **标签**：J（安全与可靠性），score 0.60，`star_candidate` false。cats 为 cs.CR、cs.AI、cs.LG，comment 为空，没有代码链接，`affiliation` 为空。
- **排名**：相关 233 篇中第 15，正好是切线（第 15 名 0.60）。但 0.60 有 16 篇（第 15–30 名），它排在 16 篇的第一个，只因为它的 arXiv 编号在这 16 篇里最大。同分里换一篇编号更大的，它就会被挤出去。
- **热度**：入库时 `src` 只有 `arxiv`。当前热度快照（2026-11-30）里有一条 HN 记录，2 分，不影响排序。
- **诊断**：
  - 摘要里的证据并不弱，而且是真实世界的：「as we demonstrate across Anthropic, OpenAI, and Google」「By decoding 315,320 reasoning blocks scraped from public repositories, we recovered 367 Personally Identifiable Information (PII) artifacts and 182 credentials」「Following responsible disclosure, we propose concrete cryptographic and system-level mitigations」。
  - 但评分表的加分项对不上：「scale and rigour (real models at meaningful size, multiple seeds/benchmarks, strong baselines)」是训练实验的尺度；「released weights/data/code」——没有代码，按「evidence that is not stated … counts as absent」算没有；「technical reports from major labs」不适用。剩下唯一能用的是「findings that change common beliefs」，而 0.85 一档把它限定为「changes how people train or evaluate LLMs」，一个 API 设计上的漏洞不在里面。结果就落在「Solid and complete, but incremental」（0.55–0.69）的默认位置。
  - 两个批次里 J 方向最高只有 0.66 / 0.68（见下方对比），说明不是这一篇被低估，而是评分表让安全论文整体上不去。
  - 我推测 cs.CR 主分类也让打标签的 agent 把它看成「安全圈的论文」而不是 LLM 核心问题，依据是 summary_zh 只写了机制（「利用加密推理块可跨会话、用户和模型互换的漏洞」），没提它在三家前沿厂商上演示、泄露了真实凭证。
- **对比（同批次排在它前面的）**：
  - 2608.08471 Yesterday's Shield, Today's Spear（J，0.66）：Sangfor 线上运行的自进化护栏，「Since April 2026, SESG has been the primary update pipeline of Sangfor's guardrail」，并「release 9 test sets」。有发布、有生产部署、有基线（「outperforms static guardrails from 0.6B to 9B」），评分表的每一项都能对上，所以高 0.06。
  - 2608.07222 Skaling（B，0.62，HF 补充论文）：一个缩放律的函数形式，「reduces … MAPE by 1.5-3x」「approximately 10x less compute」。没有代码、没写模型规模，但属于「pre-training recipes … scaling laws」这类评分表默认看重的训练话题。
  - 2608.08800 Instability of LLM Pre-Pretraining（B，0.62）：小模型、多语言、多种子复现，结论是之前的收益「depend heavily on the experiment setup and the choice of random seed」。命中「findings that change common beliefs」，但证据规模比 2608.09867 小得多。
- **建议**：在 scope 的 J 方向（或 0.70–0.84 一档的 Typical paper）加一句：「在已部署的前沿产品（具名厂商的 API / 产品）上实际演示的攻击或漏洞，有量化的真实影响并经负责任披露」可到 0.70–0.80。
  - 误伤检查（2026-08-10，相关 233 篇）：摘要里点名 Anthropic / OpenAI / Gemini / GPT-5 / Claude 的 J、H 方向论文有 4 篇：本篇、2608.09164 CIDER（隐私偏好数据集，0.55）、2608.08212 Continuation Framing（涌现错位的上下文实验，0.58）、2608.10008 LLM 推荐器幻觉校准（0.45）。后三篇只是在这些模型上做评测，不是对产品的攻击，按「演示的攻击 + 真实影响 + 披露」三个条件都不命中。这个条件在本批次只放进 1 篇。
  - 即使不改规则，同分打破平局的方式也该改（见汇总），否则这篇进不进前 15 是运气。

### 2608.09888 BDH-CQ: In-Context Learning with Recurrent Latent Reasoning（批次 2026-08-10）——低于切线

- **标签**：F（强化学习与推理），score 0.48，`star_candidate` false。cats 为 cs.NE（主）、cs.AI、cs.LG、stat.ML；comment 只有代码链接 `https://github.com/pathwaycom/arc-task-gen`；`affiliation` 为空。
- **排名**：相关 233 篇中第 175；0.48 有 16 篇并列。切线（第 15 名）0.60，差 0.12。
- **热度**：入库时 `src` 只有 `arxiv`，没有 HF / HN 信号。当前热度快照里也没有它。它是全年 HF 点赞最多的论文（来自读者），但这个信号在打标签和出刊时都不存在。
- **诊断**：
  - 评分表 0.45–0.54 一档的 Typical paper 是「One model family or one benchmark, small models only, or gains within noise」。摘要正好命中两条：「A 150M-parameter configuration」（small models only）、只在「the public ARC-AGI-1 evaluation set」上评测（one benchmark）。按规则，0.48 是**规则的正确执行**，不是 agent 的失误。
  - 摘要里最强的论点是「breaks through the previously reported ARC-AGI-1 cost-accuracy Pareto frontier, establishing a new state of the art in benchmark cost efficiency」，以及「without verbalizing its intermediate reasoning」的潜空间推理。评分表的权重项（规模、基线、开源权重、大厂技术报告、改变共识的发现、可复用的配方）没有一项是「新架构 / 新推理范式」。代码确实发布了（comment 里有 GitHub），但开源只是加分项之一，抵不过「small models only」。
  - 相关性本身也处在边缘：scope 要求研究对象是「(text) large language models」，而 BDH-CQ 不是语言模型，ARC-AGI 是网格谜题。agent 仍然打了 llm 标签，方向选了 F（推理）而不是 C（架构）。我推测 agent 把它当成「推理方法」看，而不是「架构」，依据是 summary_zh「用循环记忆吸收示例并在潜空间推理，150M 参数在 ARC-AGI-1 达 29.5% pass@2」把重点放在推理成绩上。
  - 摘要没有交代 BDH 是什么。我推测（依据是我自己的背景知识，不是池子里的数据）BDH 是 Pathway 之前发表的「Dragon Hatchling」类脑架构，这篇是那条研究线的后续；摘要里「BDH-CQ」没有展开，打标签的 agent 无从知道它的来历，也看不到社区关注度。
  - 摘要本身并不低调（有「new state of the art」），所以「摘要写得太谦虚」不是这一篇的原因。
- **对比（同批次排在它前面的）**：
  - 2608.09119 Motif 3: Technical Report（A，0.76，唯一的 `star_candidate`）：「314 billion total parameters」「pretrain … on approximately 12.5 trillion tokens」「competitive performance against leading open weight models」。规模和「technical reports」两项拉满。
  - 2608.09703 Matryoshka Language Model Suites（C，0.62）：同是架构方向，「500M, 1.5B, and 3B sub-models」「36% less training compute」「improving the throughput of speculative decoding by 14-26%」「ablate key architectural choices」。规模也不大，但有基线（「on par with independently trained baselines」）、有消融、有可复用的配方，正好是「Solid and complete」一档。
  - 2608.08888 Full-bandwidth transformer（C，0.55）：同样做「non-verbalized computation」的潜空间反馈，「1B-parameter … on up to 400B tokens」，比 BDH-CQ 规模大、在多个基准上评测，所以高 0.07。
  - 同分 0.48 的 2608.08113 ReLIT（F）：同是「recursive latent」推理，TinyLlama-1.1B + 可训练的递归块，只在 GLoRE 上评测，没有代码。和 BDH-CQ 在评分表眼里是同一类。
- **建议**：
  1. 在 scope 的打分说明里加一个例外：「全新的架构或推理范式（不是现有 Transformer / 注意力的变体），在公开、难的榜单上刷新了记录或成本—准确率前沿，并发布代码：不套用『small models only』那一行，可给 0.62–0.70」。0.62 已经能进 2026-08-10 的前 15。
     - 误伤检查（2026-08-10）：相关论文里摘要同时含「state of the art / Pareto / new record」和代码链接或「release」的只有 2 篇：BDH-CQ 和 2608.07862 SurakshaEval（一个 benchmark，不是架构，不命中）。同类的 ReLIT（没有代码、没有刷新公开榜单）、Full-bandwidth transformer（没有榜单记录、没有代码）不命中。所以这个例外在本批次只放进 1 篇。风险在于「全新范式」要靠 agent 判断，可能被宣传性摘要利用；要求「公开榜单 + 发布代码」两个可核对的条件，能挡掉大部分。
  2. 相关性：scope 的 C 方向写的是「looped/recurrent-depth models」，可以补一句「非语言模型的新序列架构，如果主张可用于语言 / 推理，也算 C」，避免它被归到 F 和推理论文比基准分数。
  3. 热度：入库时拿不到。日常运行里，`hot.py` 对榜单前 10 中有任意主题标签的论文都会保送（`place()` 只看 `tags`，不看 `min_score`），所以它在 HF 上热起来后会被热点保送补进那一期，这个机制已经覆盖了。复盘的一期只能用 `--must`。
