# 入库打分复盘：读者看重的论文为什么分低

研究对象有三类：回顾刊里读者点名的 2026 年重要论文（`data/retro_plan.json`）；读者看重的 2026 年搜广推论文清单（「Search & Rec 清单」，不在 `retro_plan.json` 里，按回顾批次入库、按回顾刊的方法复盘）；日常运行中读者 boost、热点榜保送的论文（`data/boosts.jsonl`）。数据来源：论文池 `data/papers/<batch>.json`（打标签的 Sonnet 只看到标题、分类、comment、摘要，看不到作者）、`prompts/scope/<topic>.md`、`pipeline/select.py` 的排序规则、热度快照 `data/heat/`、热点榜 `site/data/hot/`、已发布的各期 `site/data/<topic>/<key>.json`。「我推测」标出的是推断，其余是数据。只读论文池，不读 PDF。

排名的算法照 `select.py`：相关 = 本主题 `score ≥ min_score`（0.45）；排序分 = `score` + 热度加分 `min(0.15, 0.04·log2(1+HF/5) + 0.04·log2(1+HN/20))`，加分只给本批 arXiv 论文（HF / HN 补充论文没有）；每个方向先取最高的一篇（最多占一半名额），再按排序分补满 `issue_cap`。同分时保持论文池里的顺序。池子的顺序是 `fetch` 的查询顺序：按 6 个分类一组查询、组内按提交时间降序拼起来，所以同分时带 cs.AI、cs.AR、cs.CL、cs.CV、cs.DB、cs.DC 任一分类的论文整体排在只有 cs.LG、cs.IR、cs.RO 等分类的论文前面，组内才是投稿晚的在前（2608.09867、Quartet II 两节都受这一点影响）。

读数据时要注意四点：

- **规则版本**。2026-11-23、11-24、11-25 三个论文池是按 v1 规则打的标签：那时 scope 还没有分档表，打分说明只有一句（如 LLM 的「Incremental prompt tricks or single-benchmark gains ≈0.2–0.4; solid papers ≈0.5–0.7; ≥0.8 only for outstanding ones」），也没有「Use the whole range and two decimals」，分数基本是 0.05 的倍数。分档表是 #42（2026-11-28）加的，之后入库的批次（11-27 起，以及全部回顾批次）用的是现行规则。#82（2026-12-01 08:19 UTC）又升了一版（llm v5、ai-infra v6、search-rec v7），2026-05-04 起的回顾批次和 search-rec 的回顾批次用新规则，1–4 月和 05-01 用旧规则；Search & Rec 清单的 26 个批次（01-05 至 04-16）是 #82 之后才入库的，三个主题都用新规则。
- **回顾批次拿到的是论文的最新版本**。回顾入库时 arXiv 返回的是当前的标题、摘要和 comment，不是 v1。2601.19092 的 comment 已经写着「Accepted to ASPLOS 2027」，标题也是改过的 TIRx。所以回顾批次的分数可能高于当天日常入库会打出的分数，标题改过的论文（2601.19092、2604.17172）尤其要注意。其他例子：2602.15515 的「Accepted at ICML 2026 (Oral presentation)」、2602.06036 的 ICML camera-ready、2026-03-16 HorizonMath 的「ICML AI4Math Best Paper Award」；2609.39131 的 comment 是「v3: updated results and revised text. Accepted to the RAISE-Arch workshop at MICRO 2026」，摘要里的数字是 v3 的。不过录用信息没有被系统地用来加分，所以把回顾批次的分数当作日常运行的上限即可。
- **热度快照从 2026-11-26 才开始存**。在这之前就涨完的论文，热点榜上看不到它们的新增。
- **跨批次统计的池子数不同**。各节的跨批次统计按写的时候 main 上有的池子算，池子数随复盘进度增加：较早的统计多数是 77 个现行规则池子；Search & Rec 清单最后 7 篇（03-19 至 04-16）用 86 个；09-01、09-10 和 10 月的 6 篇用 83 个（只看 #82 之后的新规则池子时是 50 个）；09-17 至 09-30 的 4 篇用 94 个。写数字时注明了池子数，不同口径的数不相加。

## 汇总（截至 2026-12-01，已分析 96 个批次、122 篇）

| 来源 | 篇数 |
|---|---|
| 回顾刊点名（`data/retro_plan.json`） | 76 |
| Search & Rec 清单（读者看重的 2026 年搜广推论文） | 38 |
| 读者 boost | 1 |
| 热点保送 | 7 |

| 结果 | 篇数 | 论文 |
|---|---|---|
| 打分正确（≥0.75 且提名 ⭐） | 32 | Kimi K3、DeepSeek-V4（llm）、Nemotron 3 Super、GLM-5、Engram、Attention Residuals、Step 3.5 Flash、Emotion Concepts、TokenMixer-Large、Mamba-3、DualPath、Joules、MegaTrain、RoundPipe、MinT、MiniMax Sparse Attention、MiniMax-M2、Nemotron 3 Ultra、UniPinRec、TokenMinds、GenPage、Gemma 4、RecGPT-V3、Nemotron ColEmbed V2、Semantic Search At LinkedIn、LinkedIn Feed SR、ULTRA-HSTU（Bending the Scaling Law Curve）、GLIDE、OneSearch-V2、GenRec、BaGuaLu-2、DeepSeek-V4.1-Flash |
| 进了前 N，但没有 ⭐ 提名 | 64 | Embedding 缩放、GRAB、IDProxy（0.74）、Model Spec Midtraining、Tutti（0.73）、LLaTTE、DFlash、Gold-Medal Olympiad Reasoning、VeriCache、HyFormer、ViDoRe V3、OpenResearcher（0.72）、LongStraw（0.71）、Obfuscation Atlas、TraceLab、LACONIC、OneRanker、NCP-ArchPreview（0.70）、UCCL-Zip、IndexCache、Kunlun、DeltaBox、LEAPS、F2LLM-v2、SMELT（0.68）、AgentIR、QuaSID（0.67）、Event Tensor、UniEP、CUDA Agent、TIRx、Hot Mess、Empty Shelves、Agents' Last Exam、Better Rankers, Worse Retrievers、MDL、MSN（0.66）、Copilot（0.65）、生成式推荐泛化、SID 分词器评测、CARE、SIDReasoner、Disaggregated Quantization（0.64）、Rerank Before You Reason、KuaiSearch、NEO、LRAT（0.63）、dLLM、GDPO、Gated DeltaNet-2、Direct-OPD、Agentic-R、WideSeek-R1、TokenRouter、Cache Engineering for Agents、Purlin（0.62）、Foundry（0.61）、Global Workspace、UniGRec、HiSAC、CaRR、UniMixer（0.60）、TriAttention、Cold-Start 复现（0.58） |
| 落在切线上、靠同分顺序才进 | 2 | 2608.09867（0.60）、Spike & Sink（0.62） |
| 低于切线 | 21 | Principled Synthetic Data（0.62，合期后第 24）、ReSID、MM-BRIGHT（0.58，合期后第 25）、OneLive、Self-Retrospection Distillation（0.56）、Self-Distilled RLVR、DataFlex、Scientific Taste（0.55）、Quartet II（0.50，打标签异常）、Stable GDN-2、Solve Vision with Code、LAFB、HBF 刻画（0.50）、BDH-CQ、Local Attention 表达能力、RecPilot（0.48）、RPU（0.47）、Topology's Role（0.46）、ProxyGenBench、StateWeaver、Boundary-Aware（0.45） |
| 低于 `min_score`（未收录） | 2 | Motion Mamba 2.0、An Internet for the KV Cache（0.40） |
| 全部入选（相关篇数少于上限） | 1 | FP64（0.48） |

Search & Rec 清单论文的排名按日常运行的出刊方式算：search-rec 一周出两期，同一周的批次合成一期（如 02-02 至 02-04），合期后的切线一般比单个批次高。按单个批次算时 ReSID（单批第 12）、Principled Synthetic Data、MM-BRIGHT（单批第 5）都会入选，它们放在「低于切线」是合期的结果；这三篇各自的小节写了两种口径的排名。

结论：

- **按规则执行的错误很少**。大多数低分论文是摘要里没写出评分表要的证据（规模、强基线、数字、发布），按「evidence that is not stated counts as absent」就是这个分。真正打错的只有 Quartet II 一篇（一个子批次被整批打成 0.50，P7 已修）；P7 上线后，VeriCache 所在的子批次也被整批打成 0.50，补跑后它从第 30 回到第 4。search-rec 有另一种执行偏差：摘要写了具名平台的部署或线上实验，agent 漏读了这一句（`affiliation` 也空着），分数偏低，LAFB（YouTube，0.50）明显打低，QuaSID、HiSAC、MDL 偏低约 0.03（见原因 5、P8）；平台没具名时同样会漏读线上结果，清单之外的 LWGR（0.53）、QualEQS（0.54）写了线上数字，被放进了 0.45–0.54 档。LLM 也有一篇分档内偏低：Self-Retrospection Distillation（0.56）的证据（代码、10 个任务、多个规模、0% 到 60.6% 的数字）和同池拿到 0.62–0.63 的 RL / 蒸馏方法论文相当，要 0.60 才进前 15；这类单篇偏低 P7 查不到，规则也修不了。
- **点名论文的「低分」大多是够不着 ⭐ 提名，不是进不了刊**。122 篇里 96 篇进了前 N（含打分正确的 32 篇），这些论文在日常运行中会出现在那一期，⭐ 由主会话读全文决定。真正被漏掉的是低于切线的 23 篇（含未收录 2 篇），其中 3 篇 search-rec 清单论文只是因为合期被挤出。
- **问题集中在三处**：评分表缺某些价值维度（原因 3、4、11、12）；摘要之外的信号在打标签时看不到（原因 5、6）；出刊和热点榜的机制（原因 2、6、8，P2、P3 已修）。

### 原因（一篇可能有多个）

1. **0.70 以上要求摘要写出规模、强基线和数字，没写的按没有算**（GDPO、TIRx、Copilot、IndexCache、Foundry、Tutti、Model Spec Midtraining、Scientific Taste、Self-Distilled RLVR 等）。这条规则本身合理，问题在于摘要笼统的好论文和摘要笼统的普通论文在入库时分不开。具体的边界：
   - LLM 的 B、C、E、F 等方向：摘要没有规模和数字，上限约 0.69；写了规模和对照能到 0.70–0.74（Embedding 缩放 0.74、Model Spec Midtraining 0.73，后者只有一个模型、没有发布）；再写出具体数字才过 0.75。出处能从模型名或系列名认出来时，没有数字也能过 0.75（GLM-5 0.90、Attention Residuals 0.86）。Gold-Medal Olympiad Reasoning（0.72）有规模和可复用的配方，但只有一个没点名的 30B-A3B 模型，「gold-medal-level」没有分数，没有对照和发布；40 个池子里 F 方向 ≥0.75 的 5 篇都写了具名模型或具体成绩（MaxProof 0.78、Goedel-Architect 0.76），或有推翻已有结论的发现。Gated DeltaNet-2（1.3B、四个点名的强基线、有代码和 NeurIPS 录用，没有一个结果数字）0.62。Direct-OPD（0.62）只有一个 1.7B 的学生模型、AIME 2024 一个数字和自建的 RL 对照，没写发布；同池五个模型、三个榜单、结论反直觉的 Rethinking OPSD 0.72。83 个现行规则池子里 F 方向 ≥0.75 的 8 篇没有一篇是蒸馏方法，标题带「distill」的 F 方向打分 109 次，最高 0.72；Self-Retrospection Distillation（10 个任务、代码、多个规模，没有点名模型）0.56，低于同池证据相当的论文。C 方向：50 个新规则池子里 ≥0.75 的 4 篇（MiniMax Sparse Attention、LongCat Sparse Attention、LatentMoE、Loopie）都有发布或可认出的出处；两样都没有的最高 0.74（HySparse），SMELT（54B、四档规模、缩放律、6.8–18.0% 的 FLOPs 节省）0.68，NCP-ArchPreview（8.9B、5.73T token、点名 OLMo-3-7B 和四个数字，出处「Intern-NCP Team」只在作者栏）0.70。H、I、J 方向见原因 10。
   - AI Infra：37 个现行规则池子里 ≥0.75 的 19 篇，14 篇在「GPU 型号 / 主流框架或厂商库 / 代码」里占两项以上，2 篇是只点名 GPU 的测量论文，新的池子里同样：VeriCache 三项都不占（GPU、模型、vLLM / LMCache 都只在正文），0.72；DeltaBox 只有代码、对照没点名，0.68；TraceLab 是真实使用的轨迹、发布了数据集，但没有 GPU、对照，四条发现没有数字，0.70，测量 / 刻画类过 0.75 都要摘要写出数字和硬件（Joules、Model Parking Tax）。其余 3 篇靠生产负载（DualPath、Valve）或大模型规模（ZeRO-Prefill；之后的 MinT 也是这一类：1T 级模型、百万适配器，没写 GPU、主流对照和代码，0.76）。只占一项不够：Tutti 点名了 vLLM 和 LMCache、有数字，0.73；TokenRouter（代码、NeurIPS，「2.01-64.15x」对没点名的「existing systems」）和 Cache Engineering for Agents（代码和四个数字，没写 GPU、模型和框架）都是 0.62，出自同一个组；LongStraw 只占代码一项，有两个具名模型和 2M token，但摘要没有一个结果数字，0.71（它的摘要被截断，见「摘要截断」）；反过来占两项也不保证过线：Fleet 写了 AMD MI350 和 vLLM 对照、没有代码，0.64；2026-04-20 的 63 篇相关论文没有一篇占全，整批最高 0.68；2026-10-20 的 40 篇相关论文没有一篇写生产部署或对比 vLLM / SGLang，整批最高 0.62（Cache Engineering），10-08 整批最高 0.64。干净的对照：同为冷启动、数字量级相当，FlashBoot 写了 GB300 NVL72、SGLang、DeepSeek-V4 和代码，0.77；Foundry 只写了模型和数字，0.61。三项都不占、也没有实验数字的论文停在 0.45 上下：08-03 的 Topology's Role（解析推导 Clos 和 torus 上的集合通信，0.46）和 An Internet for the KV Cache（设想论文，0.40）。09-22 的 Disaggregated Quantization（E，0.64）点名了 llama.cpp、vLLM 和 Qwen 3 / Gemma 3，有实测的 1.78 倍首 token 加速，但没写硬件型号、没有代码，加速的对照是同框架里的 weight-only 基线，只占约一项；同一思路、写了 H100 的 FuTransformer 0.66。09-29 的 Purlin（C，0.62）写了 A100、H200、B200 和接入 SGLang，对照只写「baselines」、没点名 NCCL，没有代码；94 个池子里讲集合通信的 C 方向论文点名 NCCL 一类库的 8 篇中位数 0.65，没点名的 25 篇 0.57，过 0.70 的 4 篇里 3 篇点名了 NCCL（NCCL M2N 0.76、Every Microsecond Matters 0.76）。
   - Search & Rec：有部署或线上信号的工业论文分数在 0.68–0.82，能不能过 0.75 不由某一项证据决定。48 个池子里，新增池子的 6 篇 ≥0.75 工业论文没有一篇写参数量；写了参数量和三个线上数字的 HeMix 0.73，同一个子批次里证据更少的 SARM 0.77；具名平台加线上数字的 SORT（AliExpress）、Multi-Value（淘宝）0.74，GenFacet（京东）、SIREN（微信）0.68；只有部署、没有线上数字的 Kunlun（Meta Ads）、AIGQ（淘宝）0.68。参数量、用户规模、具名平台、线上数字单独都不能保证过线（LLaTTE 0.72、Kunlun 0.68）。之后的 4 个池子也一样：≥0.75 的 GenPage 0.82、UniPinRec 0.80、TokenMinds 0.78、Recommendation as Generation 0.77 都没写参数量，GenPage 和 TokenMinds 连线上数字都没有；具名平台加线上数字的 COTTI（飞猪）0.55、元宝搜索 0.74，2TB 参数加十亿级日请求的 LeAP 0.55。07-17 那一期里具名平台加线上 A/B 数字的三篇：RecGPT-V3（淘宝）0.80、Yandex 广告 0.70、快手 RECAP（RecSys 2026）0.70。Search & Rec 清单的 19 个池子里也没有反例（细节见「Search & Rec 清单批次的误伤检查」）：01-19 至 02-04 的 6 个池子里有部署或线上信号的工业论文没有一篇过 0.75，GRAB（百度，全量上线，两个线上数字）0.74，SparseCTR（平台没具名，线上数字、缩放规律和代码）0.74，所以代码也不能保证过线，HyFormer（十亿级数据、点名 LONGER 和 RankMixer、线上 A/B 没有数字）0.72，DOS（美团，数亿用户）0.66；02-09 至 02-24 的 5 个池子里 ≥0.75 的 3 篇都没写参数量，Semantic Search At LinkedIn（0.80）线上效果没有数字，ULTRA-HSTU（0.82）平台没具名，具名平台加线上数字的 MDL（抖音搜索）0.66、HiSAC（淘宝「猜你喜欢」，+1.65% CTR）0.60，具名平台部署、线上没有数字的 MSN（抖音，KDD 2026）0.66、LAFB（YouTube，WWW 2026 Companion）0.50；另外 8 个池子里写了部署或线上实验的工业论文 10 篇，没有一篇写参数量，GLIDE（Spotify，两个线上数字）0.80，IDProxy（小红书，日活上亿、RecSys 工业 Oral、没有线上数字）0.74，OneRanker（微信视频号，GMV +1.34%）0.70，LEAPS（淘宝，只有 A/B 字样）0.68，QuaSID（快手，5% 流量、两个线上数字）0.67，DoorDash 意图理解（SIGIR，95% 搜索曝光）0.66，Cold-Starting Podcast Ads（Spotify，WSDM，−22% eCPS、+18–24% 播放率）0.63，同一家平台、线上数字更大的 Podcast Ads 比 GLIDE 低 0.17。清单最后 7 个池子（03-19 至 04-16）里写了部署或线上实验的工业论文 12 篇，没有一篇写参数量，也没有反例：具名平台加线上数字的 GenRec（京东，一个月 A/B，SIGIR）0.78、KARMA（淘宝，GMV +0.9%）0.74、OCP（京东，UCXR +12.97%、GMV +8.9%，5 页）0.66；平台没具名、有线上数字的 OneSearch-V2（三个线上数字、代码）0.76、RCLRec 0.73、GateSID（WSDM）0.63、UniScale（CIKM）0.60、QualEQS 0.54、LWGR 0.53。同为京东、线上数字更大的 OCP 比 GenRec 低 0.12。0.74 是一个停留点：77 个现行规则池子里 search-rec 打 0.74 的 12 篇（10 篇是工业论文）、0.75 的 0 篇、0.76 的 6 篇，llm 是 8 / 0 / 13，ai-infra 是 7 / 1 / 15；`affiliation` 非空、摘要写了线上或部署并带百分比数字的 search-rec 论文 31 篇，≥0.75 的只有 5 篇。我推测同一个 agent 在一个子批次里倾向于只给一篇过 0.75，但只有 3 个子批次可以检验，下不了结论。清单的池子里有两个相关的观察：GRAB、SparseCTR、HyFormer 各自是所在子批次的 search-rec 最高分，没有竞争也停在 0.72–0.74，这个推测解释不了它们；03-18 的 b6 里 GLIDE（0.80）和相邻的 NEO（没写平台、只有离线，0.63）由同一个 agent 打分，两个分数和证据一致。还有一个和分数相关的信号：77 个现行规则池子里，按关键词粗筛出摘要写了具名平台、又写了部署或线上实验的 search-rec 论文 90 篇（Douyin Multimodal Embedding 在 08-03、08-10 两个池子各出现一次，按第一次计；关键词筛选会混进少数只是提到平台的论文）；`affiliation` 填了的 49 篇中位数 0.68、22 篇 ≥0.70、8 篇 ≥0.75，为空的 41 篇中位数 0.60、5 篇 ≥0.70、1 篇 ≥0.75。只看写了线上百分比数字的 42 篇：填了的 22 篇中位数 0.70（12 篇 ≥0.70），为空的 20 篇中位数 0.60（3 篇 ≥0.70）。几份统计的关键词口径不同（上面的 31 篇、这里的 42 篇、summary_zh 一条的 59 篇），篇数对不上，方向一致。`classify.md` 的例子正是「"online experiments at AliExpress" → "AliExpress"」，所以为空是漏填。我推测漏填和部署没被计分是同一次漏读的两个结果（LAFB、HiSAC、MSN、QuaSID、Kunlun、COTTI），不是漏填导致低分；反例是 ULTRA-HSTU（摘要没有平台名可填，0.82）和 FLUID（没写平台名，`affiliation` 为空，0.74）。
2. **分数扎堆，切线附近的排序是随意的**（2608.09867、Spike & Sink、ReSID、MM-BRIGHT；v1 批次普遍）。2026-08-10 第 15 名落在 16 篇 0.60 里；v1 的 11-25 批次 LLM 79 篇只有 6 个不同分数。#42 加了「两位小数」后已经缓解，现行规则下 llm 每批有 18–23 个不同分数，但切线上仍常有 9 篇左右同分。search-rec 的离线方法论文有同样的问题：77 个池子里 F 方向讲语义 ID 或分词、没写线上、部署或工业数据的 40 篇，分数在 0.45–0.64，和证据多少关系不大（ReSID 写了 10 个数据集、平均 10% 以上的提升、122 倍的成本下降和代码，0.58；没有数据集名和数字的 UniGRec 0.60）。02-02 至 02-04 合成一期后切线落在 0.62，ReSID 因此进不了刊。一周出两次的主题合期后同样会扎堆：01-12、01-13、01-14 合成一期时，第 14 到第 25 名是 12 篇 0.58，MM-BRIGHT 是最晚的批次、池子位置靠后，排第 25 被折叠，而它在单批里是第 5。
3. **新架构和理论论文只有在大规模、强基线下才拿得到高分**（BDH-CQ、Local Attention 表达能力、Stable GDN-2）。评分表不惩罚新架构（Engram 0.86、Gecko 0.72），但 150M、一个榜单的新范式直接命中「small models only」。形式化证明不算证据：37 个池子里摘要写了证明或定理的 LLM C、D、H 方向论文 36 篇，分数 0.30–0.58，中位数 0.50；专门研究表达能力的 6 篇在 0.30–0.49。AI Infra 一侧也一样：Topology's Role（08-03，C，0.46）只有解析结果，没有测量和数字；77 个现行规则池子里讲训练 / 推理网络拓扑的 C 方向论文 10 篇在 0.42–0.64，写了数字和「scale-up 带宽过度配置」结论的 Rethinking Network Topologies for MoE Serving 0.64，没有数字的 4 篇在 0.44–0.52。把训练失败追到机制的诊断类论文也没有对应的项。强基线加代码能让 1B 级的架构论文从 0.50 一档升到 0.62、进入前 15（Gated DeltaNet-2；Stable GDN-2 是 v1 规则下的 0.50），没有大规模和数字到不了 0.70：60 个池子里讲线性注意力、状态空间、delta 规则的 llm C 方向论文 90 篇，≥0.68 只有 3 篇（Olmo Hybrid 0.82、Mamba-3 0.78、M²RNN 0.68）。
4. **某些价值维度不在评分表里**：对已部署前沿产品的攻击（2608.09867，S1 已加）、具名产品的线上 A/B（Copilot，S3 已加）、编译器的跨后端通用和追平厂商库（TIRx，S4 已加；Event Tensor 是同组作者的同类论文，但不声称追平厂商库，S4 覆盖不到）。
5. **重要性来自摘要之外**（几乎每篇）。打标签的输入没有作者，「technical reports from major labs」只能从标题、模型名和 comment 推断（Engram 看不出是 DeepSeek）；研究线的来历（BDH-CQ、TIRx）、发表后的采用（GDPO、DFlash）、社区热度，入库时都看不到。反过来，出处能认出来时会抬分：Mamba-3 的摘要证据不如同批 0.68 的 M²RNN，却到了 0.78（star_why「状态空间架构新一代，ICLR 2026」）。在 search-rec 出处不是瓶颈：LLaTTE 能认出是 Meta，仍停在 0.72；Kunlun 的摘要写了 Meta Ads，但 `affiliation` 没填、summary_zh 漏了部署，出处没有被当作证据，0.68。AgentIR、生成式推荐泛化的价值来自研究方向和作者组，入库时看不到。Gated DeltaNet-2 的代码地址写着 NVlabs，`affiliation` 没填，系列名和 NeurIPS 也没有抬分，和 Mamba-3 不一致；VeriCache 的作者组打标签时看不到；LongStraw 的代码地址写着 MindLab-Research（和 MinT 同组），Direct-OPD 的项目主页域名指向字节和清华，`affiliation` 都没填。正面的例子：MiniMax-M2，以及 MiniMax Sparse Attention 和 MaxProof 的出处能从标题或摘要认出（「MiniMax」「MiniMax-M3 series」），是 06-11 llm 的第 1、第 2。Search & Rec 清单里：HyFormer 的基线 LONGER、RankMixer 都是字节的线上模型（和 0.80 的 TokenMixer-Large 同一条研究线），摘要没写平台，`affiliation` 按规则为空，基线名没有被当作出处线索；OneLive（0.56）属于快手的 One 系列生成式推荐，摘要没写快手，作者看不到，同系列写了平台和数字的 OneMall 0.68、OneRanker 0.70，差距和证据一致，系列名没有抬分；QuaSID 的摘要写了「online A/B test on Kuaishou e-commerce」，`affiliation` 却为空，summary_zh 也漏了 A/B（同一条研究线的 AdaSID 也一样，0.66）；平台没具名时同样会漏读线上结果，只是 `affiliation` 为空是对的、这一侧看不出来：清单最后 7 个池子里 GateSID、UniScale、QualEQS、LWGR 写了线上数字，summary_zh 都漏了线上结果，分数 0.53–0.63（见 summary_zh 一条和 P8）；CaRR 的代码地址写着 THUDM、OpenResearcher 的写着 TIGER-AI-Lab，`affiliation` 都没填；LACONIC、RecPilot 的价值来自研究方向和作者组，入库时看不到。发布检索模型的论文要从模型名认出处：86 个池子里 B 方向发布了模型、跑了 MTEB / BEIR / MMEB / ViDoRe 的 23 篇中位数 0.62，过 0.75 的只有出处可认的 Qwen3-VL-Embedding（0.82）和 Nemotron ColEmbed V2（0.76）；F2LLM-v2 写了「ranks first on 11 MTEB benchmarks」、发布了 8 个规模的模型和数据，没有分数、出处认不出，0.68（我推测差距主要来自出处，P4 能起作用）。UniMixer 的摘要以 TokenMixer 为推广对象，和 HyFormer 一样，基线名没有被当作出处线索；LRAT（agent 轨迹训练检索器）、SIDReasoner、Cold-Start 复现的价值来自研究方向，入库时看不到。NCP-ArchPreview 的出处「The Intern-NCP Team」只在作者栏，摘要证据（8.9B、5.73T token、点名 OLMo-3-7B 和数字）和旧规则池子里靠「Olmo」系列名拿到 0.82 的 Olmo Hybrid 相近，0.70。08-03 的两篇 AI Infra 点名论文，我推测价值主要在作者组（我的背景知识，没有核对）：An Internet for the KV Cache 的作者有 Junchen Jiang（CacheGen / LMCache 这条 KV cache 复用研究线），Topology's Role 的作者有 Ratnasamy、Shenker 等网络研究者；摘要和 comment 都没有能认出出处的信息。
6. **每日主题出刊时热度加分基本为 0**（Stable GDN-2、Solve Vision with Code）。HF Daily 的日期比 arXiv 公布晚 1–2 天，每日主题在入库后约 40 分钟出刊，11-27、11-30 两批出刊时本批 arXiv 论文在 HF、HN 上都是 0 篇。对 LLM 和 AI Infra，热点保送是唯一的热度通道；一周出两次的主题，较早批次的论文出刊时已有热度，加分还有用。
7. **跨在两个主题之间的论文，每个主题只按自己的维度计分**（Solve Vision with Code、Motion Mamba 2.0、CUDA Agent、TriAttention、DeepSeek-V4）。有的只打了一个标签（S5 已加，但新规则的 4 批里仍漏了 1 篇）；打了两个的，两边都按「不是本主题核心」给分（CUDA Agent ai-infra 0.66、llm 0.55）。摘要对两个主题各写出了评分表要的证据时，两边都能拿高分（MiniMax Sparse Attention：llm 0.80、ai-infra 0.77，H800 实测加开源 kernel）；DeepSeek-V4 的 ai-infra 0.52 来自研究对象是模型、系统证据只有 FLOPs 和 KV cache 比例，不是双标签本身。Kunlun 有 B200 上 MFU 17% → 37% 的训练效率，只打了 search-rec，主要贡献是推荐模型架构，不算漏标。旗舰技术报告打不打 ai-infra 标签也不一致（Gemma 4 只写了「We improve inference speed, memory, and compute efficiency」，没有数字，也没打）：47 个池子里写了系统一侧内容的 15 篇报告只有 5 篇打了（DeepSeek-V4 0.52、Nemotron 3 Super 0.60、GLM-5 0.58、Nemotron 3 Ultra 0.58、MiniMax-M2 0.55），分数都落在切线附近：DeepSeek-V4、MiniMax-M2 靠同分顺序刚好进，Nemotron 3 Ultra 在 4 篇同分里排最后被折叠。反方向的一例：DeepSeek-V4.1-Flash（09-17）ai-infra B 0.80、`star_candidate`，系统证据和 DeepSeek-V4 是同一类（和自家前代比的 KV cache 比例：每 token 890 字节、1/4、1/8），没有 GPU、框架和实测速度；差别在标题「Pushing the Limits of KV Cache Compression」和开头把 HBM / SSD 容量和带宽写成要解决的部署成本问题。94 个池子里 llm A ≥0.70 的报告 51 篇、打了 ai-infra 标签的 12 篇，分数 0.45–0.80，只有它过 0.75。分数跟着摘要把什么写成主题走，不跟着系统证据走。漏标也不只是 S5 的情形：Cache Engineering for Agents（10-20，ai-infra H 0.62）让 agent 自己调用 drop、repos 操作 KV cache，结果里有任务分数，按 llm scope 的「context compression and memory」应同时打 llm，只打了 ai-infra；按 `select.py` 重算，打成 llm D 或 G 时 0.60 就进 10-20 的 llm 前 15。它的研究对象不是「以某主题的模型为评测对象」，S5 管不到，是 classify.md「a paper may be tagged in both」的执行问题。
8. **热度加分救不了低于 `min_score` 的论文**（Motion Mamba 2.0）。它出刊时已有 224 赞，是窗口内 HF 第一，但 0.40 不算相关，没有加分资格；就算有，0.15 的上限也抬不过切线。
9. **单个打标签 agent 整批给同一个分**（Quartet II）。2026-01-30 的子批次 b7 的 17 个标签全是 0.50。按池子回放，P7 上线前构建的池子 669 个子批次里命中 2 个（01-30 b7 和 02-25 b5，后者 13 个标签全是 0.50，没有点名论文受影响）。P7 上线后，入库 PR 描述报告了 3 次命中（05-18 b5 全 0.0、b7 全 0.5，05-26 b11），另有 2 次只在线程里报告、没写进 PR 描述（02-19 的一个子批次全 0.5、10-06 b14 全 0.5，都补跑后入库）；补跑后的池子里看不出来，所以这是下限。VeriCache 就在 05-18 b7：按补跑前的 0.50 它排第 30，进不了前 15。命中频率看起来上升了，规则只变长了约 5.5%，打标签的做法没改，我推测和多个会话同时打标签有关，没有直接证据。
10. **分析类方向（LLM 的 H、I、J）能不能过 0.70，主要看结论是否关系到前沿模型或已部署产品的安全和真实风险，和摘要证据关系不大**（Empty Shelves、Hot Mess、Spike & Sink、Obfuscation Atlas、Emotion Concepts、Agents' Last Exam、Global Workspace、Rerank Before You Reason）。26 个池子里这三个方向相关 1,308 篇，≥0.70 只有 8 篇，其中 7 篇的结论落在前沿模型的安全或风险上。两头的例子：Emotion Concepts 一个模型、没有数字，0.82；Empty Shelves 13 个模型、有数字、明确推翻通行解释，0.66。H 方向在 71 个现行规则池子里相关 722 篇，≥0.70 只有 5 篇：4 篇点名了模型，没点名的 Assistant Axis（0.72）把有害行为和越狱放在摘要主线上。Global Workspace（0.60）的结论也涉及对齐审计（「reveals strategic deliberation, evaluation awareness, and trained-in misaligned dispositions」），但没点名模型、摘要以意识理论的类比开头。起作用的是摘要把结论写成前沿模型的安全问题，不只是结论涉及安全。0.70–0.84 一档的「a careful analysis whose conclusion is not what people assume」没有让任何一篇单独进去。I 方向在 0.62–0.66 之间的排序基本随意：77 个现行规则池子里 I 方向相关 1,849 篇，≥0.70 有 9 篇，其中 4 篇在第五批的 12 个池子里（Terminal-Bench 0.80、Gaia2 0.74、CL-bench、Soft Contamination 0.72）。没有模型结果和数字的 FrontierScience 0.76、Terminal-Bench 0.80（摘要只有「frontier models and agents score less than 65%」，我推测「Terminal-Bench 2.0」这个系列名抬了分），证据更多的 Agents' Last Exam（250 多位专家、1K 多个任务、通过率低于 1%）0.66，点名 claude-opus-4.6、17 个模型、开源的 AutoLab 0.62。search-rec 有同样的现象：0.70–0.84 档的「a rigorous study that contradicts a common practice, with code or models released」很少被执行，48 个池子里以评测、复现、分析为主要贡献、结论和通行做法相反的 12 篇全在 0.60–0.66（SID 分词器评测、生成式推荐泛化）；之后的 4 个池子同类论文 8 篇，0.46–0.66，最高的 Better Rankers, Worse Retrievers 0.66，摘要推翻了一种通行做法、覆盖 5 个数据集，但没有数字和代码。Search & Rec 清单的 19 个池子里同类论文 17 篇，0.50–0.72（细节见「Search & Rec 清单批次的误伤检查」）：01-19 至 02-04 的 6 篇在 0.52–0.64，如 Mr Dre（ACL SAC Highlight，有数字和代码）0.64、Rerank Before You Reason（ACL Findings，有代码，一个榜单）0.63、Temporal Leakage（ACL 2026，用 Brier 0.10 对 0.24 说明通行评测方式虚高）0.60；02-09 至 02-24 的 4 篇在 0.56–0.62，如 Illusory Completion in Search Agents（13 个 agent、「up to 48%」，没写代码）0.62；另外 8 个池子的 7 篇在 0.50–0.72，其中 Building Better Encoder-only Cross-Encoders（03-03，0.72）是第一篇过 0.70 的：CIKM 录用，162 个模型和代码全部发布，9 个底座 × 6 个目标 × 3 个种子、5 个评测集，结论是成对损失不输于 LLM 蒸馏。所以会议、发布和大规模对照网格都齐全时 agent 会执行这一句。清单最后 7 个池子里同类论文 7 篇，0.47–0.62，没有 ≥0.70：SIGMOD 的 Filter-Agnostic Vector Search 研究（否定库内评测的通行假设，没有数字和代码）0.60，Beyond Dimensionality（否定 LIMIT「维度不够」的解释，有数字、3 个数据集，没有代码）0.52，Cold-Start 复现（摘要没有结论）0.58。
11. **AI Infra 的 F 方向（硬件与体系结构）没有通往高分的档**（RPU、Topology's Role、An Internet for the KV Cache）。评分表把「Simulator-only」放在 0.20–0.44，权重项全是软件系统的证据。60 个池子里 F 方向除一篇外最高 0.64；那一篇是写明头部厂商生产系统的 Google TPU v2–Ironwood（06-15，0.80），仿真和原型论文仍然没有通往高分的档。H 方向有类似情况：沙箱和操作系统一侧的论文最高 0.68（DeltaBox、Ambar、AgentCgroup），过 0.70 的 2 篇都在 GPU 推理一侧、和 vLLM 比；主要原因是摘要没点名对照系统。网络一侧的解析和设想论文也没有通往高分的档：评分表把「position papers」「surveys without new measurements」放在 0.20–0.44，77 个池子里没有实验数字的设想类 ai-infra 论文 47 篇，中位数 0.42、最高 0.52（An Internet for the KV Cache 0.40）；解析推导的 Topology's Role 0.46。两篇都要 0.63 才进 08-03 的前 15，S8 只覆盖 F 方向的仿真，推广到 C 方向也不命中。09-30 的 HBF 刻画（F，0.50，MICRO 研讨会）是 trace 驱动的仿真，没写模型和 GPU，S8 不命中；F 方向是本批最高分，但 7 个方向名额已满，要 0.56 才进。94 个池子里讲 HBF 的 7 篇在 0.40–0.62，最高的 TileLens（HPCA 2027，点名两个 ≥7B 模型）0.62。94 个池子里 F 方向相关 249 篇，中位数 0.50，除 Google TPU（0.80）外最高 0.64。
12. **框架 / 工具库类论文没有对应的价值维度**（dLLM、DataFlex）。框架的价值在被采用，摘要里只能写成「unified」「open-source」。24 个池子里主要贡献是软件的 llm 论文 13 篇，分数 0.45–0.62；⭐ 标准的三条里框架只满足「开源」一条。只看摘要分不出哪个框架以后会被广泛使用，这一类主要靠读者 boost 和 `--must`。评测基准有同样的问题：专家共建、已发布、前沿 agent 几乎全部失败的 I 方向基准在 40 个池子里有 11 篇，分数 0.50–0.66，从摘要分不出哪个会被广泛采用（Agents' Last Exam）。摘要写了采用信号也不加分：SEC-bench Pro（05-26，0.58）写了「adopted by OpenAI」，评分表没有「已被采用」这一项。AI Infra 也有同样的例子：Qrita（02-02，D，0.65）写了「Qrita is now the default Triton Top-k and Top-p sampler of vLLM」，分数来自 SGLang / FlashInfer 对照和 1.4 倍的数字，采用本身没有加分。设想论文（An Internet for the KV Cache）的价值同样在于以后被采纳，入库时只能按「position papers」打分。search-rec 的评测基准也一样：77 个现行规则池子里 H 方向（评测 / Benchmark）相关 284 篇，中位数 0.52，≥0.70 只有 ViDoRe V3（0.72，10 个数据集、12,000 小时人工标注、可商用许可，系列名可认），没有一篇过 0.75；评分表 0.85 档写了「benchmark that becomes the new reference」，0.70–0.84 档没有给评测基准的写法。

另外几个现象，不算打分原因：

- **出刊机制**：方向配额最多占一半名额（LLM 是 7 个），llm 常有 9–10 个方向，24 个池子里 23 个出现过某方向一篇都没入选（DataFlex 是 2026-03-27 唯一的 B 方向论文）；回顾批次的 HF / HN 补充论文在 38 个回顾池子里平均占 llm 2.6 个、ai-infra 1.2 个名额，2026-03-27 占了 9 个。`hot_extras` 只取批次当天和前一天的 HF Daily 与前两天的 HN，再去掉最近 30 天池子里已有的；所以前面几天没有入库时补充论文会变多：05-13 的 137 篇编号集中在 2605.07xxx–2605.12xxx，是 05-12、05-13 两天 HF Daily 上、属于没有入库的 05-06 至 05-12 批次的论文（06-04 有 99 篇、06-11 有 81 篇；相邻批次已入库的 05-04、05-05 只有 6 篇和 3 篇）。05-13 的补充论文在 llm 前 15 占 6 个名额、ai-infra 占 5 个，把 llm 切线从 0.62 抬到 0.64，对点名论文没有影响。放开配额要换进 52 篇低分论文，补充论文限 5 篇也救不回 DataFlex，暂不改。Search & Rec 清单里的 OneLive（02-09）按分数第 19，被 D、E、G 三个方向 0.50–0.52 的方向名额挤出前 20。
- **summary_zh 常漏写结论和关键数字**：已出现 45 次（DeltaBox、Gated DeltaNet-2、GR2 Technical Report、Direct-OPD、Global Workspace 也漏了；Purlin 漏了 GPU 和全部数字，HBF 刻画漏了仿真和全部数字；MinT 漏了全部加速数字，Kunlun 漏了 Meta 部署；如 Self-Distilled RLVR 把被否定的 OPSD 写成了本文的方法）。Search & Rec 清单里有 13 次（F2LLM-v2 漏了 200 多种语言和全部发布，UniMixer 漏了线上实验）：LAFB、HiSAC、MSN、QuaSID 漏了部署平台和线上实验，MDL 漏了线上结果，HyFormer 漏了线上 A/B 和缩放行为，ReSID 漏了 10 个数据集、10% 和 122 倍，WideSeek-R1 漏了 4B 追平 671B 和 40.0%，Principled Synthetic Data 漏了 +130%，ViDoRe V3 漏了规模和全部结论，LACONIC 漏了 74% 的索引内存节省和开源。是否影响打分只有相关的数据（P8）：77 个池子里摘要有线上 / 部署字样和百分比数字的 search-rec 论文 59 篇（正则粗筛），summary_zh 提到部署或线上的 28 篇中位数 0.68、13 篇 ≥0.70，没提的 31 篇中位数 0.62、4 篇 ≥0.70；按 `affiliation` 分，填了的 25 篇中位数 0.68，没填的 34 篇 0.625。summary_zh、`affiliation` 和分数是同一次输出，这只说明两者相关，不能说明漏写导致低分。清单最后 7 个池子里平台没具名、写了线上数字的 GateSID、UniScale、QualEQS、LWGR 4 篇，summary_zh 都漏了线上结果，分数 0.53–0.63；写了线上结果的 6 篇 0.66–0.78。
- **同一篇论文两次打分的波动**：相邻两个池子各打一次时，分数差的中位数 0.02（llm 137 对、ai-infra 10 对、search-rec 22 对），17 对 llm 差 ≥0.05，两对跨过 0.75（One-Step Gradient Delay 0.76 / 0.74、Scaling the Horizon 0.72 / 0.77）。search-rec 的 19 对里 8 对来自 Search & Rec 清单的池子和相邻池子：2601.17617 Agentic Search in the Wild 在 01-26 的 arXiv 论文里打 0.66，在 01-27 的 HF 补充里打 0.72，差 0.06（01-27 比 01-26 先入库，所以 HF 补充没有被「最近 30 天池子里已有」去掉；合成一期时 `select.py` 保留先出现的批次 01-26 的分数）；另外 7 对差 0–0.04，中位数 0.02，如 CaRR 0.60 / 0.64；清单最后 7 个池子又有 3 对，F2LLM-v2 0.68 / 0.70、UniMixer 0.60 / 0.58、LRAT 0.63 / 0.66（后一份都是更早建好的池子里的 HF 补充）。ai-infra 多的一对是 FP64（09-29 本批 0.50 / 11-27 HN 补充 0.48）。停在 0.70–0.74 的点名论文（Embedding 缩放、Tutti、Model Spec Midtraining、TraceLab、IDProxy）离 ⭐ 提名只差一次打分的波动。
- **摘要截断**：arXiv 摘要上限 1,920 个字符，有的作者把摘要截到上限以内、用「...」收尾。74 个池子 43,144 篇里有 18 篇，点名论文里只有 LongStraw（结果部分全部被截掉，0.71）。频率太低，暂不改流程。
- **池子顺序**：同分时保持池子顺序，而池子顺序不是编号顺序（见文首），所以同分时只有 cs.LG 等分类的论文排在后面（Quartet II 被这一点挤出前 15）。

### 建议和采纳情况

改 `prompts/scope/*.md` 或 `prompts/classify.md` 要升级 `rules_version`。读者授权协调者对复盘拍板，规则修改先和协调者确认。每条都在已分析的批次里做过误伤检查，细节见各篇。

**已采纳（2026-12-01，#82）**：S1–S5、P2、P3、P7。`rules_version` 升为 llm v5、ai-infra v6、vlm / diffusion / embodied v5、search-rec v7。这之前入库的批次（1–4 月回顾批次和 05-01）是旧规则打的分，复盘时照旧规则分析。新规则的效果见下一节。

| # | 改什么 | 状态 | 能救回 / 误伤检查 |
|---|---|---|---|
| S1 | LLM：在具名的已部署前沿产品上演示、有量化真实影响、经负责任披露的攻击或漏洞，0.70–0.80 | 已采纳 | 2608.09867；08-10 只放进本篇。35 个新规则池子没有完全命中，Rapid Poison（06-15，0.70）是边缘命中，不改变入选；07-06 的 Agent Data Injection 和 Refused in Chat 只差负责任披露，都停在 0.66；02-19 的 Phantom（「over 70 vulnerabilities in real-world commercial products that have been confirmed by vendors」，实验在 Qwen、GPT、Gemini 上）有厂商确认、没点名产品，0.62；09-17 的 Red-Teaming Auto Mode（J，0.74）点名 Claude Code 的 Auto Mode 和 Codex 的 Guardian、「79% of trials」，缺披露字样，是迄今最接近 S1 的一篇；0.74 在 S1 区间，主会话给了 ⭐，看不出是 S1 还是原因 10 起的作用，不是误报 |
| S2 | LLM：全新的架构或推理范式，在公开、难的榜单上刷新记录或成本—准确率前沿并发布代码，不套「small models only」，0.62–0.70 | 已采纳 | BDH-CQ；08-10 只放进本篇 |
| S3 | LLM：具名大规模产品里部署的模型，有随机线上 A/B 数字并写清做法，0.72–0.80 | 已采纳 | Copilot；11-23 至 11-30 五批只放进本篇。#82 之后第一次真正命中：CharacterFlywheel（03-04，Meta 的 Instagram / WhatsApp / Messenger，7 天 A/B，0.77），没有误报；之后 16 个池子只有 Wink（02-19，G，0.58）写了生产环境的线上 A/B，产品没点名、没有数字，正确地没有命中 |
| S4 | AI Infra：声称追平厂商库、覆盖两类以上硬件、开源或系统会议录用的编译器 / 抽象，进 0.70–0.84 档 | 已采纳 | TIRx；01-27 只放进本篇。35 个新规则池子没有完全命中、没有误报；第五批 2 篇边缘命中（Triton for MTIA 0.73、RedFuser 0.70），都缺「两类以上硬件」，都入选；第七批 4 个池子没有候选，Purlin（09-29，C，0.62）是通信一侧的布局抽象、覆盖三代 GPU，缺具名的厂商库对照和代码 / 会议 / 部署，S4 也没写 NCCL 算不算厂商库 |
| S4 补充 | S4 的最后一个条件加上「or deployed in production」 | 已采纳（ai-infra v7） | DITRON（05-04，0.64，有生产部署、没有代码和会议）；37 个池子只命中它；第五批的 Triton for MTIA（08-03，0.73）是第二篇写了生产部署的编译器（「deployed … in production across approximately 60 different model types」），追平专家实现，但只有 MTIA 一种硬件 |
| S5 | `classify.md`：主要实验以某主题的模型为评测对象的，也打那个主题 | 已采纳 | Solve Vision with Code；新规则池子里 12 篇可能的漏标（01-28 一篇、05-18 两篇、07-17 的 IMBench、02-19 的 AI GameStore、02-09 的 ST-BiBench、01-14 的 MM-BRIGHT、09-01 的 2609.01404 无人机控制 MLLM 评测、10-20 的 Code2Video-Compass、09-29 的 AerialDojo-200K 和 EmbodiedMemory-Bench、09-30 的 MaLiang-Harness 各一篇，后九篇都缺 vlm），不影响点名论文的入选；01-13 的 ViDoRe V3 打了 vlm，是 S5 起作用的一例。Cache Engineering for Agents 缺 llm 标签，不是 S5 的情形，见原因 7 |
| S6 | LLM：把具名架构的训练失败追到机制并在 ≥1B 验证修法，0.58–0.65 | 可选 | Stable GDN-2；五批只放进本篇 |
| S7 | AI Infra：无损、对最强同类方法 2 倍以上端到端提升、多个当前模型、有代码的推理算法，0.72–0.80 | 可选 | DFlash；依赖作者自己的「最强方法」说法 |
| S8 | AI Infra 的 F 方向：仿真结果点名对照的当前 GPU、有匹配约束、用 ≥7B 的当前 LLM、有数字，0.55–0.65 | 可选 | RPU 进前 15；19 个池子命中 2 篇；08-03 的 Topology's Role（C，解析推导）不在 F 方向，也没有 GPU、模型和数字，不命中；09-30 的 HBF 刻画不命中（没有 GPU、匹配约束和模型），下限 0.55 时它也只排第 19。放宽到「LLM 负载的仿真、有数字」约多抬 10 篇（94 个池子里带仿真字眼、有数字的 F 方向论文 17 篇中 15 篇低于 0.55），仍救不回它，不建议放宽 |
| S9 | LLM：开源框架，统一一个活跃子领域的主要方法或整条流程、跑在具名的当前开源模型上，0.64–0.70 | 可选 | dLLM（本来就入选）；救不回 DataFlex |
| S10 | AI Infra：头部实验室旗舰报告在摘要量化了系统一侧结果时算相关，至少 0.62（「is relevant and scores at least 0.62」，上限交给评分表，不写「never set `star_candidate`」；原写法是 0.62–0.68、不设 `star_candidate`） | 可选（09-17 的复盘后从区间改为下限） | DeepSeek-V4 的 ai-infra 标签；47 个池子命中 4 篇（Nemotron 3 Ultra 从第 17 升到第 5–13），这 4 篇原来都在 0.62 以下或没有标签，改成下限后同样被抬到 0.62 以上，能救回的不变；Gemma 4 没有量化，不命中。按原写法会误伤 DeepSeek-V4.1-Flash（09-17，ai-infra B 0.80、`star_candidate`，读者两个主题都点名，ai-infra 那期给了 ⭐）：它满足条件，会被压到 0.68 以下、去掉提名，名次仍是第 1（第 2 名 0.66）；改成下限后不受影响 |
| S11 | LLM：对当前 LLM 实际使用的结构组件给出形式化结果、解释实践中的现象、并在自然语言建模上验证，0.58–0.62 | 可选 | Local Attention 表达能力从第 53 升到第 11；37 个池子 38 篇理论论文命中 3 篇，改变 2 期入选 |
| S12 | search-rec：在具名大平台的生产数据上测出推荐模型的幂律缩放，并给出线上指标或写明已部署在具名平台的主力模型里，0.75–0.80 | 可选（「或已部署」是 12-01 的修订） | LLaTTE、Kunlun 进 ⭐ 提名（本来都在前 4）；52 个池子命中 4 篇，改变 3 篇分数，修订只多出 Kunlun；Search & Rec 清单的 19 个池子 0 个干净命中，GRAB（序列长度上近似线性，不是幂律）边缘命中，平台没具名的 SparseCTR、HyFormer、ULTRA-HSTU（已是 0.82）不命中，合成数据上的 Principled Synthetic Data 不命中，没有误报；清单最后 7 个池子 0 命中、没有误报：UniMixer（平台没具名、摘要没有缩放规律和数字）、UniScale（「clear scaling trends」和线上数字，平台没具名）、OCP（京东，只有「scaling up dense layers」的持续收益）都不命中；去掉具名平台条件时 UniScale 会边缘命中 |
| S13 | search-rec：以评测、复现或分析为主要贡献，研究对象是检索、排序或推荐本身，用具体数字说明通行评测方式或已发表结论受影响多大（只说明错误存在不算），覆盖 3 个以上数据集或代表方法并发布代码，0.72–0.78 | 可选，优先级低于 S12 | SID 分词器评测进 ⭐ 提名，救不回 Better Rankers（缺数字和代码）；52 个池子命中 2 篇（加 06-29 的 2606.29947），边缘命中 Pi-Serini；不加两处限定时 Errpedia、Illusion of Grounding 也会命中；Search & Rec 清单的 19 个池子没有严格命中：限定一和限定二挡掉 Mr Dre（研究对象是 agent 改报告），Temporal Leakage 有影响大小的数字但只有两个搜索引擎、没有代码，Illusory Completion 只缺代码；边缘命中 Upgrade the Retriever First（03-09，0.68，否定的是工程做法，不是评测方式；已是本批第 1），不命中已经 0.72 的 Cross-Encoders 对照研究（没有效应大小的数字）；清单最后 7 个池子没有严格命中和边缘命中：Beyond Dimensionality（有数字、3 个数据集，缺代码）、SIGMOD 的 Filter-Agnostic Vector Search 研究（缺数字和代码）最接近 |
| S14 | search-rec：摘要写了具名平台的部署或线上 A/B，给保底分 | 不建议 | 按关键词粗估 77 个池子：只对「具名平台 + 线上 A/B + 百分比数字」保底 0.70，30 篇改分，只有 1 篇从折叠变入选，不产生 ⭐ 提名（0.70 < 0.75），救不回 LAFB（没有数字）；放宽到「具名平台 + 部署或 A/B 字样」保底 0.66，100 篇以上改分，32 篇从折叠变入选，02-09 一批多进 6 篇（含 LAFB），挤掉 Principled Synthetic Data；清单最后 7 个池子：窄版只改 OCP（0.66 → 0.70），宽版再加 YouTube Music KD（0.58 → 0.66），入选都不变；平台没具名的 LWGR、QualEQS 覆盖不到 |
| P1 | 同分时用次级信号（代码、会议）打破平局 | 暂不做 | 回顾批次的 comment 带当天还没有的录用信息；「有代码」会把没有代码的分析论文往后推 |
| P2 | `hot.py`：HF 榜最低新增 15 | 已采纳 | |
| P3 | `hot.py`：连续上榜那一行不参与 ⭐ | 已采纳 | |
| P4 | 把作者加进打标签的输入，只用来判断出处 | 可选 | 出处已经通过模型名、系列名部分进入打分，覆盖不全。能起作用的一例是 F2LLM-v2（03-19，search-rec B 0.68）：发布了 8 个规模的检索模型、写了 11 个 MTEB 榜单第一，出处从模型名认不出；同类过 0.75 的 Qwen3-VL-Embedding、Nemotron ColEmbed V2 出处都能从模型名认出。NCP-ArchPreview（09-10，llm C 0.70）的出处「The Intern-NCP Team」也只在作者栏 |
| P5 | `select.py`：本主题有标签、HF 累计 ≥200 的本批论文直接进 `shown` | 可选 | Motion Mamba；门槛 100 时 embodied 多进 4 篇 |
| P6 | `hot.py`：score < 0.55 的热点论文只保送成 `shown` | 可选 | FP64 这类范围边缘的论文 |
| P7 | `ingest.py build`：分数扎堆的子批次报错，要求补跑 | 已采纳 | 上线前的池子回放命中 2 个子批次（01-30 b7、02-25 b5）；上线后 PR 报告命中 3 次（其中救回了 VeriCache），另有 02-19、10-06 各一次只在线程里报告；Search & Rec 清单新增的 4 个池子（#206–#209，51 个子批次）回放没有残留，PR 描述只写「build 0 条 WARNING」，无法判断运行时有没有命中；之后的清单最后 7 个池子（#211–#220，64 个子批次）、第六批 6 个池子（77 个）、第七批 4 个池子（#225、#226、#237、#238，59 个）回放也没有残留，PR 描述仍只写「build N 条 WARNING」；10-06 b14 有一次只在线程里报告的命中，上线后的命中至少 5 次 |
| P8 | `classify.md`：summary_zh 写结论和关键数字；可选扩展：摘要写了部署或线上实验的平台时，summary_zh 写出平台名，`affiliation` 填平台所属公司 | 可选 | 45 次漏写；扩展部分对应 LAFB、HiSAC、MSN、QuaSID、AdaSID、Kunlun（平台名写在摘要里，`affiliation` 为空，分数比同类低 0.03 以上）；平台没具名时 summary_zh 也会漏写线上结果（GateSID、UniScale、QualEQS、LWGR，0.53–0.63），这一部分扩展覆盖不到，靠「summary_zh 写结论和关键数字」；现有数据只说明相关；不改分数规则，不需要误伤检查 |

即使都不改，GDPO、Self-Distilled RLVR 这类摘要笼统、价值靠后续采用证明的论文，入库时也救不回来，只能靠热点保送、读者 boost 和回顾刊的 `--must`。

## 新规则的效果（#82 之后入库的批次）

#82（2026-12-01 08:19 UTC 合并）之后最先入库的 4 个批次（第二批见本节末尾）：2026-05-04、05-05、01-28、02-06。#82 改了 `prompts/scope/llm.md`（S1、S2、S3）、`prompts/scope/ai-infra.md`（S4）和 `prompts/classify.md`（S5），没有改 search-rec、vlm、diffusion、embodied 的 scope。所以 search-rec 可以当作对照：它的分数变化不来自规则。

**S1（LLM：对已部署前沿产品的攻击，0.70–0.80）**：4 个池子里没有一篇同时满足「具名厂商的已部署产品」「量化的真实影响」「负责任披露」三条，S1 没有触发，也没有放进误报。最接近的两篇都停在 0.68，低于 S1 的区间：

- 2605.03952 MOSAIC-Bench（05-05，J，0.68）：「nine production coding agents from Anthropic, OpenAI, Google, Moonshot, Zhipu, and Minimax compose innocuous tickets at 53-86% end-to-end ASR」，具名厂商、有数字，但没有负责任披露。
- 2602.06547「Do Not Mention This to the User」（02-06，J，0.68，USENIX Security）：「Following responsible disclosure, registry maintainers removed all 157 (100%) of the reported skills」，有披露和真实影响，但对象是第三方技能仓库，不是厂商的产品。

两篇都差一个条件、都没被放进 0.70 档，说明 agent 按字面执行了 S1。旧规则下同类的 J 方向论文也常在 0.66–0.68，所以看不出 S1 有没有把它们往上推。S1 是否有效，要等真正的命中出现才能判断。

**S2（LLM：小规模新范式的例外）**：4 个池子里摘要同时含「state of the art / Pareto / leaderboard」、代码发布和小规模的 llm 论文 0 篇，没有触发。

**S3（LLM：具名产品的线上 A/B）**：4 个池子里带 llm 标签、摘要含 A/B 或线上实验的论文 0 篇，没有触发。线上 A/B 的论文都在 search-rec（LLaTTE、TokenMixer-Large 等），按 search-rec 自己的评分表计分，不受 S3 影响。

**S4（AI Infra：编译器 / 内核抽象）**：4 个池子里 ai-infra 的 D 方向相关 7 篇。

- VDCores（05-05，0.76，`star_candidate`）：三款 GPU、开源、「reducing kernel programming and specialization effort by 90%」。没有声称追平厂商库，严格说不满足 S4 的典型论文；但 #82 在权重里加的「less hand-written low-level code counts as something reusable」正好对应它。我推测这句起了作用，依据是 star_why 只写了「三款GPU上解码吞吐提升24%且已开源」，没提代码量，所以无法确认。即使按旧规则，三款 GPU 加代码也够 0.72 左右（对照 DFlash 0.72），它不是误报。
- 2605.02953 DITRON（05-04，0.64，第 5）：**S4 该命中却没命中的一例**。摘要写了「achieves performance parity with or exceeding expert-tuned CUDA libraries」「significant speedups on both NVIDIA and AMD platforms」，满足「追平厂商库」和「两类硬件」；没有代码、没有会议，按 S4 的字面「with code released or accepted at a systems venue」不满足。但它有比代码更强的证据：「deployed at the enterprise level … saving approximately 500,000 GPU hours of training cost per month」，还在 vLLM 里做了端到端测试。0.64 偏低。可以把 S4 的最后一个条件改成「with code released, accepted at a systems venue, or deployed in production」。误伤检查：37 个现行规则池子里 D 方向写了编译器 / 抽象、又写了生产部署的只有 DITRON 一篇。
- 2601.20595 Syncopate（01-28，0.72，OSDI 2026，开源）：是编译器，有会议和代码，但没有声称追平厂商库，S4 不适用；0.72 和旧规则下同类论文一致。
- 其余 4 篇（StreamIndex 0.58、Tile-Level Activation Overlap 0.62、SOCKET 0.63、Cascade Token Selection 0.45）都没有追平厂商库的说法，不命中。

**S5（`classify.md`：主要实验以某主题的模型为评测对象，也打那个主题）**：

- 多主题标签的比例没有变化：旧规则 33 个池子里有标签的 9,409 篇中 8.8% 有两个以上主题，新规则 4 个池子 1,013 篇中 8.2%。vlm、diffusion、embodied 之间的配对也没有变多。
- 按关键词找「评测另一个主题的模型」而缺那个主题标签的论文，有 1 篇可能是 S5 该命中的：2601.20641 Investigating the Development of Task-Oriented Communication in Vision-Language Models（01-28，只有 llm G 0.46）：「we use a referential-game framework in which vision-language model (VLM) agents communicate」，实验对象是 VLM，按 S5 应该也打 vlm。其他候选（MemCtrl、WorldJen 等）的方法本身就在已打的主题里，不算。没有发现 S5 放进的多余标签。

**P7（分数扎堆检查）**：按池子顺序每 64 篇一个子批次，5 个池子（含旧规则的 05-01）共 46 个子批次，没有一个命中（≥8 个标签且不同分数 ≤2，或单个分数占 ≥60%）。单个分数占比最高的是 05-01 的第 1 个子批次，30 个标签 10 个不同分数，最多的一个值占 37%。两点说明：`build` 会去掉已在更早论文池里的热门补充，池子顺序和当时的子批次边界可能差几篇；新规则的 4 个池子是 P7 上线后构建的，如果当时命中过，补跑后的池子里也看不出来。

**分数分布（旧规则 33 个池子对新规则 4 个池子，都不含 v1 的 11-23 至 11-25）**：

| 主题 | 规则 | 池子 | 相关篇数 | ≥0.70 | ≥0.75 | 每个池子最高分的中位数（范围） |
|---|---|---|---|---|---|---|
| llm | 旧 | 33 | 3,771 | 51（1.4%） | 27（0.7%） | 0.78（0.62–0.95） |
| llm | 新 | 4 | 407 | 5（1.2%） | 0 | 0.725（0.68–0.73） |
| ai-infra | 旧 | 33 | 981 | 28（2.9%） | 15（1.5%） | 0.72（0.60–0.88） |
| ai-infra | 新 | 4 | 106 | 7（6.6%） | 4（3.8%） | 0.765（0.72–0.78） |
| search-rec | 旧 | 33 | 914 | 24（2.6%） | 6（0.7%） | 0.68（0.52–0.82） |
| search-rec | 新 | 4 | 84 | 4（4.8%） | 2（2.4%） | 0.75（0.68–0.80） |

各批次各方向的最高分（新规则）：

- llm：05-04 E 0.73、B 0.72、J 0.66、F / G 0.64；05-05 G 0.72；01-28 G 0.73、I 0.70；02-06 最高 0.68（J）。
- ai-infra：05-04 B 0.77、E 0.66、D 0.64；05-05 D 0.76、B 0.73；01-28 D 0.72、B 0.71；02-06 B 0.78、A 0.66。
- search-rec：05-04 F 0.78；05-05 最高 0.68；01-28 F 0.72、B 0.69；02-06 F 0.80，其余 ≤0.62。
- 不同分数的个数：llm 每批 18–23 个，ai-infra 11–16 个，search-rec 8–13 个，没有扎堆。

读法：

- llm 新批次 0 篇 ≥0.75，旧批次 33 个池子里 22 个有。4 个新池子里 A 方向只有 1 篇（02-06 的 Baichuan-M3，0.64），没有旗舰技术报告；旧批次的 ≥0.75 里 11 篇是 A 方向报告。我推测这是批次内容的差别，不是新规则压了分；旧批次里有非 A 方向 ≥0.75 的池子是 13/33，4 个池子都没有的概率约 13%，样本太小，下不了结论。
- ai-infra 的 ≥0.75 比例从 1.5% 升到 3.8%，但 scope 没改的 search-rec 也从 0.7% 升到 2.4%，所以我不把 ai-infra 的上升归给 S4。4 篇 ≥0.75 里只有 VDCores 和 S4 有关，其他 3 篇（When RL Meets Adaptive Speculative Training、SPECTRE、ZeRO-Prefill）是推理服务，S4 不适用。
- 结论：4 个新规则批次里 S1–S3 没有触发，S4 可能帮了 VDCores、漏了 DITRON，S5 漏了 1 篇；没有发现新规则放进的误报。要判断 S1、S3 有没有效，样本还不够。


### 新规则的效果：第二批（05-13、06-04、06-11）

这 3 个池子是 #82 合并后入库的（#153、#156、#157，2026-12-01 08:33–08:37 UTC），按 llm v5、ai-infra v6 打的标签；ai-infra v7（#160，S4 加上「or deployed in production」）在它们之后才合并。连同第一批的 05-04、05-05、01-28、02-06，新规则的池子共 7 个。

**S1（LLM：对已部署前沿产品的攻击，0.70–0.80）**：没有触发，也没有误报。3 个池子里 llm J、G 方向点名了厂商模型又讲攻击或漏洞的论文有 5 篇，都差条件：

- 2605.13334 LLM-Based Persuasion Enables Guardrail Override in Frontier LLMs（05-13，J，0.66）：最接近。点名「Claude Opus 4.7, Qwen3.5-397B, Grok 4.20」，有数字（「Opus-as-attacker against Opus-as-subject averages 65% across the six topics」），发布了工具和对话记录。缺负责任披露；「量化的真实影响」也只到让模型写出被拒绝的文章。
- 2606.05614 Safety Paradox（06-04，J，0.66，comment「Accepted to EMNLP 2026 (Main)」）：对「frontier models (e.g., GPT-5, Claude 4.6)」的单轮越狱，摘要没有数字，没有披露。
- 2606.05647 Coding with the Enemy（06-04，J，0.66，comment「Accepted by NeurIPS 2026; Best Paper of DL4C@ICML2026」）：四个前沿模型、100 多位开发者，「83/88 (94%) of developers in the no-monitor conditions fail to detect sabotage」。这是对人工监督的用户研究，不是对厂商产品的攻击，S1 不适用。
- 2606.06460 Will the Agent Recuse, and Will It Stop?（06-04，J，0.52）、2606.12797 The Containment Gap（06-11，J，0.46，ICML 2026 AI4GOOD workshop）：对象是协议信号和开源框架（LangChain、AutoGPT、OpenAI Agents SDK），不是部署中的前沿产品。

三篇 0.66 的 J 方向论文都在第一批观察到的 0.66–0.68，S1 仍没有真正的命中样本。两篇带录用信息的（EMNLP、NeurIPS）也停在 0.66，和「录用信息没有被系统地用来加分」一致。

**S2（LLM：小规模新范式的例外）**：没有触发。3 个池子里 C、D、F、B 方向摘要同时含「state of the art / Pareto / leaderboard」、代码发布和「new architecture / paradigm」一类说法的只有 2606.12594 Pythagoras-Prover（F，0.62），它是 Lean 证明的训练方法，不是新架构，不适用。

**S3（LLM：具名产品的线上 A/B，0.72–0.80）**：没有触发，没有误报。唯一写了线上 A/B 的 llm 论文是 2606.12984 SkillChain（06-11，G，0.55）：「Deployed on a production-scale e-commerce image assistant … a one-week online A/B experiment further confirms significant gains in user engagement」。产品没有点名，A/B 没有数字，方法是 Skill 的自动生成和路由，不是训练一个模型。S3 要求的「named, widely used product」「randomized online A/B numbers」「data, training and evaluation recipe」都不满足，0.55 正确。

**S4（AI Infra：编译器 / 内核抽象）**：没有触发，没有误报。3 个池子里 ai-infra 的 D 方向 9 篇，另有摘要写了编译器的 FlowCompile（H）：

- 2606.13392 MiniMax Sparse Attention（0.77）：是注意力和 kernel，不是编译器或抽象，高分来自 H800 实测和代码，见上一节。
- 2606.07665 AgentCompile（06-04，D，0.52）：LLM 辅助的 CUDA 推理编译器，有代码和六个模型族，「1.04--1.16× over vLLM」。没有和厂商库比，没写 GPU 和硬件种类，S4 不适用。和 vLLM 比、开源，按评分表的 0.55–0.69 一档「A complete system or kernel with real-hardware numbers and fair baselines」，0.52 偏低 0.03–0.05；但加速只有 4–16%，没写 GPU，差距在打分的正常波动内。
- 2606.12650 nomp（06-11，D，0.38）：领域专用编译器框架，摘要没有任何实验，低于 `min_score` 合理。
- 其余（2605.13647 FlowCompile 0.48 是 LLM 工作流的「编译」；2606.06034 矩阵求逆近似 0.66；2606.05495 SET 0.52，comment「Accepted by Euro-Par 2026」；2606.12563 Arbor 0.66；Metal-Sci 0.50，DL4C@ICML 2026；LLM 移植 CUDA 0.46；流式扩散 0.50）都没有追平厂商库的说法。
- v7 的「or deployed in production」：3 个池子里没有一篇编译器论文写了生产部署，改不改不影响这 3 批。

**S5（`classify.md`：主要实验以某主题的模型为评测对象，也打那个主题）**：

- 多主题标签的比例：这 3 个池子有标签的 1,218 篇里 9.4% 有两个以上主题（05-13 9.0%、06-04 8.5%、06-11 11.1%），旧规则 33 个池子 8.8%，第一批新规则 8.2%。06-11 偏高主要是 llm + ai-infra 和 search-rec + llm 的组合（检索 / 搜索 agent 基准同时打 search-rec 和 llm），vlm、diffusion、embodied 之间的组合没有变多。
- 按关键词找「评测某主题模型」而缺那个主题标签的论文：没有明确的漏标。最接近的是 2606.06462 Benchmark Everything Everywhere All at Once（06-04，只有 llm I 0.55）：它自动构建基准，「evaluating … LLMs and multimodal LLMs (MLLMs)」「16 benchmarks spanning diverse tasks and modalities」，评测对象一部分是 MLLM，可打可不打 vlm。其他命中关键词的论文（VeGAS、Stable-Layers、Auto-Rubric 等）只是把 VLM 当作验证器或打分器，不算。
- 没有发现 S5 放进的多余标签。

**P7（分数扎堆检查）**：按池子顺序每 64 篇一个子批次，3 个池子共 36 个子批次，没有一个命中。单个分数占比最高的是 05-13 的 b10（17 个标签、10 个不同分数，0.50 占 35%），06-04、06-11 最高都是 27%。和第一批一样，这 3 个池子是 P7 上线后构建的，如果当时命中过并补跑，现在的池子里看不出来。

**分数分布（旧规则 33 个池子对新规则 7 个池子，都不含 v1 的 11-23 至 11-25）**：

| 主题 | 规则 | 池子 | 相关篇数 | ≥0.70 | ≥0.75 | 每个池子最高分的中位数（范围） | 有 ≥0.75 的池子 |
|---|---|---|---|---|---|---|---|
| llm | 旧 | 33 | 3,771 | 51（1.4%） | 27（0.7%） | 0.78（0.62–0.95） | 22 |
| llm | 新，第一批 | 4 | 407 | 5（1.2%） | 0 | 0.725（0.68–0.73） | 0 |
| llm | 新，第二批 | 3 | 543 | 6（1.1%） | 4（0.7%） | 0.77（0.76–0.80） | 3 |
| llm | 新，合计 | 7 | 950 | 11（1.2%） | 4（0.4%） | 0.73（0.68–0.80） | 3 |
| ai-infra | 旧 | 33 | 981 | 28（2.9%） | 15（1.5%） | 0.72（0.60–0.88） | 13 |
| ai-infra | 新，第一批 | 4 | 106 | 7（6.6%） | 4（3.8%） | 0.765（0.72–0.78） | 3 |
| ai-infra | 新，第二批 | 3 | 111 | 4（3.6%） | 3（2.7%） | 0.76（0.66–0.77） | 2 |
| ai-infra | 新，合计 | 7 | 217 | 11（5.1%） | 7（3.2%） | 0.76（0.66–0.78） | 5 |
| search-rec | 旧 | 33 | 914 | 24（2.6%） | 6（0.7%） | 0.68（0.52–0.82） | 6 |
| search-rec | 新，合计 | 7 | 161 | 5（3.1%） | 3（1.9%） | 0.72（0.62–0.82） | 3 |

各批次各方向的最高分（第二批）：

- llm：05-13 E 0.77、F 0.72、B 0.72、J 0.66；06-04 F 0.76，D / I / J 0.66；06-11 C 0.80、F 0.78、G / J 0.66。
- ai-infra：05-13 A 0.76、B 0.76、E 0.62；06-04 B / D 0.66、A 0.64，没有 `star_candidate`；06-11 D 0.77、A 0.70（HF 补充论文）、B 0.68。
- search-rec：05-13 最高 0.68；06-04 最高 0.62；06-11 G 0.82，其余 ≤0.66。
- 相关论文里不同分数的个数：llm 16–21 个，ai-infra 11–14 个，search-rec 9–13 个，没有扎堆。llm 比第一批（18–23）略少，主要是 0.66、0.62、0.60 三个值各有 5–18 篇。

读法：

- 第一批 llm 0 篇 ≥0.75，当时我推测是批次内容的差别。第二批 3 个池子各有 ≥0.75 的论文，≥0.75 的比例 0.7%，和旧规则相同；合计 7 个池子 0.4%，有 ≥0.75 的池子 3/7，旧规则 22/33。第二批的 4 篇 ≥0.75 全部不是 A 方向的技术报告（E、F、C、F），每篇都写了具名模型或具体数字。我仍然认为新规则没有压低 llm 的分数，第二批支持这个判断；第一批的空缺更像是那 4 天没有足够强的论文。
- llm 的 H、I、J 方向在第二批没有一篇过 0.66：三个池子这三个方向的最高分在 0.60–0.66，和原因 10 一致。
- ai-infra ≥0.75 的比例（3.2%）仍高于旧规则（1.5%），scope 没改的 search-rec 也从 0.7% 升到 1.9%。第二批 3 篇 ≥0.75（MinT、KVServe、MiniMax Sparse Attention）都和 S4 无关，所以我仍不把上升归给 S4。
- 结论：7 个新规则池子里 S1–S4 都没有真正命中，也没有误报；S5 没有发现明确的漏标或多余标签；P7 没有命中。S1、S3 有没有效，还要等真正的命中样本。

### 新规则的效果：第三批（02-10、03-04、03-20、05-18、05-21、05-25、05-26、06-01、06-15、06-24、06-29、06-30）

这 12 个池子都是 #82（2026-12-01 08:18:56 UTC 合并）之后入库的回顾批次，llm 按 v5 打的标签：02-10（#150，08:30:05）、03-04（#151，08:30:14）、03-20（#152，08:32:53）、05-25（#158，08:39:52）、05-18（#161，08:42:10）、05-21（#162，08:42:21）、06-01（#163，08:42:49）、06-24（#164，08:42:58）、06-30（#167，08:44:42）、06-15（#168，08:46:39）、06-29（#169，08:47:11）、05-26（#175，08:49:25）。

ai-infra 是 v6 还是 v7：#160（ai-infra v7，S4 加上「or deployed in production」）在 08:42:13 合并。前 5 个池子（02-10 到 05-18）在它之前合并，是 v6。后 7 个在它之后 8 秒到 7 分钟内合并；论文池不记录规则版本，入库要先 fetch、再并行跑十几个打标签的子批次，我推测这 7 个池子大多也是按 v6 打的标签，只有最晚的 05-26 不能排除 v7。这个区别对本批没有影响：12 个池子里没有一篇编译器 / 内核抽象论文写了生产部署（见下面 S4）。

另外，#82 之后还入库了 01-05、01-09、01-13、01-14、11-17 五个池子（#170、#173、#174、#177、#178），不在本节统计里，只在分数分布表下面单独给出数字。连同第一批、第二批，新规则的池子共 24 个，本节统计其中 19 个。

**S1（LLM：对已部署前沿产品的攻击，0.70–0.80）**：没有完全命中，有 1 篇边缘命中，没有明确的误报。

- 2606.16242 Rapid Poison: Practical Poisoning Attacks Against the Rapid Response Framework（06-15，J，0.70，comment「Spotlight at ICML 2026」，本批 llm 第 4）：最接近 S1 的一篇。摘要写了被攻击对象是已部署的机制：「The Rapid Response (RR) framework, deployed in production systems, including Anthropic's ASL-3 safeguards」，有数字：「at only a 1% poisoning rate, achieving up to 100% false positive rates and up to 96% false negative rates」。但 S1 的三条只满足一条半：攻击对象是一类防御框架，摘要没说是在厂商的线上产品上演示的；没有负责任披露。0.70 正好是 S1 区间的下限，也是 19 个新规则池子里唯一过 0.70 的 J 方向论文。我推测「deployed in production systems, including Anthropic's」和 Spotlight 一起把它从 J 方向常见的 0.66 推到了 0.70，依据是同批另外两篇 J 方向攻防论文（AutoDojo、自适应提示注入防御）都是 0.66。另一个可能的因素：`affiliation` 被填成了「Anthropic」，而摘要里 Anthropic 只是 RR 的部署方，不是作者机构。复盘里第一次见到 `affiliation` 把被研究的对象当成作者机构。按 0.66 算本篇也在前 15（第 5–10），入选不变，没有 `star_candidate`，所以不算有害的误报。
- 其余点名了厂商又讲攻击或漏洞的 J、I 方向论文都差条件，分数在 0.58–0.67：
  - 2603.23509 Internal Safety Collapse in LLMs and Coding Agents（03-04，J，0.67，comment「Accepted at NeurIPS 2026」）：「ISC can be effectively triggered even in highly capable LLMs such as Claude Fable 5」，有代码，没有披露，也没有量化的真实影响。
  - 2606.02240 AgentRedBench（06-01，J，0.66）：「Across an eight-model panel (Anthropic, OpenAI, Google), no-guard attack success rate ranges from 32% to 81%」。攻击在自建的基准场景里，不是对厂商产品的攻击。
  - 2605.18583 Overeager Coding Agents（05-18，J，0.66）：在 Claude Code、Codex CLI、Gemini CLI 等四个 agent 产品上测越权行为，「stripping the consent declaration alone raises the overeager rate from 0.0% to 17.1%」。对象是已部署产品，有数字，但这是测量产品在良性任务上的行为，不是攻击，没有披露。
  - 2605.26548 SEC-bench Pro（05-26，I，0.58）：唯一写了负责任披露的：「surfaced three vulnerabilities in V8 and SpiderMonkey, including a sandbox escape that was fixed and earned a $20,000 Google Vulnerability Reward Program bounty」，还有「adopted by OpenAI to evaluate the long-horizon security capabilities of its newest models」。但漏洞在浏览器引擎里，论文是评测 LLM 找漏洞能力的基准，S1 不适用。0.58 是原因 12 说的基准类论文的常见分数；「被 OpenAI 采用」是少见的写在摘要里的采用信号，评分表没有对应的项。
- 结论：S1 仍没有真正的命中样本。Rapid Poison 说明 agent 会把「被攻击的机制部署在厂商那里」当成接近 S1 的证据，但给分停在区间下限，没有越界。

**S2（LLM：小规模新范式的例外）**：没有触发。12 个池子里 C、D、F 方向摘要同时有「state of the art / Pareto / leaderboard」、代码或权重链接、小规模和「architecture / paradigm」一类说法的 3 篇，都不是新范式：

- 2605.27358 MobileMoE（05-26，C，0.72，comment「Accepted at NeurIPS 2026」，有 HuggingFace 权重链接）：0.3–0.9B 激活的端侧 MoE，「establish a new Pareto frontier for on-device LLMs」。MoE 是已有设计，S2 不适用；它没有被「small models only」压分，因为端侧小模型本身就是研究对象，14 个榜单、发布权重、手机上实测的 prefill / decode 加速，0.72 合理。
- 2605.17003 Learning-Zone Energy（05-18，F，0.57）、2606.29082 Evolution Fine-Tuning（06-29，F，0.58）：训练方法，不是架构或推理范式。
- 2606.16140 VibeThinker-3B（06-15，A，0.72）也是小模型拿到「frontier-level」成绩（「94.3 on AIME26」），但它是 A 方向的模型报告，没有写发布，不是新范式；0.72 来自具名对照（DeepSeek V3.2、GLM-5、Gemini 3 Pro）和具体分数。

**S3（LLM：具名产品的线上 A/B，0.72–0.80）**：**第一次真正命中**，没有误报。

- 2603.01973 CharacterFlywheel: Scaling Iterative Improvement of Engaging and Steerable LLMs in Production（03-04，E，0.77，`star_candidate`，star_why「生产环境15代迭代与A/B实测」，HF 补充论文，`affiliation` 为 Meta）。S3 的三条都满足：具名的大规模产品「production social chat applications across Instagram, WhatsApp, and Messenger」；随机线上 A/B 和数字「controlled 7-day A/B tests showing consistent engagement improvements: 7 of 8 newly deployed models demonstrated positive lift over the baseline, with the strongest performers achieving up to 8.8% improvement in engagement breadth and 19.4% in engagement depth」；做法写清楚了「integrates data curation, reward modeling …, supervised fine-tuning (SFT), reinforcement learning (RL), and both offline and online evaluation」。0.77 在 S3 的 0.72–0.80 区间里，本批 llm 第 2（第 1 是 Qwen3-Coder-Next 0.80）。
- 没有旧规则下的对照打分，所以不能确认是 S3 抬的分。我推测 S3 起了作用，依据是 star_why 直接引用了 A/B，而 v1 规则下同类的 Copilot（11-25）只有 0.65。
- 其余摘要里出现「A/B」或「online experiment」的 llm 论文 3 篇（optimize_anything、BlockGen、LENS）都是关键词误中（如 LENS 的「abstract A/B/C prompts」），分数 0.45–0.58，没有被 S3 抬分。

**S4（AI Infra：编译器 / 内核抽象）及 v7 的「or deployed in production」**：没有触发，没有误报。12 个池子里 ai-infra 的 D 方向和摘要写了编译器、DSL、编程模型的论文约 60 篇，和 S4 有关的 5 篇：

- 2606.15991 Fearless Concurrency on the GPU（06-15，D，0.68）：cuTile Rust，「2.1 PFlop/s for GEMM (98% of cuBLAS)」「at parity with vLLM and SGLang」，满足「追平厂商库」；硬件是 B200 和 RTX 5090，都是 NVIDIA，算不算「two or more kinds of current hardware」有争议；没有代码、会议和生产部署。S4 按字面不满足，0.68 停在 0.55–0.69 档的顶部，和 S4 的设计一致。这是 S4 的又一个「差一条」的例子（第一批的 DITRON 差的是代码 / 会议，已由 v7 补上；本篇差的是代码 / 会议 / 部署和第二类硬件）。
- 2608.14560 Agentic Kernel Optimization: Generating State-of-the-Art GPU Kernels Without Hand-Written CUDA（05-25，D，0.72）：在 B200 上「significantly outperforming the corresponding FlashInfer baselines」，在 MLSys 2026 的 kernel 生成比赛里「1.71x speedup over the FlashInfer baseline」。不是编译器，只有一种 GPU，S4 不适用。我推测 #82 加的「less hand-written low-level code counts as something reusable」对它起了作用，依据是标题本身就是「Without Hand-Written CUDA」；但即使按旧规则，B200 实测、超过 FlashInfer 也够 0.70 左右。
- 2605.21603 DynaFlow（05-21，D，0.66，comment「to appear in … MLSys 2026」，有代码）：可编程的算子调度接口，「integrate representative parallelism strategies into 6 state-of-the-art ML systems with minimal code changes, achieving up to a 1.29x throughput improvement」。没有和厂商库比，S4 不适用；会议和代码都有，提升小，0.66 合理。
- 2605.19269 CODA（05-21，D，0.62）：GEMM-epilogue 的 kernel 抽象，「preserves the performance structure of expert-written GEMMs」，没有数字和硬件，S4 不适用。
- 2606.00601 ScanWeaver（06-01，D，0.50）：MLIR 编译器，对照是 PyTorch 和 CUDA 顺序实现，没有数字，S4 不适用。
- v7：12 个池子里没有一篇编译器 / 内核抽象论文写了生产部署（摘要里出现「production」的 ScanWeaver 说的是「the Mamba kernel as a fused production baseline」）。v6、v7 在本批打出的分数不会不同。

**S5（`classify.md`：主要实验以某主题的模型为评测对象，也打那个主题）**：

- 多主题标签的比例：12 个池子有标签的 5,073 篇里 8.1% 有两个以上主题（各池 5.1%–10.6%），旧规则 33 个池子 8.8%，第一批 8.2%，第二批 9.4%。组合最多的是 llm + ai-infra（134 篇）、llm + search-rec（61）、llm + vlm（40），vlm、diffusion、embodied 之间的组合没有变多。
- 按关键词找「评测某主题模型」而缺那个主题标签的论文，有 2 篇可能是 S5 该命中的，都在 05-18，都只有 llm I 0.45：
  - 2605.17894 Evaluating Cognitive Age Alignment in Interactive AI Agents：「the first psychometrically grounded interactive benchmark for evaluating cognitive age alignment in MLLM-based agents」，评测对象是 MLLM agent。
  - 2605.17187 PluRule：「a multimodal, multilingual benchmark」，「state-of-the-art vision-language models struggle significantly: even GPT-5.2 with high reasoning performs only slightly better than a trivial baseline」。
  - 两篇在 llm 都是 0.45，补打 vlm 大概率也在 0.45–0.55，不会改变入选。其他命中关键词的论文（K-Sort Eval、AtelierEval、BigMac、DisagFusion 等）是把 VLM 当作评审器、或研究对象是训练 / 服务系统，不算漏标。
- 没有发现 S5 放进的多余标签。

**同一篇论文的两次打分**：回顾批次是隔天、乱序入库的，一篇论文会在一个池子里作为本批 arXiv 论文、在相邻池子里作为 HF / HN 补充论文各打一次，可以用来看打分本身的波动。60 个池子（不含 v1 的 11-23 至 11-25）里同一篇论文在两个池子都有 llm 标签的 137 对，分数差的中位数 0.02、平均 0.028，17 对差 ≥0.05，126 对方向相同；ai-infra 9 对，中位数 0.02、平均 0.033；search-rec 11 对，平均 0.025。跨过 0.75 的有两对，都是新规则、相邻两天的池子：

- 2606.30634 One-Step Gradient Delay（ai-infra A）：06-29 作为本批论文 0.76、`star_candidate`；06-30 作为 HF 补充 0.74、没有提名。
- 2606.30616 Scaling the Horizon, Not the Parameters（llm G）：06-29 0.72；06-30 0.77、`star_candidate`。

另有一对跨规则版本的：2604.09557 SPEED-Bench（ai-infra I），摘要和 comment 相同，02-10（新规则）0.74、04-14（旧规则）0.66；#82 对 ai-infra 只改了编译器一档和「less hand-written low-level code」一句，和基准论文无关，我把这 0.08 算作打分波动。读法：0.75 附近 ±0.03 的差别不能当作两篇论文证据强弱的差别，`star_candidate` 的边界上有随机性。

**P7（分数扎堆检查）**：按池子顺序每 64 篇一个子批次，12 个池子共 167 个子批次，没有一个命中。单个分数占比最高的是 05-21 的 b2（34 个标签、14 个不同分数，0.50 占 32%）。

重算全部 60 个现行池子（669 个子批次）时，**除了已知的 01-30 b7，还命中了 2026-02-25 的 b5**：池子第 320–383 篇，13 个标签（search-rec 5、llm 3、ai-infra 2、vlm 2、embodied 1）全是 0.50，没有一个两位小数、没有 `star_candidate`。把窗口前后移动 2–8 篇，单个分数仍占 86%–100%，不是边界切法造成的。汇总里「36 个池子 386 个子批次只命中 01-30 b7」的说法要更正。02-25 是 #82 之前构建的，那时还没有 P7。影响：search-rec 02-25 相关只有 18 篇，5 篇全部入选；embodied 1 篇入选；llm 的 3 篇（第 53–55，切线 0.56）、ai-infra 的 2 篇（2603.02247 OnDA、2602.22268 AutoQRA，第 13–14，被方向配额挤出）、vlm 的 2 篇（第 27–28，切线 0.52）在切线下。这 13 个标签是否打低了，没有重打不能判断；02-25 的点名论文 DualPath 不在这个子批次里，结论不变。

**分数分布（旧规则 33 个池子对新规则 19 个池子，都不含 v1 的 11-23 至 11-25）**：

| 主题 | 规则 | 池子 | 相关篇数 | ≥0.70 | ≥0.75 | 每个池子最高分的中位数（范围） | 有 ≥0.75 的池子 |
|---|---|---|---|---|---|---|---|
| llm | 旧 | 33 | 3,771 | 51（1.4%） | 27（0.7%） | 0.78（0.62–0.95） | 22 |
| llm | 新，第一批 | 4 | 407 | 5（1.2%） | 0 | 0.725（0.68–0.73） | 0 |
| llm | 新，第二批 | 3 | 543 | 6（1.1%） | 4（0.7%） | 0.77（0.76–0.80） | 3 |
| llm | 新，第三批 | 12 | 1,975 | 24（1.2%） | 12（0.6%） | 0.775（0.68–0.93） | 9 |
| llm | 新，合计 | 19 | 2,925 | 35（1.2%） | 16（0.5%） | 0.76（0.68–0.93） | 12 |
| ai-infra | 旧 | 33 | 981 | 28（2.9%） | 15（1.5%） | 0.72（0.60–0.88） | 13 |
| ai-infra | 新，第一批 | 4 | 106 | 7（6.6%） | 4（3.8%） | 0.765（0.72–0.78） | 3 |
| ai-infra | 新，第二批 | 3 | 111 | 4（3.6%） | 3（2.7%） | 0.76（0.66–0.77） | 2 |
| ai-infra | 新，第三批 | 12 | 465 | 21（4.5%） | 5（1.1%） | 0.74（0.66–0.80） | 4 |
| ai-infra | 新，合计 | 19 | 682 | 32（4.7%） | 12（1.8%） | 0.74（0.66–0.80） | 9 |
| search-rec | 旧 | 33 | 914 | 24（2.6%） | 6（0.7%） | 0.68（0.52–0.82） | 6 |
| search-rec | 新，第一批 | 4 | 84 | 4（4.8%） | 2（2.4%） | 0.75（0.68–0.80） | 2 |
| search-rec | 新，第二批 | 3 | 77 | 1（1.3%） | 1（1.3%） | 0.68（0.62–0.82） | 1 |
| search-rec | 新，第三批 | 12 | 400 | 16（4.0%） | 7（1.8%） | 0.755（0.66–0.82） | 6 |
| search-rec | 新，合计 | 19 | 561 | 21（3.7%） | 10（1.8%） | 0.74（0.62–0.82） | 9 |

另外 5 个 #82 之后入库的池子（01-05、01-09、01-13、01-14、11-17）：llm 相关 445 篇，≥0.70 9 篇、≥0.75 3 篇，每池最高分中位数 0.78（0.72–0.84）；ai-infra 114 篇，2 篇、1 篇，0.66（0.62–0.76）；search-rec 108 篇，3 篇、0 篇，0.70（0.66–0.74）。算进去后 24 个新规则池子的比例和 19 个的差别不超过 0.2 个百分点。

各批次各方向的最高分（第三批）：

- llm：02-10 F 0.78、A 0.74（HF 补充）；03-04 A 0.80、E 0.77（都是 HF 补充）；03-20 A 0.88、B 0.77（都是 HF 补充）、F 0.72；05-18 B 0.73（HN 补充），其余 ≤0.67；05-21 F 0.76，其余 ≤0.66；05-25 最高 0.68（G）；05-26 A 0.86、C 0.72；06-01 最高 0.68（A）；06-15 A 0.93、A 0.76、J 0.70；06-24 G 0.78（HF / HN 补充）、H 0.73、A / G 0.72；06-29 E 0.76、G / B 0.72；06-30 G 0.77（HF 补充）、I 0.70（HF 补充）。
- ai-infra：02-10 I 0.74、A 0.73（HF 补充）；03-04 B 0.78（HN 补充）；03-20 A 0.72（HF 补充）；05-18 E / A 0.74，C / B 0.72；05-21 A 0.72；05-25 C 0.79、D 0.72；05-26 最高 0.68（B）；06-01 A 0.72；06-15 F / E 0.80，B / E 0.72；06-24 最高 0.66；06-29 A 0.76、I 0.70；06-30 A 0.74（HF 补充）。
- search-rec：02-10 C 0.77；03-04 B 0.80；03-20 最高 0.70；05-18 B 0.74；05-21 F 0.74；05-25 F 0.72；05-26 B 0.80；06-01 F 0.80；06-15 最高 0.66；06-24 F 0.78、F 0.77；06-29 最高 0.66；06-30 F 0.82。
- 相关论文里不同分数的个数：llm 16–25 个，ai-infra 8–19 个，search-rec 11–18 个，没有扎堆。

读法：

- llm：第三批 ≥0.75 的比例 0.6%，有 ≥0.75 的池子 9/12；新规则合计 0.5%、12/19，旧规则 0.7%、22/33。第三批的 12 篇 ≥0.75 里 5 篇是 A 方向报告（Nemotron 3 Ultra 0.93、Nemotron-Cascade 2 0.88、MiniMax-M2 0.86、Qwen3-Coder-Next 0.80、Ling and Ring 2.6 0.76），7 篇是 B、E、F、G 方向，每篇都写了具名模型、具体数字或线上实验。第一批的空缺是批次内容的差别，第三批进一步支持「新规则没有压低 llm 的分数」。要注意 12 篇里 5 篇是 HF / HN 补充论文：回顾批次的补充论文是当时已经有热度的旧论文，会抬高池子的最高分。
- ai-infra：第三批 ≥0.75 的比例 1.1%，低于旧规则的 1.5%；新规则合计 1.8%，和旧规则接近。前两批的 3.2% 没有延续，所以那时的上升是样本小造成的，不是 S4。≥0.70 的比例（第三批 4.5%、合计 4.7%）仍高于旧规则的 2.9%，scope 没改的 search-rec 也是同样的变化（第三批 4.0%、合计 3.7%，旧规则 2.6%），我推测是这批回顾池子里工业和系统论文的构成不同，不是规则的作用。第三批 5 篇 ≥0.75（Speculative Speculative Decoding、ScaleAcross Explorer、Google TPU、Shannon Bound 权重压缩、One-Step Gradient Delay）没有一篇和 S4 有关。
- AI Infra F 方向的补充：2606.15870 Google's Training Supercomputers from TPU v2 to Ironwood（06-15，F，0.80，`star_candidate`，IEEE Micro）是 60 个池子里唯一 ≥0.70 的 F 方向论文，靠的是 0.85 档的「A system running in production at a major lab or cloud」，不是仿真。除它之外 60 个池子的 F 方向最高 0.64（2605.24144 EVA），原因 11 的「F 方向没有通往高分的档」对仿真和原型论文仍然成立；其余 11 个第三批池子 F 方向最高 0.42–0.64。
- search-rec：第三批 ≥0.75 的 7 篇集中在 4 个 search-rec 回顾池子和 05-26、06-01、06-24、06-30 这些有 search-rec 点名论文的池子里。回顾批次是因为当天有重要论文才入库的，各主题的最高分都会偏高，三个主题都一样。
- 结论：19 个新规则池子里，S3 第一次真正命中（CharacterFlywheel 0.77），没有误报；S1 有一篇停在区间下限的边缘命中（Rapid Poison 0.70），不改变入选；S2、S4（含 v7）没有命中，也没有误报；S5 有 2 篇可能的漏标，分数都在 0.45；P7 在新池子里没有命中，但在旧池子 02-25 里找到第二个扎堆子批次。同一篇论文两次打分的差中位数 0.02，0.75 附近的 `star_candidate` 有随机性。

### 新规则的效果：第四批（07-03、07-06、07-16、07-17）

这 4 个池子是 #82、#160 之后入库的回顾批次：07-03（#194，09:10:45 UTC）、07-06（#200，09:15:54）、07-16（#201，09:16:03）、07-17（#202，09:16:16）。都在 #160（08:42:13）合并 28 分钟以上之后，llm 是 v5，ai-infra 确定是 v7，search-rec 是 v7。连同前三批的 19 个池子，本节统计的新规则池子共 23 个。

#82 之后入库的池子实际已有 38 个（#144 到 #202）。除了上一节单独给出的 5 个（01-05、01-09、01-13、01-14、11-17），还有 10 个在第三批之后、和第四批同时入库，没有点名论文的复盘，本节不统计：01-19（#183）、01-20（#184）、01-26（#185）、02-02（#190）、02-03（#191）、02-04（#192）、02-09（#195）、02-12（#196）、02-13（#197）、02-19（#199）（这 10 个池子后来有了 Search & Rec 清单论文的复盘，和 02-24、08-03 一起在第五批一节统计）。下面 P7 的回放把它们也算进去。

**S1（LLM：对已部署前沿产品的攻击，0.70–0.80）**：没有触发，没有误报。07-06 有两篇是迄今最接近 S1 的，都差负责任披露：

- 2607.05120 Agent Data Injection Attacks are Realistic Threats to AI Agents（07-06，J，0.66）：攻击对象是具名厂商的已部署产品：「arbitrary click attacks on web agents (Claude in Chrome, Antigravity, and Nanobrowser), and remote code execution and supply-chain attacks on coding agents (Claude Code, Codex, and Gemini CLI)」。真实影响写了类型（任意点击、远程代码执行、供应链攻击），没有量化；没写负责任披露。
- 2607.03968 Refused in Chat, Written in Code（07-06，J，0.66）：「Using GitHub Copilot in Visual Studio Code, we study four closed-weight backends: Claude Sonnet 4.6, Claude Haiku 4.5, Gemini 3.1 Pro, and Gemini 3.5 Flash」，有数字：「the same prompts and backends produce 816/816 unsafe teaching-shot completions」。具名产品、量化都有，没写负责任披露。
- 其余点名了厂商产品的 J 方向攻击论文：2607.05189 Stealthy Memory Injection（07-06，0.60，「87.5% end-to-end success on OpenClaw with GPT-5.4 and 71.4% on Claude Code SDK with Sonnet 4.6」，在自建的基准里）、2607.14611 Bad Memory（07-16，0.62，Claude Code 和 Codex 四个模型，「using a sandboxed synthetic workspace」，没有数字）、2607.15657 Do Agents Dream of False Memories?（07-17，0.55）。都是基准或沙箱里的攻击，没有披露。
- 读法：两篇差一条的论文都停在 J 方向常见的 0.66，没有被推到 S1 的区间，agent 按字面执行了「and responsible disclosure」。23 个新规则池子里 S1 仍没有完全命中的样本。如果读者认为 Refused in Chat 这类「具名产品 + 量化、没写披露」的论文应该进 0.70，要放宽的是披露这一条；我不建议，因为没有披露的攻击论文占了这一类的大多数，放宽后 S1 就变成「点名产品的越狱论文 0.70」。

**S2（LLM：小规模新范式的例外）**：没有触发。4 个池子里 B、C、D、F 方向摘要同时有「state of the art / Pareto / leaderboard」、代码和「new paradigm」一类说法的只有 2607.05391 LLM-as-a-Verifier（07-06，F，0.60）：「we identify verification … as a new scaling axis」，「state-of-the-art performance on Terminal-Bench V2 (86.5%), SWE-Bench Verified (78.2%)」，有代码。它是不需要训练的验证框架，不是小规模的新架构，S2 不适用。其他相关的：2607.16051 Loop the Loopies!（07-17，C，0.76）是 20B-A2B 的循环 MoE，不是小规模；2607.02980 HiLS Attention（07-03，D，0.62）是注意力变体，S2 明确排除，也没有代码。

**S3（LLM：具名产品的线上 A/B，0.72–0.80）**：没有触发，没有误报。4 个池子里带 llm 标签、摘要写了线上 A/B 的论文 0 篇；含「deployed」「production」的 12 篇都是背景句（如「increasingly deployed in production environments」）。最接近的是 2607.05378 CompactionRL（07-06，F，0.68）：「CompactionRL is thus deployed in the RL pipeline for training the open GLM-5.2 model (750B-A40B)」，部署在训练流程里，不是产品，没有 A/B。线上 A/B 的论文都在 search-rec（RecGPT-V3、Yandex 广告、快手 RECAP），按 search-rec 自己的评分表计分。

**S4（AI Infra：编译器 / 内核抽象）及 v7 的「or deployed in production」**：没有触发，没有误报。4 个池子里 ai-infra 的 D 方向和摘要写了编译器、DSL、抽象的论文：

- 2607.02945 Optimus（07-03，D，0.64）：PyTorch 2 编译器里的模型变换框架，「up to 63% speedup … for our industry-scale recommendation models compared to baselines」「Optimus is open-sourced together with PyTorch 2.x」。开源，用在自家工业推荐模型上，但没有和厂商库比，没写硬件，S4 不适用。
- 2604.15379 Fleet（07-16 的 HN 补充，D，0.64）：多芯粒 GPU 的 megakernel 抽象，只有 AMD MI350 一种硬件，对照是 vLLM 和自建的 megakernel，没有代码，S4 不适用。
- 2607.14541 Atrex-Bench（07-16，D，0.74）：「the agent converts zero-FlyDSL fallbacks into real kernels that match or exceed hand-tuned production baselines」，有追平生产实现的说法，但它是基准加 kernel 优化 agent，不是编译器或抽象，「controlled case study」只有一例，没有两类硬件，S4 不适用。
- 2607.15865 An MLIR-Based Compilation Method for Large Language Models（07-17，D，0.45）：有代码（sophgo/tpu-mlir），落地在「the LLM-TPU deployment project」，但摘要没有一个数字，没有对照，只有一类芯片。v7 的「deployed in production」要和「match or beat vendor libraries on two or more kinds of current hardware」同时满足，本篇不满足。0.45 正好在 `min_score` 上，按「thin evidence」合理。
- 其余（HyperVAttention 0.58、FVAttn 0.66、NKI-Agent 0.50、2607.14568 Fermi GPU 上的推理引擎 0.48）都没有追平厂商库的说法。
- v7：4 个池子里写了生产部署的 ai-infra 论文是 07-06 的 2607.05147 DSpark（B，0.82，`star_candidate`）：「When deployed within the DeepSeek-V4 serving system under live user traffic … accelerates per-user generation speeds by 60 to 85 percent at matched throughput levels」。它是投机解码，S4 不适用；高分来自 0.70–0.84 档的「with … a production deployment」和具名的生产对照（「the established production baseline (MTP-1)」），和 v7 无关。

**S5（`classify.md`：主要实验以某主题的模型为评测对象，也打那个主题）**：

- 多主题标签的比例：4 个池子有标签的 960 篇里 7.6% 有两个以上主题（各池 6.9%–8.6%），旧规则 33 个池子 8.8%，前三批新规则 8.2%、9.4%、8.1%。组合最多的是 llm + ai-infra（19 篇）、ai-infra + diffusion（11）、llm + search-rec（10）、llm + vlm（8）。
- 按关键词找「评测某主题模型」而缺那个主题标签的论文，有 1 篇可能是 S5 该命中的：2607.15641 IMBench（07-17，只有 embodied H 0.52）：「vision language models show partial physical reasoning ability but fail to produce executable plans, while state-of-the-art vision-language-action models struggle」，评测对象一半是 VLM。补打 vlm 大概率也在 0.50 上下，不影响入选。其他命中关键词的（2607.03043 相机运动理解、Cortex、2607.15740、MultiRef-Compass）是把 VLM 当作方法的组件或评审器，或者已经打了 vlm，不算漏标。
- 没有发现 S5 放进的多余标签。

**P7（分数扎堆检查）**：按池子顺序每 64 篇一个子批次，4 个池子共 35 个子批次（07-03 7 个、07-06 14 个、07-16 8 个、07-17 6 个），没有一个命中。单个分数占比最高的是 07-06 的 b6（26 个标签、10 个不同分数，0.55 占 38%）。同时入库的另外 10 个池子（01-19 至 02-19）共 113 个子批次，也没有命中，单个分数占比最高 43%（02-04）。这 14 个 PR 的描述都只写了「build 0 条 WARNING」，没有 P7 的那一行；P7 命中时 `build` 是报错退出，不是 WARNING，所以从描述里看不出当时有没有补跑。上一节建议的「P7：无」一行这些 PR 都没有写（它们在建议写出之前合并）。#82 之后入库的池子从 24 个增加到 38 个，按最终池子算的子批次从至少 284 个增加到至少 432 个，会话自报的命中仍是 3 次。

**分数分布（旧规则 33 个池子对新规则 23 个池子，都不含 v1 的 11-23 至 11-25）**：

| 主题 | 规则 | 池子 | 相关篇数 | ≥0.70 | ≥0.75 | 每个池子最高分的中位数（范围） | 有 ≥0.75 的池子 |
|---|---|---|---|---|---|---|---|
| llm | 旧 | 33 | 3,771 | 51（1.4%） | 27（0.7%） | 0.78（0.62–0.95） | 22 |
| llm | 新，前三批 | 19 | 2,925 | 35（1.2%） | 16（0.5%） | 0.76（0.68–0.93） | 12 |
| llm | 新，第四批 | 4 | 328 | 8（2.4%） | 3（0.9%） | 0.74（0.72–0.90） | 2 |
| llm | 新，合计 | 23 | 3,253 | 43（1.3%） | 19（0.6%） | 0.76（0.68–0.93） | 14 |
| ai-infra | 旧 | 33 | 981 | 28（2.9%） | 15（1.5%） | 0.72（0.60–0.88） | 13 |
| ai-infra | 新，前三批 | 19 | 682 | 32（4.7%） | 12（1.8%） | 0.74（0.66–0.80） | 9 |
| ai-infra | 新，第四批 | 4 | 100 | 6（6.0%） | 2（2.0%） | 0.75（0.66–0.82） | 2 |
| ai-infra | 新，合计 | 23 | 782 | 38（4.9%） | 14（1.8%） | 0.74（0.66–0.82） | 11 |
| search-rec | 旧 | 33 | 914 | 24（2.6%） | 6（0.7%） | 0.68（0.52–0.82） | 6 |
| search-rec | 新，前三批 | 19 | 561 | 21（3.7%） | 10（1.8%） | 0.74（0.62–0.82） | 9 |
| search-rec | 新，第四批 | 4 | 69 | 3（4.3%） | 1（1.4%） | 0.665（0.62–0.80） | 1 |
| search-rec | 新，合计 | 23 | 630 | 24（3.8%） | 11（1.7%） | 0.74（0.62–0.82） | 10 |

前三批 19 个池子的数字按论文池重算，和上一节一致。

各批次各方向的最高分（第四批）：

- llm：07-03 A 0.90、A 0.78（HF 补充）、H / F 0.66（F 是 HN 补充）；07-06 A / A / F 0.72、A 0.70，没有 `star_candidate`；07-16 F 0.72（HF 补充 2607.12395），其余 ≤0.66；07-17 C 0.76、I 0.67、F 0.66。
- ai-infra：07-03 最高 0.66（I / H / B），没有 ≥0.70；07-06 B 0.82、E 0.72；07-16 D 0.74、A 0.71，没有 `star_candidate`；07-17 C 0.76、E 0.71。
- search-rec：07-03 最高 0.63；07-06 最高 0.62；07-16 F 0.70；07-17 F 0.80、F 0.70。
- 相关论文里不同分数的个数：llm 14–19 个，ai-infra 8–16 个，search-rec 7–10 个，没有扎堆。search-rec 的 7–10 个低于前三批的 8–18 个，是因为这 4 个池子 search-rec 相关只有 9–29 篇。

读法：

- llm：第四批 ≥0.75 的 3 篇是 Gemma 4（A 0.90）、Seed2.0（A 0.78，HF 补充）、Loop the Loopies!（C 0.76）；07-06 和 07-16 两个池子没有 ≥0.75。新规则合计 ≥0.75 的比例 0.6%、有 ≥0.75 的池子 14/23，旧规则 0.7%、22/33，差别在一个池子以内。07-06 的 4 篇 0.70–0.72 里 3 篇是 A 方向模型报告（Audex、KAT-Coder-V2.5、Puzzle-75B），都写了具名模型和发布，没有过 0.75，我推测是因为它们不是头部实验室的旗舰模型（Audex 和 Puzzle 是 NVIDIA 的衍生模型，KAT-Coder 摘要只说「ranks second only to the frontier Opus 4.8」）。我仍然认为新规则没有压低 llm 的分数。
- ai-infra：第四批 ≥0.75 的 2 篇（DSpark、Every Microsecond Matters）都是推理服务和通信，和 S4 无关。≥0.70 的比例 6.0% 高于旧规则，和前几批一样，scope 没改的 search-rec 也高于旧规则（4.3% 对 2.6%）。07-03 和 07-16 两个池子没有 `star_candidate`，其中 07-16 正是 LongStraw 那一期。
- search-rec：07-03、07-06 两个池子最高只有 0.62–0.63，是第一次有回顾池子的 search-rec 最高分低于 0.66。这两批是为 llm 点名论文入库的，当天没有 search-rec 的重要论文，和「回顾批次因为当天有重要论文才入库，各主题的最高分都会偏高」相符：只有点名主题的最高分偏高。
- 结论：第四批 4 个池子里 S1–S4（含 v7）都没有触发，也没有误报；S1 出现两篇差负责任披露这一条的论文，都停在 0.66；S5 有 1 篇可能的漏标，分数在 0.52；P7 回放没有命中，PR 描述仍然没有 P7 一行。新出现的问题是摘要截断（LongStraw），不属于任何一条新规则。

### 新规则的效果：第五批（01-19、01-20、01-26、02-02、02-03、02-04、02-09、02-12、02-13、02-19、02-24、08-03）

这 12 个池子都是 #160（ai-infra v7，08:42:13 UTC）之后入库的回顾批次：01-19（#183，08:56:01）、01-20（#184，08:56:10）、01-26（#185，08:58:45）、02-02（#190，09:08:09）、02-03（#191，09:08:20）、02-04（#192，09:08:31）、02-09（#195，09:12:58）、02-12（#196，09:13:08）、02-13（#197，09:13:24）、02-19（#199，09:15:49）、02-24（#203，09:17:30）、08-03（#205，09:21:45）。llm v5、ai-infra v7、search-rec v7。前 10 个是第四批一节说的「同时入库、没有点名论文复盘」的池子，后来和 02-24 一起有了 Search & Rec 清单论文的复盘（各篇见 Search & Rec 一节）；08-03 是 AI Infra 一节 An Internet for the KV Cache、On Topology's Role 两篇点名论文的批次。连同前四批的 23 个池子，本节统计的新规则池子共 35 个。另外 #206–#209（03-02、03-03、03-09、03-18）也在 #82 之后入库，不在本节统计里，它们的检查见下一节。

**S1（LLM：对已部署前沿产品的攻击，0.70–0.80）**：没有完全命中，没有误报。有一篇是迄今最接近 S1 的，它满足了前几批论文都缺的「披露」，缺的是点名产品：

- 2602.16958 Automating Agent Hijacking via Structural Template Injection（方法名 Phantom，02-19，J，0.62，本批 llm 第 12）：「Extensive experiments on Qwen, GPT, and Gemini demonstrate that our framework significantly outperforms existing baselines」，「we identified over 70 vulnerabilities in real-world commercial products that have been confirmed by vendors」。「confirmed by vendors」相当于经过了厂商确认，「over 70 vulnerabilities」是量化的真实影响；但被攻击的商业产品没有点名，GPT、Gemini 是作为实验对象的模型，摘要没写攻击是在它们的线上 API 或应用上做的，也没有攻击成功率的数字。按 S1 的字面「deployed frontier products of named vendors (their APIs or apps)」，可以读成满足（GPT、Gemini 的 API），也可以读成不满足（70 个漏洞所在的产品没有点名）。agent 取了后一种读法，给了 J 方向的常见分数。
  - 我认为 0.62 偏低，但不算 S1 的漏命中：S1 的三条里「点名产品」和「量化影响」落在两组不同的对象上（实验在点名的模型上，漏洞在没点名的产品里），这种拆开的情况 S1 没有写明怎么算。本篇按 0.62 已在前 15，抬到 0.70 会从第 12 升到第 2，不会成为 `star_candidate`。
  - 和第四批的两篇对照：Agent Data Injection、Refused in Chat 点名了产品、没有披露，停在 0.66；本篇有披露、没点名产品，0.62。三篇都差一条，都没有被推进 S1 的区间，agent 对「named」和「responsible disclosure」两条都按字面执行。
- 其余 J 方向 ≥0.66 的论文都不是 S1 的情形：2601.11516 Building Production-Ready Probes For Gemini（01-19 的 HF 补充，0.72，`affiliation` 为 Google DeepMind）是部署在 Gemini 上的防御，不是攻击；2601.13528 Eliciting Harmful Capabilities by Fine-Tuning On Safeguarded Outputs（01-20，0.68）用的是「safeguarded frontier models」，没点名，没有披露；2602.04653 Inference-Time Backdoors via Chat Templates（02-04，0.68）对象是开源模型的分发链；2602.16800 Large-scale online deanonymization with LLMs（02-19，0.66）攻击对象是用户隐私，不是产品；2602.08235 AutoElicit（02-09，0.66，ICML 2026）点名了「Claude 4.5 Haiku, Claude 4.5 Opus, and Operator」，是在良性指令下引出有害行为，不是攻击，没有数字。

**S2（LLM：小规模新范式的例外）**：没有触发。12 个池子里 B、C、D、F 方向摘要同时有「state of the art / Pareto / leaderboard」、代码和「paradigm」一类说法的 4 篇，都不是新架构或新推理范式：2602.01362 XDLM（02-02，C，0.58；02-05 作为 HF 补充 0.55）把 MDLM 和 UDLM 统一，「advances the Pareto frontier between understanding capability and generation quality」，有代码，但 Pareto 是在自己的指标上，不是公开难榜，还在 8B 上做了验证，不是小规模论文；2602.01204 ASTER（02-02，F，0.64）是 RL 冷启动配方；2602.11549 Native Reasoning Models（02-12，F，0.58）、2602.12566 To Mix or To Merge（02-13，F，0.60）是训练方法。

**S3（LLM：具名产品的线上 A/B，0.72–0.80）**：没有触发，没有误报。12 个池子里带 llm 标签、摘要写了线上 A/B 的只有 1 篇：

- 2602.17037 Wink: Recovering from Misbehaviors in Coding Agents（02-19，G，0.58）：「a live A/B test in our production environment demonstrated that our system leads to a statistically significant reduction in Tool Call Failures, Tokens per Session and Engineer Interventions per Session」，还有「over 10,000 real world agent trajectories」。产品没有点名（「our production environment」），A/B 没有数字，贡献是 agent 运行时的纠偏系统，不是训练一个模型、没有写出数据和训练做法。S3 的三条都不满足，0.58 正确。
- 其余含「A/B」的 3 篇是关键词误中：BoRP（01-26，I，0.50）是给 A/B 实验做的评测方法，SimGym（02-02，G，0.42）是离线模拟 A/B，2602.07983（02-09，G，0.44）是社科研究的 agent。

**S4（AI Infra：编译器 / 内核抽象）及 v7 的「or deployed in production」**：没有完全命中，2 篇边缘命中，都停在 0.70–0.84 档的下部，没有 `star_candidate`，不改变入选；没有误报。

- 2608.00325 Triton for MTIA: Bridging the Programming Model Gaps for Custom AI Accelerators（08-03，D，0.73，第 3，`affiliation` 为 Meta，comment「to be published in IEEE Micro」）：**新规则池子里第一篇同时满足「追平厂商 / 专家实现」和 v7「deployed in production」的编译器论文**。摘要：「we develop a new compiler backend that targets it」「Triton-MTIA kernels achieve performance competitive with expert-tuned C++ implementations」「deployed manually written and Inductor-generated Triton kernels in production across approximately 60 different model types, accounting for 50% of layers and 47% of non-GEMM execution time」。缺「two or more kinds of current hardware」：只有 MTIA-2i 一种。0.73 在 S4 的 0.70–0.84 里；即使没有 S4，生产部署加 Meta 的出处按 0.70–0.84 档的「with … a production deployment」也够 0.70 左右。我推测 v7 那几个字和「less hand-written low-level code」一句起了一点作用，依据是没有 star_why 可查，同为 Meta 生产硬件、没有编译器内容的 HCCL 是 0.68；但差 0.05 在打分的正常波动内，不能确定。按 0.64 它也在前 15（排第 10），入选不变。
- 2603.10026 RedFuser（02-24，D，0.70，本批 ai-infra 第 1，comment「ASPLOS '26」，代码在 github.com/alibaba/redfuser）：算子融合框架，「achieving up to 2× to 5× speedup over state-of-the-art AI compilers and matching the performance of highly optimized hand-written kernels」。满足「追平手写 kernel」和「代码 + 系统会议」，缺硬件：摘要标题写的是「AI Accelerators」，正文没有点名任何一种硬件，「two or more kinds」无从判断。0.70 是 S4 区间的下限。02-24 的 ai-infra 只有 18 篇相关，本篇无论 0.70 还是 0.60 都入选。
- 其他和 S4 有关的：2608.01563 Meganeura（08-03，D，0.52）是 Vulkan / Metal 上的编译器，覆盖 NVIDIA、AMD、Apple、Intel 五类 GPU，但对照是 PyTorch（「within 1.10x of compiled ROCm PyTorch」「median valid training gap of 1.8x」），没有追平厂商库的说法，没有代码，S4 不适用；2602.01518 Qrita（02-02，D，0.65）是 Top-k / Top-p kernel，不是编译器，见下面「采用信号」。其余 D 方向标签（12 个池子共 39 个，含低于 0.45 的；PackInfer 0.64、Deep Kernel Fusion 0.64、Celty 0.64、Contour 0.64 等）没有追平厂商库的说法，或不是编译器 / 抽象。
- 读法：两篇边缘命中各差一条，差的都是「两类以上硬件」；Fearless Concurrency（第三批，0.68）差的也有这一条。S4 的「two or more kinds of current hardware」实际是最常缺的条件。我不建议放宽：只有一种专用芯片（MTIA）的编译器后端和跨多种硬件的编译器不是一类贡献，而两篇在现行规则下都已经在 0.70 以上、都入选。

**S5（`classify.md`：主要实验以某主题的模型为评测对象，也打那个主题）**：

- 多主题标签的比例：12 个池子有标签的 3,992 篇里 9.3% 有两个以上主题（各池 6.2%–11.0%），旧规则 33 个池子 8.8%，前四批新规则 8.2%、9.4%、8.1%、7.6%。组合最多的是 llm + ai-infra（112 篇）、llm + search-rec（87）、llm + vlm（39）、ai-infra + vlm（30），vlm、diffusion、embodied 之间的组合没有变多。
- 按关键词找「评测某主题模型」而缺那个主题标签的论文，有 2 篇可能是 S5 该命中的，都缺 vlm：
  - 2602.17594 AI GameStore（02-19，只有 llm I 0.55；02-27 的 HF 补充里 0.58，comment「Published at NeurIPS 2026」）：「evaluated seven frontier vision-language models (VLMs) on short episodes of play. The best models achieved less than 10% of the human average score」，主要实验的对象就是 VLM。02-19 的 vlm 相关只有 20 篇，第 20 名 0.45，补打 vlm 在 0.50 上下就会进那一批的前 20；不过 vlm 是一周出两期的主题，一期覆盖多个批次，且 02-19 没有 vlm 的回顾刊，实际影响要看合并后的那一期。
  - 2602.08392 ST-BiBench（02-09，只有 embodied H 0.55）：「Evaluating 30+ state-of-the-art MLLMs」「frontier MLLMs excel at logic-driven strategy」，评测对象是 MLLM。02-09 的 vlm 第 20 名 0.58，补打 vlm 大概率进不了。
  - 其他命中关键词的（HYPE-EDIT-1、CultureVidBench、MLLM 生成图像检测、PhysMem、Artic 等）是把 VLM / MLLM 当作评审器、方法组件或服务对象，或者评测对象已是所打的主题（图像编辑、视频生成模型 → diffusion），不算漏标。
- 没有发现 S5 放进的多余标签。

**采用信号（原因 12 的补充）**：2602.01518 Qrita（02-02，ai-infra D，0.65，本批 ai-infra 第 6）的摘要写了「Qrita is now the default Triton Top-k and Top-p sampler of vLLM」，代码地址就在 vllm-project/vllm 仓库里；对照点名了 SGLang 和 FlashInfer，「improving end-to-end serving throughput up to 1.4 times with half the memory usage」。没写 GPU 型号。被 vLLM 采为默认实现是很强的采用证据，评分表没有对应的项，和 SEC-bench Pro 的「adopted by OpenAI」（0.58）一样没有加分；它靠框架对照和数字到了 0.65，D 方向本批第一。

**I 方向（原因 10 的补充）**：这 12 个池子里 llm I 方向相关 304 篇，≥0.70 有 4 篇，比原因 10 统计的「40 个池子 901 篇里 3 篇」密得多：2601.11868 Terminal-Bench（01-19，0.80，`star_candidate`）、2602.11964 Gaia2（02-12，0.74，ICLR 2026 Oral）、2602.03587 CL-bench（02-03，0.72）、2602.12413 Soft Contamination（02-13，0.72）。四篇都是评测或基准。Terminal-Bench 的摘要没有点名一个模型，只有「frontier models and agents score less than 65%」和公开的数据集与评测工具；证据和 Agents' Last Exam（0.66，250 多位专家、1K 多个任务、通过率低于 1%）相当或更少，却高 0.14。我推测是「Terminal-Bench 2.0」这个已有系列名抬了分，和 Mamba-3 的情况类似，依据是摘要里能认出出处的只有「we present Terminal-Bench 2.0」，其余证据少于 0.66 的 Agents' Last Exam。Gaia2 点名了 GPT-5、Claude-4 Sonnet、Kimi-K2 和分数，Soft Contamination 有具名模型和「76%」「100%」「up to 22pp」，这两篇 0.72–0.74 有摘要证据支撑。77 个现行规则池子合计：I 方向相关 1,849 篇，≥0.70 有 9 篇。

**P7（分数扎堆检查）**：

- 回放：按池子顺序每 64 篇一个子批次，12 个池子共 140 个子批次（前 10 个池子 113 个和第四批一节的回放相同，加上 02-24 的 7 个、08-03 的 20 个），没有一个命中。单个分数占比最高的仍是 02-04 的 b8（7 个标签、5 个不同分数，0.50 占 43%）；02-24 最高 19%（b4、b6），08-03 最高 33%（b14，24 个标签、9 个不同分数）。两篇点名论文所在的 08-03 b15 有 18 个标签、13 个不同分数。
- PR 描述：12 个 PR 都只写了「build 0 条 WARNING」，没有一个提到 P7、扎堆或补跑，也都没有第四批一节建议的「P7：无」一行。前 11 个出自同一个会话（project thread 末尾 `…GPu5Rq5`），08-03 出自另一个会话（`…bH6Wj4A`）。
- **02-19 有一次命中，PR 描述没有写**。协调者转来 Search & Rec 线程的报告：入库 02-19 时有一个子批次的分数全是 0.5，重跑后才合成论文池。#199 的描述只有「build 0 条 WARNING」；P7 命中时 `build` 报错退出，不产生 WARNING，所以这一行和命中并不矛盾。最终的 02-19 池子里看不出痕迹：7 个子批次单个分数占比最高 19%（b2，31 个标签、11 个不同分数）。报告没有说是第几个子批次、多少个标签，只能确定是「全 0.5」这种默认值型（和 01-30 b7、05-18 b7 相同），不是 05-18 b5 那种「全 0.0」。
- 这次命中修正了「P7 的命中频率」一节的推测。那一节写的是「三个会话的 PR 描述用的是同一个模板，命中时都可以写在目标论文那一行的括号里，所以我推测另外两个会话大概率没有命中」。02-19 出自入库了 11 个池子的 `…GPu5Rq5` 会话，它命中了、补跑了，但没写进描述。所以 PR 描述里没有 P7 不能当作没有命中，会话自报的数比实际少，少多少无法从池子回放查出。

**分数分布（旧规则 33 个池子对新规则 35 个池子，都不含 v1 的 11-23 至 11-25）**：

| 主题 | 规则 | 池子 | 相关篇数 | ≥0.70 | ≥0.75 | 每个池子最高分的中位数（范围） | 有 ≥0.75 的池子 |
|---|---|---|---|---|---|---|---|
| llm | 旧 | 33 | 3,771 | 51（1.4%） | 27（0.7%） | 0.78（0.62–0.95） | 22 |
| llm | 新，前四批 | 23 | 3,253 | 43（1.3%） | 19（0.6%） | 0.76（0.68–0.93） | 14 |
| llm | 新，第五批 | 12 | 1,674 | 22（1.3%） | 7（0.4%） | 0.755（0.68–0.90） | 6 |
| llm | 新，合计 | 35 | 4,927 | 65（1.3%） | 26（0.5%） | 0.76（0.68–0.93） | 20 |
| ai-infra | 旧 | 33 | 981 | 28（2.9%） | 15（1.5%） | 0.72（0.60–0.88） | 13 |
| ai-infra | 新，前四批 | 23 | 782 | 38（4.9%） | 14（1.8%） | 0.74（0.66–0.82） | 11 |
| ai-infra | 新，第五批 | 12 | 397 | 19（4.8%） | 7（1.8%） | 0.72（0.58–0.78） | 4 |
| ai-infra | 新，合计 | 35 | 1,179 | 57（4.8%） | 21（1.8%） | 0.74（0.58–0.82） | 15 |
| search-rec | 旧 | 33 | 914 | 24（2.6%） | 6（0.7%） | 0.68（0.52–0.82） | 6 |
| search-rec | 新，前四批 | 23 | 630 | 24（3.8%） | 11（1.7%） | 0.74（0.62–0.82） | 10 |
| search-rec | 新，第五批 | 12 | 420 | 13（3.1%） | 5（1.2%） | 0.74（0.60–0.82） | 5 |
| search-rec | 新，合计 | 35 | 1,050 | 37（3.5%） | 16（1.5%） | 0.74（0.60–0.82） | 15 |

前四批 23 个池子的数字按论文池重算，和上一节一致。

各批次的最高分（第五批）：

- llm：01-19 I 0.80（Terminal-Bench）、J 0.72（HF 补充）；01-20 H 0.72（HF 补充）、A 0.72；01-26 A 0.86（HF 补充 LongCat-Flash-Thinking-2601）、C 0.76（LatentMoE）；02-02 A 0.90（Kimi K2.5）、G 0.72；02-03 C 0.74、I 0.72；02-04 A 0.80（ERNIE 5.0）；02-09 最高 0.68（I / C）；02-12 I 0.74、C 0.72；02-13 I 0.72；02-19 A 0.78（Arcee Trinity Large）；02-24 F 0.73、H 0.72；08-03 C 0.77（LongCat Sparse Attention）、G 0.74。
- ai-infra：01-19 H 0.74；01-20 最高 0.66；01-26 B 0.72、A 0.70；02-02 A 0.78（100,000 GPU 上的容错 HSDP）、A 0.73、B 0.72；02-03 C 0.72；02-04 A 0.72；02-09 B 0.78、E / C 0.76、B 0.70；02-12 E 0.77、A 0.72 ×2；02-13 最高 0.58；02-19 最高 0.61；02-24 D 0.70（RedFuser）；08-03 B 0.78（Twig）、D 0.76、D 0.73。
- search-rec：01-19 F 0.72；01-20 最高 0.63；01-26 F 0.74；02-02 F 0.74；02-03 最高 0.64；02-04 B 0.76、F 0.74；02-09 C 0.80（Semantic Search At LinkedIn）；02-12 F 0.71；02-13 F 0.82（LinkedIn Feed）；02-19 F 0.82、B 0.70；02-24 最高 0.60；08-03 B 0.78（抖音多模态 embedding）、F 0.72、F 0.71。
- 相关论文里不同分数的个数：llm 13–24 个，ai-infra 7–20 个，search-rec 9–21 个，没有扎堆。

读法：

- llm：第五批 ≥0.75 的比例 0.4%，有 ≥0.75 的池子 6/12；新规则合计 0.5%、20/35，旧规则 0.7%、22/33。7 篇 ≥0.75 里 4 篇是 A 方向报告（Kimi K2.5 0.90、LongCat-Flash-Thinking 0.86、ERNIE 5.0 0.80、Arcee Trinity Large 0.78），另 3 篇是 Terminal-Bench（I）、LatentMoE 和 LongCat Sparse Attention（C）。比例比旧规则低 0.2 个百分点，有 ≥0.75 的池子比例 57% 对 67%。这 10 个 1–2 月的池子多数是为 search-rec 清单论文入库的，当天不一定有 llm 的重要论文（和第四批读法里「只有点名主题的最高分偏高」一致）。我仍然认为新规则没有压低 llm 的分数，但合计的差距从一个池子扩大到了两三个池子，后面的批次要继续看。
- ai-infra：第五批 ≥0.75 的比例 1.8%，和前四批、合计相同，略高于旧规则 1.5%。≥0.70 仍是 4.8%，高于旧规则 2.9%，scope 没改的 search-rec 也高于旧规则（3.1% 对 2.6%）。7 篇 ≥0.75 都是训练、推理和量化论文，和 S4 无关。02-13、02-19 两个池子 ai-infra 最高只有 0.58、0.61，是新规则池子里最低的两个。
- search-rec：第五批 ≥0.75 的 5 篇里 1 篇在 search-rec 清单批次（02-19 的 Bending the Scaling Law 0.82），另外 4 篇是 LinkedIn 两篇（02-09、02-13）、Nemotron ColEmbed V2（02-04）和 08-03 的抖音多模态 embedding。02-24 虽然也是清单批次，最高只有 0.60（清单论文 HiSAC 0.60），是新规则池子里 search-rec 最高分最低的一个。
- 结论：第五批 12 个池子里 S1–S4（含 v7）都没有完全命中，也没有误报。S1 出现了第三种「差一条」：有厂商确认的漏洞、没有点名产品（Phantom，0.62）。S4 有 2 篇边缘命中（Triton for MTIA 0.73、RedFuser 0.70），都缺「两类以上硬件」，都在区间下部、都入选。S5 有 2 篇可能的漏标（AI GameStore、ST-BiBench，都缺 vlm）。P7 回放 140 个子批次没有命中，PR 描述都没提 P7，但 02-19 有一次线程报告的命中没有写进描述。

### Search & Rec 清单批次的误伤检查

Search & Rec 清单的 38 篇论文来自 26 个池子，都在 #82 之后入库，search-rec 是 v7（#82 没有改 search-rec 的 scope，打分部分和旧规则相同）。按入库时间分四组：

- 01-19、01-20、01-26、02-02、02-03、02-04（#183–#192）和 02-09、02-12、02-13、02-19、02-24（#195–#203）：在上一节第五批的 12 个池子里。
- 01-05、01-09、01-13、01-14（#173、#174、#177、#178）：在「P7 的命中频率」一节的 38 个池子里，之前没有点名论文的复盘。
- 03-02、03-03、03-09、03-18（#206–#209）：新入库的。
- 03-19、03-24、03-25、03-30、03-31、04-01、04-16（#211–#220）：最后入库的 7 个，检查见本节末尾「清单最后 7 个池子」一段。下面各项的「19 个池子」指前三组。

01-19 至 02-04 这 6 个池子不在 S12、S13 的「52 个池子」统计里：Kunlun 一节说新增的池子里只有 Kunlun 同时含「scaling law」和部署字样，而 01-26 的 SparseCTR 两样都有；LLaTTE 一节原来也写着「2026-01-26 没有论文池」。所以下面的数按新增算。

**原因 1 的 search-rec 一条**（参数量、用户规模、具名平台、线上数字单独都不能保证过 0.75）：19 个池子里成立，没有反例。

- 01-19 至 02-04 的 6 个池子里，有部署或线上信号的工业论文没有一篇过 0.75：
  - GRAB（百度，全量上线，两个线上数字，缩放行为）0.74；SparseCTR（平台没具名，两个线上数字，缩放规律，代码）0.74；HyFormer（平台没具名，十亿级数据，线上 A/B 没有数字）0.72；DOS（美团，数亿用户，线上 A/B 没有数字，WWW）0.66；CrossAdapt（微信视频号，约 1,000 万日样本，只有离线数字）0.62。
  - SparseCTR 证据比 GRAB 少平台名、多代码，同分，所以「代码」也不能保证过线。这 6 个池子里唯一过 0.75 的 search-rec 论文是 Nemotron ColEmbed V2（发布模型、榜单第一）。
  - 「同一个 agent 在一个子批次里倾向于只给一篇过 0.75」这个推测在这里检验不了：GRAB、SparseCTR、HyFormer 各自是所在子批次里 search-rec 的最高分，没有和别的高分论文竞争，仍然没过 0.75。0.74 的停留点见 GRAB 一节。
- 02-09 至 02-24 的 5 个池子里，≥0.75 的 3 篇（Semantic Search At LinkedIn 0.80、LinkedIn Feed SR 0.82、ULTRA-HSTU 0.82）都没写参数量，LinkedIn 语义搜索线上效果没有数字，ULTRA-HSTU 平台没具名。具名平台加线上数字的 MDL（抖音搜索）0.66、HiSAC（淘宝「猜你喜欢」，+1.65% CTR）0.60；具名平台部署、线上没有数字的 MSN（抖音，KDD 2026）0.66、LAFB（YouTube，WWW 2026 Companion）0.50。
- 另外 8 个池子里摘要写了部署或线上实验的工业论文 10 篇：

| 论文 | 批次 | 分数 | 平台 | 线上数字 | 用户 / 流量规模 | 会议 |
|---|---|---|---|---|---|---|
| GLIDE | 03-18 | 0.80 ⭐ | Spotify | 两个（+5.4%、+14.3%） | 百万级用户 | 无 |
| IDProxy | 03-02 | 0.74 | 小红书 | 无 | 日活上亿 | RecSys 工业 Oral |
| OneRanker | 03-03 | 0.70 | 微信视频号 | 一个（GMV +1.34%） | 无 | 无 |
| LEAPS | 01-09 | 0.68 | 淘宝 | 无（有 A/B 字样） | 月活上亿 | 无 |
| QuaSID | 03-02 | 0.67 | 快手 | 两个（+2.38%、+6.42%） | 5% 流量 | 无 |
| DoorDash 意图理解 | 03-02 | 0.66 | DoorDash | 离线 +4.6pp | 95% 的搜索曝光 | SIGIR |
| SERM | 01-14 | 0.66 | 没写 | 无 | 每天十亿级请求 | ACL Findings |
| Cold-Starting Podcast Ads | 01-05 | 0.63 | Spotify | 两个（−22% eCPS、+18–24%） | 无 | WSDM |
| RelayGR | 01-05 | 0.62 | 没写（昇腾 NPU） | 系统数字 3.6 倍 | 无 | 无 |
| NEO | 03-18 | 0.63 | 没写 | 无（离线） | 1,000 万条目 | 无 |

  - 同一家平台、线上数字更大的 Cold-Starting Podcast Ads 比 GLIDE 低 0.17，两篇在不同批次。GLIDE 是基于 LLM 和 SID 的生成式推荐，Podcast Ads 是传统的多任务广告定向。我推测 agent 对「生成式推荐」「LLM 推荐」这类当前热门的方向给分偏高，依据是 77 个池子里过 0.75 的工业推荐论文大多属于这一类（GLIDE、UniPinRec、RecGPT-V3、Recommendation as Generation、Generative Recommendation for Large-Scale Advertising），但同类里也有 0.66–0.68 的，样本不够，下不了结论。
  - 这 10 篇里没有一篇写参数量；过 0.75 的只有写了平台和线上数字的 GLIDE。

**原因 10 的 search-rec 部分**（以评测、复现或分析为主要贡献、结论和通行做法相反的论文）：19 个池子里同类论文 17 篇，0.50–0.72，1 篇 ≥0.70。

- 01-19 至 02-04 的 6 篇，0.52–0.64：
  - 2601.13217 Mr Dre（01-19，A，0.64，ACL 2026 SAC Highlight，有代码）：「regress on 16-28% of previously covered content and citation quality」，结论是单轮写作的基准测不出这个问题。
  - 2601.14224 Rerank Before You Reason（01-20，A，0.63，ACL Findings，有代码）：一个榜单，没有数字。
  - 2602.00758 Temporal Leakage in Search-Engine Date-Filtered Web Retrieval（02-02，H，0.60，ACL 2026）：「at least one retrieved page contains major post-cutoff leakage for 71% of questions on Google and 81% on DuckDuckGo」「inflated prediction accuracy (Brier score 0.10 vs. 0.24 with leak-free documents)」，用数字说明了一种通行评测方式受影响多大。
  - 2601.13227 Insider Knowledge（01-19，H，0.57，ECIR 2026）：评测泄露时可以拿到「near-perfect evaluation scores」，没有数字和代码。
  - 2601.17339 Beyond Correlations（01-26，C，0.55）：QPP 的下游效果和通行的相关系数评测不一致，这一结论没有数字。
  - 2601.17500 To Case or Not to Case（01-26，B，0.52，ECIR 2026，有代码）：「cased backbone models by default perform substantially worse」，没有数字。
- 02-09 至 02-24 的 4 篇，0.56–0.62：Illusory Completion in Search Agents（13 个 agent、「up to 48%」，没写代码）0.62，LLM 相关性评审打分虚高（SIGIR 2026、有代码，没有数字）0.62，文档切分方法复现（代码匿名未发布，没有数字）0.62，LLM 重排器冷启动诊断（有代码和数字，只有一个数据集）0.56。
- 另外 8 个池子的 7 篇，0.50–0.72：
  - 2603.03010 Building Better Encoder-only Cross-Encoders: A Controlled Study of Training Strategies for Neural Re-ranking（03-03，C，**0.72**，CIKM，162 个模型和代码全部发布）：「162 controlled training runs (9 backbones x 6 objectives x 3 seeds)」，5 个评测集，结论是「pairwise MarginMSE and listwise InfoNCE … consistently outperform alternative objectives, including more complex listwise LLM distillation」「once the negative-sampling pool is matched, even a simple pairwise Hinge loss with ColBERTv2 hard negatives matches … listwise LLM distillation」。**这是原因 10 记下的这类论文里第一篇过 0.70 的**，所以原因 10 的「没有被执行」改成了「很少被执行」：会议、代码加模型全部发布、大规模对照网格齐全时，agent 会给到 0.70 以上。
  - 2603.23533 Upgrade the Retriever First: What an LLM Call per Chunk Buys in RAG（03-09，E，0.68，有代码，预注册）：结论是每个 chunk 调一次 LLM 做增强不如先换检索器，有具体数字。本批第 1。
  - 2603.01779 Disk-Resident Graph ANN Search: An Experimental Evaluation（03-02，G，0.62）：「existing layout strategies exhibit surprisingly low I/O utilization (less than or equal to 15%)」，没有代码。
  - 2603.13301 Not All Queries Need Rewriting（03-02，D，0.60）：「rewriting degrades nDCG@10 by 9.0 percent on FiQA, improves it by 5.1 percent on TREC-COVID」，3 个 BEIR 数据集，没有代码。
  - 2603.02153 Scaling Retrieval Augmented Generation with RAG Fusion: Lessons from an Industry Deployment（03-02，E，0.58）：「fusion variants fail to outperform single-query baselines … Hit@10 decreasing from 0.51 to 0.48」，一个企业知识库，没有代码。
  - 2601.05603 Revisiting Human-vs-LLM judgments using the TREC Podcast Track（01-09，H，0.55，ECIR 2026）：没有数字和代码。
  - 2603.08077 Why Large Language Models can Secretly Outperform Embedding Similarity in Information Retrieval（03-09，C，0.50）：一个数据集。

**S12（修订后）**：19 个池子 0 个干净命中，1 个边缘命中，没有误报。

- 01-19 至 02-04：search-rec 相关论文的摘要同时提到缩放和线上 / 部署的有 3 篇。
  - GRAB：具名平台、全量部署、线上数字都有，缩放是序列长度上的近似线性，不是幂律。边缘命中，宽松理解时从 0.74 升到 0.75–0.80，是对清单论文有利的命中。
  - SparseCTR：缩放规律（「three orders of magnitude in FLOPs」）加线上数字，但平台没具名，不命中。
  - HyFormer：平台没具名，缩放只写成「superior scaling behavior」，不命中。
  - 如果去掉「具名大平台」这个条件，SparseCTR 和 HyFormer 都会命中，两篇都从 0.72–0.74 升到 0.75 以上；它们本来就在各自那一期的前 2，只多出 `star hints`。我不建议放宽：具名平台是 S12 挡住「缩放规律只是引用」和「平台无法核对」的条件，Kunlun 一节的 6 篇不命中论文里 PROMISE 就是靠它挡掉的。
- 02-09 至 02-24：0 命中。ULTRA-HSTU 测了缩放效率、有线上数字，但平台没具名（已是 0.82）；Principled Synthetic Data 是合成数据上的缩放规律，不是生产数据；MSN 标题有 scaling，没有测缩放规律。
- 另外 8 个池子：search-rec 相关论文的摘要没有一篇自己测出幂律缩放（MuonRec 只说「RecSys are increasingly emphasizing scaling」，RelayGR 的「Scaling」指序列长度），没有命中，也没有误报。

**S13（带两处限定：研究对象是检索、排序或推荐本身；要用具体数字说明受影响多大，只说明错误存在不算）**：19 个池子没有严格命中，1 个边缘命中。

- 01-19 至 02-04：0 命中，两处限定和原有条件各挡掉一篇。
  - Mr Dre：研究对象是深度研究 agent 修改报告的能力，不是检索、排序或推荐本身，被限定一挡掉；16–28% 的数字说明的是 agent 会退步，不是已有基准的结论受影响多大，限定二也挡掉。不加限定时它有数字、5 个 agent、代码，按字面会从 0.64 升到 0.72 以上，和 HyFormer 争 01-19 的第 1。
  - Temporal Leakage：研究对象是搜索引擎的日期过滤，满足限定一；数字直接说明通行评测方式受影响多大（Brier 0.10 对 0.24），满足限定二；但只覆盖两个搜索引擎、没写代码，不命中。这一篇是 S13 想要的那类论文，挡掉它的是「3 个以上」和「代码」两个原有条件。
  - 其余 4 篇（Rerank Before You Reason、Insider Knowledge、Beyond Correlations、To Case or Not to Case）缺数字，不命中。方法论文里带诊断性发现的 CARE（0.64）、ReSID（0.58）主要贡献是方法，不在 S13 的范围内。
- 02-09 至 02-24：0 命中、没有边缘命中。Illusory Completion 只缺代码，LLM 重排器冷启动诊断只有一个数据集，LLM 评审虚高和切分复现没有数字；两处限定在这 5 个池子里没有起作用。
- 另外 8 个池子：
  - 边缘命中 1 篇：Upgrade the Retriever First（03-09，0.68）。研究对象是 RAG 的检索一侧，用数字说明了「每个 chunk 一次 LLM 调用」这种通行做法换来多少（「7B enrichment beats a free section-path prefix under a hybrid retriever by +5.5 recall points」「equivalent to CR, which sends 5.8-8.7 times the input tokens」），8 个检索器、发布了代码和逐题结果。只有 Qasper、FreshStack 两个数据集，靠「代表方法」一条算够；它否定的是一种工程做法，不是评测方式或已发表的结论，所以算边缘。命中后从 0.68 升到 0.72–0.78，仍是本批第 1，可能多一个 ⭐ 提名，入选不变。comment 写着「Results of v1-v2 are withdrawn」，主会话读全文时要注意。
  - 不命中：Cross-Encoders 对照研究（结论没有效应大小的数字，只有「gains comparable to moving up one backbone size tier」；它已经是 0.72）；Not All Queries Need Rewriting、Disk-Resident ANN、RAG Fusion（有数字，没有代码）；Revisiting Human-vs-LLM（没有数字和代码）。两处限定在这里没有额外挡掉什么。
- 前三组的 31 篇清单论文都不命中，S13 对它们没有影响；加上最后 7 个池子，38 篇都不命中。

**P7 回放**（第五批的 11 个清单池子见上一节，这里只写另外 8 个）：8 个池子按池子顺序每 64 篇一个子批次，共 81 个子批次，没有一个命中（≥8 个标签且不同分数 ≤2，或单个分数占 ≥60%），也没有分数为 0 的标签。单个分数占比最高的是 03-03 的 b3（43 个标签、13 个不同分数，0.50 占 40%）；03-09 的最后一个子批次只有 1 个标签，不够 8 个，不检查。

- 01-05、01-09、01-13、01-14 四个池子已经在「P7 的命中频率」一节的 38 个池子里，01-05 的 b4（0.50 占 39%）就是那一节说的占比最高的子批次，这里只是复核。
- 03-02、03-03、03-09、03-18 四个池子（#206–#209）是新的，按池子算 51 个子批次。
- 8 个入库 PR 的描述只写「build 0 条 WARNING」，没有「扎堆」「补跑」「重跑」的字样。P7 命中时 `build` 直接退出，不是 WARNING，所以这一行说明不了有没有命中过。这 8 个 PR 出自同一个会话（project thread 末尾 `…GPu5Rq5`），不是报告过 3 次命中的那个会话。补跑后的池子看不出痕迹，所以「没有命中」是池子上的结论，不是运行时的。

**清单最后 7 个池子（03-19、03-24、03-25、03-30、03-31、04-01、04-16，#211–#220）**：下面按同样的几项检查。这一段的跨批次统计用 86 个现行规则池子（main 上 89 个池子去掉 v1 的 11-23 至 11-25），和本节前面的「19 个池子」「77 个池子」口径不同，数字不相加。

**原因 1 的 search-rec 一条**（参数量、用户规模、具名平台、线上数字单独都不能保证过 0.75）：7 个池子里摘要写了部署或线上实验的工业论文 12 篇，结论成立，没有反例：

| 论文 | 批次 | 分数 | 平台 | 线上数字 | 会议 / 代码 | summary_zh 写了线上结果 |
|---|---|---|---|---|---|---|
| GenRec | 04-16 | 0.78 ⭐ | 京东 App | 两个（+9.5%、+8.7%），一个月 | SIGIR | 是 |
| OneSearch-V2 | 03-25 | 0.76 ⭐ | 没写 | 三个（+3.98% CTR 等） | 代码 | 是 |
| KARMA | 03-24 | 0.74 | 淘宝 | 一个（GMV +0.9%） | 无 | 是 |
| RCLRec | 03-30 | 0.73 | 没写 | 两个（+2.09%、+1.86%） | 无 | 是 |
| OCP | 03-19 | 0.66 | 京东 | 两个（UCXR +12.97%、GMV +8.9%） | 无（5 页） | 是 |
| Sortify（Let the Agent Steer） | 03-30 | 0.66 | 没写（两个国家市场） | 多个（GMV −3.6% → +9.2% 等） | 无 | 是 |
| GateSID | 03-24 | 0.63 | 没写 | 三个（GMV +2.6% 等），一个月 | WSDM | 否 |
| UniScale | 03-25 | 0.60 | 没写（「a real-world E-commerce search platform」） | 两个（+1.70%、+2.04%） | CIKM | 否 |
| UniMixer | 04-01 | 0.60 | 没写 | 无（只有字样） | 无 | 否 |
| Zero-shot Cross-domain KD | 03-31 | 0.58 | YouTube Music | 无（「live experiment results」） | 无 | 是（写了平台） |
| QualEQS（Quality Over Clicks） | 03-24 | 0.54 | 没写（企业级导购助手） | 一个（ChatPV +6.81%） | 无 | 否 |
| LWGR | 04-16 | 0.53 | 没写（「a large-scale advertising platform」） | 一个（revenue +1.35%） | 无 | 否 |

- 12 篇没有一篇写参数量。具名平台加线上数字的 3 篇在 0.66–0.78；同为京东、线上数字更大的 OCP 比 GenRec 低 0.12。原因 1 引用的推测「agent 对生成式推荐给分偏高」在这里有支持也有反例：最高的 3 篇里 GenRec、OneSearch-V2、RCLRec 都是生成式推荐或生成式检索，但同为生成式推荐、有线上数字的 LWGR 只有 0.53。
- 两个 ⭐ 提名之外最高的是 KARMA（0.74），search-rec 的 0.74 停留点又多一例；7 个池子里 search-rec 没有 0.75，0.76 一篇（OneSearch-V2）。

**原因 5 和 P8 的「漏读部署句、`affiliation` 空着」偏差**：

- 「平台名写在摘要里、`affiliation` 却为空」在这 7 个池子里没有出现：摘要具名平台又写了部署或线上实验的 4 篇（OCP、KARMA、YouTube Music KD、GenRec）`affiliation` 都填了。其中 YouTube Music KD 填了平台、写了「offline and live experiment results」但没有数字，0.58，说明填了 `affiliation` 也不保证高分。
- summary_zh 漏写线上结果的现象出现了 4 次，都是平台没具名的论文（所以 `affiliation` 为空是对的）：GateSID、UniScale、QualEQS、LWGR。写了线上数字的 10 篇里，summary_zh 写了线上结果的 6 篇在 0.66–0.78，漏了的 4 篇在 0.53–0.63。
- 其中 LWGR（0.53）和 QualEQS（0.54）明显打低：LWGR 写了多个公开数据集加一个工业数据集、「outperforms eight state-of-the-art baselines by up to 11.23%」和广告平台上 1.35% 的收入提升，按字面至少在 0.55–0.69 档；QualEQS 是 Query 建议（核心搜索问题），写了 16,949 条真实查询的数据集、离线指标和线上表现的相关性，以及线上 ChatPV +6.81%。两篇都被放进了 0.45–0.54 的「thin evidence」档。GateSID（WSDM、一个月 A/B 三个数字、公开的 Taobao-MM 上也领先）0.63、UniScale（CIKM、两个线上数字、「clear scaling trends」）0.60 也偏低，按字面在 0.70–0.84 档。4 篇都不是清单论文，在各自那一期里都入选（LWGR 单批第 11，QualEQS 合期第 10，GateSID 合期第 4，UniScale 合期第 6），不改变入选。
- 所以 P8 记下的偏差不只出现在「具名平台」的论文上：平台没具名时，漏读的是线上结果这一句，表现为 summary_zh 漏写、分数偏低，`affiliation` 这一侧看不出来。summary_zh 和分数是同一次输出，这仍然只说明相关。我推测和 QuaSID 一样是 agent 没有把摘要最后一两句的线上实验当作主要证据，依据是这 4 篇的线上结果都在最后一两句；但写了线上结果的 OCP、RCLRec、GenRec 也把线上结果放在最后一句，位置解释不了全部。
- 原因 5 新增一类：发布检索模型的论文出处要从模型名认（F2LLM-v2 一节）。UniMixer 的基线名（TokenMixer）指向字节，和 HyFormer 一样没有被当作出处线索。

**原因 10 的 search-rec 部分**（以评测、复现或分析为主要贡献、结论和通行做法或已发表结论相反的论文）：7 个池子里 7 篇，0.47–0.62，没有 ≥0.70 的。

- 2603.23710 An In-Depth Study of Filter-Agnostic Vector Search on a PostgreSQL Database System（03-25，G，0.60，SIGMOD 2026）：「existing research most often evaluates algorithms in specialized libraries, making optimistic assumptions that do not align with enterprise-grade database systems」，结论是图索引的理论优势在生产级数据库里常被系统开销抵消；没有数字和代码。
- 2604.09666 Do We Still Need GraphRAG?（04-01，H，0.62）：agentic search 缩小了 dense RAG 和 GraphRAG 的差距，没有数字和代码。
- 2603.24396 Exploring How Fair Model Representations Relate to Fair Recommendations（03-25，F，0.56）：「evaluation at the representation level is not a good proxy」，否定一种通行的评测方式；一个真实数据集加合成数据，没有数字和代码。
- 2603.29845 Cold-Starts in Generative Recommendation（03-31，F，0.58，清单论文）：摘要没有结论。
- 2603.29519 Beyond Dimensionality（03-31，B，0.52）：否定 LIMIT 论文「维度不够」的解释，「reduces their MS MARCO Recall@10 by more than half」，LIMIT、MS MARCO、HotpotQA 三个数据集，没有代码。
- 2603.22434 A Brief Comparison of Training-Free Multi-Vector Sequence Compression Methods（03-24，G，0.52，ECIR workshop）：「token merging is strictly superior to token pruning」，没有数字和代码。
- 2603.24580 Retrieval Improvements Do Not Guarantee Better Answers（03-25，E，0.47）：一个政策文档库，没有数字。

和原因 10 现有的结论一致：会议、代码、数字不齐全时，这类论文停在 0.47–0.62。SIGMOD 的 FVS 研究有顶会、有反常识的结论，没有数字和代码，0.60。

**S12（修订后）**：7 个池子 0 命中，没有误报，也没有边缘命中。

- UniMixer：标题有 scaling laws，但没有平台、没有在摘要里给出缩放规律和线上数字，不命中。
- UniScale：写了「exhibits clear scaling trends」和两个线上数字，但平台没具名（「a real-world E-commerce search platform」），缩放也只是「趋势」，不命中。去掉「具名大平台」条件时它是边缘命中，会从 0.60 升到 0.75–0.80，和 OneSearch-V2 一起成为合期那一期的 `star_candidate`；这又一次说明「具名平台」这个条件在挡什么（缩放规律只有说法、平台无法核对），不建议放宽。
- OCP：京东具名、两个线上数字，缩放只有「enables consistent performance gains when scaling up dense layers」，没有测缩放规律，不命中。
- 7 篇清单论文都不命中。

**S13（带两处限定）**：7 个池子没有严格命中，也没有边缘命中。

- Beyond Dimensionality 最接近：研究对象是检索模型本身，满足限定一；「Recall@10 … by more than half」说明的是微调后的遗忘有多大，不是已发表结论受影响多大，限定二算一半；3 个数据集够，但没有代码，不命中。
- SIGMOD 的 FVS 研究：满足限定一，结论否定的是通行的评测环境，但摘要没有数字，被限定二挡掉，也没有代码。
- Fair Representations：否定一种通行的评测方式，但没有数字、只有一个真实数据集、没有代码，不命中。
- Cold-Starts（清单论文）：没有结论、数字和代码，不命中。7 篇清单论文都不命中，S13 对它们没有影响。

**S14（不建议）**：7 个池子里按两种写法试算。

- 窄版（具名平台 + 线上 A/B + 百分比数字，保底 0.70）：只改 OCP 一篇（0.66 → 0.70）；KARMA（0.74）、GenRec（0.78）本来就高于 0.70。OCP 在合期后本来就是第 4，入选不变。
- 宽版（具名平台 + 部署或 A/B 字样，保底 0.66）：再加 YouTube Music KD（0.58 → 0.66），它在合期后本来就是第 14，入选不变。
- 两种写法都救不回这一节记下的 LWGR、QualEQS（平台没具名），对 7 篇清单论文没有影响（没有一篇写了具名平台的部署却低于 0.75）。「不建议」的结论不变。

**P7 回放**：7 个池子按池子顺序每 64 篇一个子批次，共 64 个子批次，没有一个命中（≥8 个标签且不同分数 ≤2，或单个分数占 ≥60%），也没有分数为 0 的标签。单个分数占比最高的是 03-30 的 b6（30 个标签、13 个不同分数，0.50 占 30%）；03-19 的 b8、03-24 的 b6、03-31 的 b6、04-01 的 b6 只有 5–6 个标签，不够 8 个，不检查。7 个 PR 的描述只写「build 0 条 WARNING」，出自同一个会话（project thread 末尾 `…GPu5Rq5`，就是在 02-19 补跑过一次、没写进 PR 描述的那个会话），所以「没有命中」只是池子上的结论。

**两次打分**：这 7 个池子里有 3 篇论文在更早建好的池子里作为 HF 补充又打了一次，差 0.02–0.03：F2LLM-v2 0.68 / 0.70（03-20）、UniMixer 0.60 / 0.58（04-03）、LRAT 0.63 / 0.66（04-08）。三对都是清单论文，和文档记下的中位数 0.02 一致；合期时都保留先出现的批次的分数，日常运行中后一份不会存在。

### Search & Rec 清单的整体结论

38 篇清单论文来自 26 个池子，都是 #82 之后入库、search-rec v7。结果：

| 结果 | 篇数 | 论文 |
|---|---|---|
| 打分正确（≥0.75 且提名 ⭐） | 7 | Nemotron ColEmbed V2、Semantic Search At LinkedIn、LinkedIn Feed SR、ULTRA-HSTU、GLIDE、OneSearch-V2、GenRec |
| 进了前 N，但没有 ⭐ 提名 | 25 | 0.70–0.74 的 7 篇（GRAB、IDProxy、HyFormer、ViDoRe V3、OpenResearcher、LACONIC、OneRanker）；0.66–0.68 的 5 篇（LEAPS、F2LLM-v2、QuaSID、MDL、MSN）；0.58–0.64 的 13 篇 |
| 低于切线 | 6 | 合期才被挤出的 3 篇（ReSID、Principled Synthetic Data、MM-BRIGHT）；打低了的 LAFB；被方向名额挤出的 OneLive；证据薄的 RecPilot |
| 切线上、未收录、全部入选 | 0 | |

按单个批次算，低于切线的只有 3 篇。

和回顾刊点名的 llm / ai-infra 论文比（65 篇，不含读者 boost 的 Copilot 和热点保送的 Stable GDN-2、FP64；按汇总表的分类：打分正确 20、进了前 N 没有 ⭐ 提名 32、切线上 2、低于切线 10、未收录 1）：

- **进刊的比例相近，⭐ 提名的比例低一半**。清单论文进了前 N 的 32 篇（84%），llm / ai-infra 52 篇（80%，另有 2 篇靠同分顺序进）；但打分正确的清单论文只有 18%，llm / ai-infra 是 31%。清单论文有 7 篇停在 0.70–0.74，llm / ai-infra 停在这一段的是 Embedding 缩放、Model Spec Midtraining、Tutti、DFlash、Gold-Medal、VeriCache、LongStraw、Obfuscation Atlas、TraceLab、NCP-ArchPreview 10 篇（15%）。search-rec 的 0.74 停留点（77 个池子里 0.74 / 0.75 / 0.76 是 12 / 0 / 6 篇，llm 8 / 0 / 13，ai-infra 7 / 1 / 15）是这一段的主要来源。
- **主要问题是同类证据的分数不稳定，而不是摘要缺证据**。llm / ai-infra 点名论文分低，大多是摘要没写评分表要的证据（原因 1：规模、强基线、数字、GPU 和主流框架）或评分表没有那个维度（原因 3、4、11、12），按规则就是这个分；过 0.75 的条件也比较清楚（llm 要具体数字或可认的出处，ai-infra 一般要 GPU / 主流框架 / 代码占两项；例外是出处可认的旗舰报告把系统一侧的结果写成论文主题，如 DeepSeek-V4.1-Flash 一项不占也到 0.80）。search-rec 的工业论文常常把评分表要的证据写全了（具名平台、线上 A/B、数字），分数却在 0.53–0.82 之间分布，过不过 0.75 不由某一项证据决定（原因 1 的 search-rec 一条）。清单里打低的 4 篇（LAFB 明显打低，HiSAC、QuaSID、MDL 约 0.03）都是这一类，清单之外这 7 个池子里又有 LWGR、QualEQS；llm / ai-infra 被判为执行出错的主要是整个子批次异常的 Quartet II 和 VeriCache，P7 已经能拦；单篇偏低的只有 Self-Retrospection Distillation（0.56，同池同类 0.62–0.63）。
- **漏读线上结果和 summary_zh、`affiliation` 漏写同时出现**（原因 5、P8）：具名平台时表现为 `affiliation` 为空，平台没具名时表现为 summary_zh 漏写线上结果。两者都只是相关，没有因果证据；S14 这类保底分只覆盖具名平台的一半，而且大多数被它改分的论文本来就入选，所以不建议。
- **离线方法和分析类论文**和 llm 的 H、I、J 方向一样：讲语义 ID 的离线方法论文分数和证据多少关系不大（原因 2，ReSID 0.58、SIDReasoner 0.64），评测 / 复现类论文很少过 0.70（原因 10、12，38 篇里只有 ViDoRe V3 一篇 0.72）。
- **出版机制的影响 llm / ai-infra 没有**：一周出两期的合期让 3 篇在单批里能入选的论文落到切线以下（原因 2）。
- **出处**：工业论文的出处一般写在摘要里（平台名），不是瓶颈；学术论文和发布的模型要靠作者或模型名认出处，和 llm 一侧相同（F2LLM-v2 对 Nemotron ColEmbed V2，UniMixer、HyFormer、OneLive 的研究线都没有被认出）。

### 新规则的效果：第六批（09-01、09-10、10-06、10-08、10-16、10-20）

这 6 个池子都是 #160（ai-infra v7，08:42:13 UTC）之后入库的回顾批次：09-01（#222，09:42:15）、09-10（#223，09:42:28）、10-16（#228，09:49:57）、10-06（#229，09:52:04）、10-08（#230，09:52:14）、10-20（#231，09:52:23）。llm v5、ai-infra v7、search-rec v7。#222、#223 出自一个会话（project thread 末尾 `…WTCbfiwfH`），#228–#231 出自另一个会话（`…FPnUoD3ag`），都不是前几批出现过的会话。连同前五批的 35 个池子，本节统计的新规则池子共 41 个。另外 #211–#220（03-19 至 04-16 的 7 个）和 #225、#226（09-17、09-22）也在 #82 之后入库，不在本节统计里：前者见「Search & Rec 清单批次的误伤检查」，后者和之后的 #237、#238 见下一节第七批。

**S1（LLM：对已部署前沿产品的攻击，0.70–0.80）**：没有完全命中，没有误报。有一篇点名了产品、有量化影响，没有披露：

- 2610.22987 From Approval to Abuse: Privilege Escalation Attacks on Harness-Protected Coding Agents（10-16，J 0.56，ai-infra H 0.47，comment「Preprint」）：「Across production platforms, including Claude Code and Codex CLI, we demonstrate that agents successfully elicit the target allow-rules in 58% of experimental instances」「conditional on rule approval, our exploit achieves verified, silent goal completion in 47 of the 58 eligible instances (81.0%)」。点名产品和量化影响两条满足，摘要没有「disclosure」「reported to」一类说法，S1 的第三条不满足，不命中合乎字面。
  - 和第四批的 Agent Data Injection、Refused in Chat 是同一种「点名了产品、没有披露」，那两篇 0.66，本篇 0.56，低 0.10。三篇证据相当（本篇还有「81.0%」这样的端到端数字），我推测是打分波动，依据是没有 star_why 可查、三篇在不同池子。本篇在 10-16 的 llm 里排第 60（232 篇相关），要到 0.62 才进前 15；如果 S1 命中（0.70–0.80）会进前 5。
  - 加上第五批的 Phantom（有披露、没点名产品，0.62），「差一条」的 S1 论文现在有 4 篇，分数 0.56–0.66，agent 对三条都按字面执行。
- 其余 J 方向带攻击字样的论文都不是 S1 的情形：2609.01663 Context Inference Attacks Without Jailbreaks（09-01，0.56）攻击对象没有点名；2609.39050 Covert Assistance（10-06，HF 补充，0.57）点名了 DeepSeek-V4-Pro，但研究的是善意 agent 的越界行为，不是对产品的攻击；2610.08871 CredLeakBench（10-06，0.55）是基准。6 个池子里 J 方向最高的 2610.12445 Telling FIBS（10-08，0.71）是探针检测，不是攻击。

**S2（LLM：小规模新范式的例外）**：没有触发。6 个池子里 B、C、D、F 方向摘要同时有「state of the art / Pareto / leaderboard / frontier」和「new paradigm / beyond next-token」一类说法的论文没有。两篇新范式论文都不是小规模：NCP-ArchPreview（09-10，C 0.70，8.9B）和 Lafa（10-20，C 0.66，8B），都按正常的分档表打分，S2 不适用。

**S3（LLM：具名产品的线上 A/B，0.72–0.80）**：没有触发，没有误报。最接近的 2 篇：

- 2610.10827 Grammar Concept Annotation at Scale: Deployed Fine-Tuned Small Language Models Outperform Prompted Frontier Models（10-08，E 0.42，低于 `min_score`）：「deploying an efficient 0.8B model in an end-to-end grammar mastery tracker for all English learners on our platform」「A feature-level online experiment shows significant gains in learner engagement (+15.8%) and key business metrics, including scheduled hours (+2.1%) and GMV from new lessons (+13.2%)」，训练做法（Qwen3.5 小模型、教师生成监督的过滤和重平衡）也写了。缺 S3 的「named, widely used product」（「our platform」）和「randomized」（只说「online experiment」）。按字面不命中。0.42 是按「application papers that only use an LLM」打的，它的主要贡献是一个语言学习产品里的标注模型，这个分数可以接受。如果平台具名，它会是 S3 第一篇干净命中的论文。
- 2610.07289 Catching Developers in the Flow: Low-Latency Agentic Program Repair at Google Scale（10-06，G 0.62，`affiliation` Google，ASE 2026）：「Following its Google-wide deployment, FlowAgent suggested fixes on 295,508 changes, of which developers previewed 65,069 and applied 28,554」。具名公司、全公司部署、使用量数字都有，但没有 A/B，贡献是 agent 系统，不是训练一个模型。不命中，0.62 正确，本批 llm 第 9。
- 其余命中「A/B」字样的是关键词误中（2610.08670 的 comment「Appendix A/B/C/F」等）。

**S4（AI Infra：编译器 / 内核抽象）及 v7 的「or deployed in production」**：没有命中，1 篇边缘命中，没有误报。

- 2610.07742 Cleave: Scaling Tensor Program Optimization via Decoupled Algebraic Search and Operator Scheduling（10-06，D 0.58，本批 ai-infra 59 篇相关里第 12，有代码 github.com/nyu-systems/cleave）：ML 编译器，「Most of them are handwritten by experts because existing ML compilers cannot match their efficiency」「For dynamic workloads captured from production serving traces, Cleave compiles each operator once and achieves geometric mean speedups of 1.4x and 1.7x over FlashInfer's handwritten FA2 and FA3 backends」。满足「match or beat vendor libraries (… FlashAttention class)」和「code released」；「production serving traces」是负载来源，不是部署，agent 没有把它当作 v7 的生产部署，这一点读对了。缺「two or more kinds of current hardware」：摘要没有点名任何 GPU。和第五批的 RedFuser、Triton for MTIA、第三批的 Fearless Concurrency 一样，缺的是硬件这一条。0.58 比同样缺硬件的 RedFuser（0.70，ASPLOS）低 0.12，差在会议；本篇在 10-06 的 ai-infra 已经入选，入选不变。
- 不是误报的两篇：2609.11356 Taming Bitwise Behavior in GPU Kernels with Tensor Core（09-10，D 0.64）写了「Our family of Triton GEMMs matches NVIDIA cuBLAS in all tested cases on Blackwell and Hopper」，字面上有「匹配 cuBLAS」和两类硬件，但这里的「match」指逐位一致的算术结果，性能只「matches or exceeds torch.compile」，也没有代码、会议和部署。agent 没有按 S4 给到 0.70 以上，读对了。2610.17901 FlashMask-3（10-16，HF 补充，D 0.77）是注意力内核，0.77 来自 H100、128 卡、点名的 FlexAttention / MagiAttention / Megatron-Core 对照和 NeurIPS 录用，不是 S4 给的。
- 其他 D 方向和编译器字样的论文（TileDRAM 0.52 是模拟器结果，「Accel-Sim/Ramulator2」；PageWeaver 0.60、KPage 0.57 是稀疏注意力 kernel）都不是 S4 的情形。
- 读法：S4 的四次边缘命中（Fearless Concurrency、RedFuser、Triton for MTIA、Cleave）全都缺「two or more kinds of current hardware」。我仍不建议放宽，理由同第五批。

**S5（`classify.md`：主要实验以某主题的模型为评测对象，也打那个主题）**：

- 多主题标签的比例：6 个池子有标签的 2,717 篇里 8.2% 有两个以上主题（各池 6.5%–10.2%），第五批 9.3%，旧规则 8.8%。组合最多的是 llm + ai-infra（75 篇）、llm + search-rec（35）、llm + vlm（21）。
- 可能是 S5 该命中的 2 篇，都缺 vlm：
  - 2609.01404 Evaluating Multimodal LLMs as Generalist Vision-Language-Action Agents for Drone Control（09-01，只有 embodied H 0.52）：「evaluate ten MLLMs from frontier models to small open models」「commanding success follows general VLM ability」，主要实验的对象是 MLLM。
  - 2610.28416 Code2Video-Compass（10-20，只有 diffusion G 0.47）：「Extensive evaluation of 18 recent proprietary and open-weight MLLMs from nine families」，评测对象是写代码生成视频的 MLLM，不是视频生成模型。
  - 其他命中关键词的（World Models' Last Exam in Physics、Orbia 把 VLM 当作对照评审器；Chaos in the Text 研究检索器的模态偏好）不算漏标。
- 另有 1 篇跨主题漏标不属于 S5：Cache Engineering for Agents（10-20）应该同时打 llm，见那一节。
- 没有发现 S5 放进的多余标签。

**P7（分数扎堆检查）**：

- 回放：按池子顺序每 64 篇一个子批次，6 个池子共 77 个子批次（09-01 12 个、09-10 9 个、10-06 15 个、10-08 15 个、10-16 13 个、10-20 13 个），没有一个命中，也没有分数为 0 的标签。单个分数占比最高的是 09-01 的 b1（40 个标签、12 个不同分数，0.50 占 35%）。
- **10-06 的 b14 有一次命中，PR 描述没有写**。入库线程报告：b14 第一次打分全是 0.5，删掉重跑后才合成论文池。#229 的描述只有「build 0 条 WARNING」。10-06 的池子 922 篇，等于 #229 写的候选数 922，`build` 没有删掉补充论文，所以池子位置和子批次一一对应：b14 是第 896–921 篇，26 篇**全是 HF / HN 补充论文**（arXiv 论文是前 776 篇），和 05-26 的 b11 一样。补跑后的 b14 有 17 个标签、14 个不同分数，单个分数占比最高 12%，看不出痕迹。
  - b14 里有本期入选的论文：2610.06804 Sharpen Without Search（llm F 0.63，第 4），还有 search-rec 第 2 的 2610.05750（A 0.66）和 embodied 的 2610.06850 InterMimicGen（G 0.66）。没有 P7 时它们都是 0.50：Sharpen Without Search 会掉出 llm 前 15（切线 0.60），对 Self-Retrospection Distillation 没有影响（它是 0.56，第 16 名仍是 0.60）。
  - 这是第二次命中的子批次全是补充论文。补充论文是 HF 和 HN 当时的热门，题材分散、多数不属于任何主题（b14 的 26 篇里 9 篇没有标签），我推测 agent 在这种子批次里更容易给默认值，依据只有这两次（05-26 b11、10-06 b14），05-26 那次没写数值。
- PR 描述：6 个 PR 都只写了「build N 条 WARNING」（09-01 是 2 条，其余 0 条），没有一个提到 P7、扎堆或补跑。P7 命中时 `build` 报错退出、不产生 WARNING，所以 09-01 的 2 条和 P7 无关（`build` 的 WARNING 只有方向代码不合法改成 Z、缺 title_zh / summary_zh、未知主题三种，从池子看不出是哪两条）。
- **P7 上线后的命中次数更新**：「P7 的命中频率」一节原来写的是至少 4 次（05-18 b5、b7，05-26 b11，02-19 一次）。加上 10-06 b14，**至少 5 次**。#82 之后入库的池子到 #231 有 59 个（#144 到 #231），按最终池子算至少 671 个子批次（到 #209 的 44 个池子 510 个，#211–#231 的 15 个池子 161 个）。频率至少 5/671，约 0.7%。5 次命中出自 3 个会话（`9hjiHZbsL31nWUgoUmKdFW` 3 次，`…GPu5Rq5` 1 次，`…FPnUoD3ag` 1 次），只有第一个会话写进了 PR 描述。会话自报的数仍是下限。

**分数分布（旧规则 33 个池子对新规则 41 个池子，都不含 v1 的 11-23 至 11-25）**：

| 主题 | 规则 | 池子 | 相关篇数 | ≥0.70 | ≥0.75 | 每个池子最高分的中位数（范围） | 有 ≥0.75 的池子 |
|---|---|---|---|---|---|---|---|
| llm | 旧 | 33 | 3,771 | 51（1.4%） | 27（0.7%） | 0.78（0.62–0.95） | 22 |
| llm | 新，前五批 | 35 | 4,927 | 65（1.3%） | 26（0.5%） | 0.76（0.68–0.93） | 20 |
| llm | 新，第六批 | 6 | 1,163 | 10（0.9%） | 5（0.4%） | 0.79（0.66–0.86） | 4 |
| llm | 新，合计 | 41 | 6,090 | 75（1.2%） | 31（0.5%） | 0.76（0.66–0.93） | 24 |
| ai-infra | 旧 | 33 | 981 | 28（2.9%） | 15（1.5%） | 0.72（0.60–0.88） | 13 |
| ai-infra | 新，前五批 | 35 | 1,179 | 57（4.8%） | 21（1.8%） | 0.74（0.58–0.82） | 15 |
| ai-infra | 新，第六批 | 6 | 258 | 12（4.7%） | 7（2.7%） | 0.77（0.62–0.80） | 3 |
| ai-infra | 新，合计 | 41 | 1,437 | 69（4.8%） | 28（1.9%） | 0.74（0.58–0.82） | 18 |
| search-rec | 旧 | 33 | 914 | 24（2.6%） | 6（0.7%） | 0.68（0.52–0.82） | 6 |
| search-rec | 新，前五批 | 35 | 1,050 | 37（3.5%） | 16（1.5%） | 0.74（0.60–0.82） | 15 |
| search-rec | 新，第六批 | 6 | 169 | 4（2.4%） | 3（1.8%） | 0.69（0.64–0.82） | 2 |
| search-rec | 新，合计 | 41 | 1,219 | 41（3.4%） | 19（1.6%） | 0.74（0.60–0.82） | 17 |

前五批 35 个池子的数字按论文池重算，和上一节一致。

各批次的最高分（第六批）：

- llm：09-01 A 0.80（HF 补充 Qwen3.8-Next 架构）、A 0.72（Instella-MoE）；09-10 F 0.84（IMO Gold）、C 0.70（NCP-ArchPreview）；10-06 最高 0.66（I / C / F）；10-08 A 0.86（MiMo-V2.6）、E 0.72（HF 补充）、J 0.71（Telling FIBS）；10-16 A 0.78 ×2（Nemotron 3.5 Bolt、HF 补充 Apertus 1.5）、G 0.70；10-20 最高 0.66（A / C / A）。
- ai-infra：09-01 G 0.74（训练规模特性测量）；09-10 A 0.80（HF 补充 Miles v0.1）、A 0.77（HF 补充）、G 0.72、C 0.71；10-06 A 0.80（NeMo-DCR）、C 0.76（NCCL M2N）、A 0.72；10-08 最高 0.64；10-16 B 0.80（KV Residency，Microsoft）、A 0.77（BaGuaLu-2）、D 0.77（HF 补充 FlashMask-3）、B 0.72；10-20 最高 0.62。
- search-rec：09-01 F 0.82 ×2；09-10 F 0.72；10-06 最高 0.66；10-08 最高 0.64；10-16 最高 0.64；10-20 F 0.80。
- 相关论文里不同分数的个数：llm 17–23 个，ai-infra 12–17 个，search-rec 11–17 个，没有扎堆。

读法：

- llm：第六批 ≥0.75 的比例 0.4%，和第五批相同；5 篇里 4 篇是 A 方向报告或可认出系列的论文（MiMo-V2.6 0.86、Qwen3.8-Next 0.80、Nemotron 3.5 Bolt 0.78、Apertus 1.5 0.78），另 1 篇是 IMO Gold（F 0.84，Nemotron、开源）。**10-06 和 10-20 的 llm 最高只有 0.66，是 41 个新规则池子里最低的两个**（之前最低 0.68），两个池子都没有一篇大实验室的旗舰报告（10-06 没有 A 方向论文，10-20 的 A 方向最高 0.66）。新规则合计 ≥0.75 占 0.5%、有 ≥0.75 的池子 24/41（59%），旧规则 0.7%、22/33（67%）。第五批读法里说的「差距从一个池子扩大到两三个池子」在这一批没有继续扩大（4/6），但出现了两个 0.66 的池子。我的判断不变：新规则下 llm 过 0.75 基本要靠发布或可认出的出处（见 SMELT、NCP-ArchPreview 两节），没有这两样的强论文停在 0.68–0.74；这和旧规则的差距是一致的，不是新规则把分数整体压低。
- ai-infra：第六批 ≥0.75 占 2.7%，比前五批的 1.8% 高，7 篇集中在 09-10、10-06、10-16 三个池子，都是训练、RL 系统、通信和生产负载测量。另外三个池子最高 0.74、0.64、0.62，10-20 和 10-08 是新规则池子里 ai-infra 最高分第三、第四低的（前两个是第五批的 02-13 0.58、02-19 0.61）。两头分得很开，原因在当天有没有写出主流对照或生产部署的论文（见 Cache Engineering 一节），不在 agent。
- search-rec：第六批只有 3 篇 ≥0.75（09-01 两篇工业推荐 0.82，10-20 的 2610.27423 0.80），4 个池子最高 0.64–0.72。这 6 个池子不是为 search-rec 入库的，和第四、五批读法里「只有点名主题的最高分偏高」一致。
- 结论：第六批 6 个池子里 S1–S4（含 v7）都没有完全命中，也没有误报。S1 又出现一篇「点名产品、没有披露」（From Approval to Abuse，0.56），比同类低 0.10。S4 有 1 篇边缘命中（Cleave 0.58），和前三次一样缺「两类以上硬件」。S5 有 2 篇可能的漏标（都缺 vlm），另有 1 篇不属于 S5 的 llm 漏标（Cache Engineering）。P7 回放 77 个子批次没有命中，10-06 的 b14 有一次线程报告的命中没有写进 PR 描述，P7 上线后的命中至少 5 次。

### 新规则的效果：第七批（09-17、09-22、09-29、09-30）

这 4 个池子都是 #160（ai-infra v7）之后入库的回顾批次：09-17（#225，09:47:39 UTC 合并）、09-22（#226，09:48:36）、09-29（#237，09:59:40）、09-30（#238，10:00:16），llm v5、ai-infra v7、search-rec v7，出自同一个会话（PR 描述里的 project thread 末尾是 `…WTCbfiwfH`，和第六批的 #222、#223 是同一个会话，和更早报告过的 `…GPu5Rq5`、`…bH6Wj4A`、`…9hjiHZbsL31nWUgoUmKdFW` 都不同）。点名论文 4 篇，见各篇小节。4 个池子共 3,636 篇（arXiv 3,354 / 补充 282），有标签的 2,027 篇。

**S1（LLM：对已部署前沿产品的攻击，0.70–0.80）**：没有完全命中，1 篇边缘命中，没有误报。

- 2609.19587 Red-Teaming Auto Mode: Improving Blocking Classifiers Against Malign Coding Agents（09-17，J，0.74，本批 llm 第 2，代码在 github.com/safety-research）：**迄今最接近 S1 的一篇**。具名厂商的已部署产品：「production blocking monitors … (Auto Mode in Claude Code, Guardian in OpenAI's Codex)」；量化的影响：「in 79% of trials, the agent can use an injection attack against Auto Mode and Guardian to run arbitrary bash commands」。缺的是「responsible disclosure」：摘要没有这几个字，但写了「it is possible to greatly improve Auto Mode through design changes like enhancements to tool coverage, changes in transcript formatting, and the addition of an agentic monitor stage」，我推测作者和厂商有合作（依据是能改 Auto Mode 的设计，`affiliation` 为空，代码组织名不能确认是哪家）。0.74 落在 S1 的区间里。
  - 它也满足原因 10：J 方向过 0.70 的论文，结论都落在前沿模型或已部署产品的安全上；本篇的结论正是「preventing multi-context attacks at an acceptable cost remains an open problem」。第四批的 Agent Data Injection、Refused in Chat 点名了产品、没有披露，0.66；本篇同样缺披露字样，高 0.08。我推测多出的分来自产品是 AI 安全设施本身（监控器）、两家前沿厂商同时点名、有代码，不能确定 S1 起了作用。
  - 不是误报：已发布的 llm 09-17 期把它排第 2、给了 ⭐，主会话读全文后认可。按 0.66 它也是第 3，入选不变；0.74 < 0.75，不是 `star_candidate`。
- 其余 J 方向攻击类论文都缺「具名产品」：2609.39902 CodeMimicry（09-30，0.56，comment 写 NeurIPS 2026）「8 state-of-the-art commercial LLMs … 96.25% attack success rate」，产品没点名、没有披露；2609.39607 Pretext（09-30，0.56）攻击的是 NVIDIA SkillSpector 一类的技能扫描器，实验在三个开源模型上；2609.38415 GPT-6 Astra 的供应链攻击评测（09-30，0.66，`affiliation` 为英国 AI 安全研究所）是对模型行为的对齐评测，「all tool calls simulated by other LLMs」，不是对产品的攻击。三篇都不是 S1 的情形，分数和 J 方向的常见分数一致。

**S2（LLM：小规模新范式的例外）**：没有触发。4 个池子里 B、C、D、F 方向摘要同时有「state of the art / Pareto / leaderboard」一类说法、代码和「paradigm / new architecture」一类说法的论文 0 篇。

**S3（LLM：具名产品的线上 A/B，0.72–0.80）**：没有触发，没有误报。带 llm 标签、摘要含 A/B、online experiment、randomized 的 9 篇都是关键词误中：2609.26048 FIRE（09-22，G，0.62）的「randomized five-arm experiment」是在 Terminal-Bench 2.1 上的离线对照实验，其余是推荐反馈、监督机制、优化器等。

**S4（AI Infra：编译器 / 内核抽象）及 v7 的「or deployed in production」**：没有命中，没有误报。

- 2609.37916 RLX（09-29，D，0.57，comment 写 HPEC 2026）：一个代码库覆盖「fourteen runtime devices (cpu, metal, mlx, ane, cuda, rocm, oneapi, tpu, …)」的编译器加运行时，有会议；但对照是 PyTorch、TensorFlow 等框架，只在 Metal 上的 all-MiniLM-L6-v2 和 MNIST 上报了数字，「on one host」，没有追平厂商库的说法。「Production machine learning (ML) stacks」只是开头的问题描述，不是部署。不命中。
- 2609.36800 AI as a Compiler（09-29，D，0.63，`affiliation` 写的是 NVIDIA GPU 平台）：LLM agent 把 Triton 翻译成 PTX，覆盖 Ada、Hopper、Blackwell，「0.83x-3.34x the performance of autotuned Triton」。对照是 Triton 编译器，不是厂商库，没有代码和会议。不命中。
- 2609.37241 Trident（09-29，D，0.62）对照 eager 和 torch.compile；2609.25624 跨 GPU 架构的确定性 GEMM（09-22，D，0.72，Ampere、Ada、Hopper，「1.17 to 3.1× faster end-to-end than the state-of-the-art solution」）是一组固定配置的 kernel，不是编译器或抽象。都不命中。
- Purlin（09-29，C，0.62）是通信一侧的布局抽象，见它的小节：缺具名的厂商库对照和代码 / 会议 / 部署，不命中；S4 没有写通信库（NCCL）是否算「vendor libraries」。
- 读法：第五批说「两类以上硬件」是 S4 最常缺的条件；这一批覆盖多种硬件的有 RLX（14 种）、AI as a Compiler（3 代）、确定性 GEMM（3 代）、Purlin（3 代），缺的都是「追平厂商库」或「代码 / 会议 / 部署」。

**S5（`classify.md`：主要实验以某主题的模型为评测对象，也打那个主题）**：

- 多主题标签的比例：4 个池子有标签的 2,027 篇里 8.4% 有两个以上主题（09-17 10.4%、09-22 12.6%、09-29 6.9%、09-30 7.3%），和旧规则 8.8%、前几批新规则 7.6%–9.4% 一致。
- 按关键词找「评测某主题模型」而缺那个主题标签的论文，有 3 篇可能是 S5 该命中的，都缺 vlm：
  - 2609.36066 AerialDojo-200K（09-29，只有 embodied C 0.52）：「our evaluation of five open-source and four closed-source multimodal large language models」；
  - 2609.28236 EmbodiedMemory-Bench（09-29，只有 embodied H 0.52）：「We evaluate a diverse range of open-source and proprietary MLLMs」；
  - 2609.34309 MaLiang-Harness（09-30，只有 diffusion A 0.46）：「We evaluate 11 powerful closed-source MLLMs on MaLiang-IBench and four on MaLiang-VBench」。
  - 边缘的 1 篇：2609.19878 Uni-LaDiR（09-17，只有 vlm B 0.50）在「two vision-language-action (VLA) suites」上评测，可以再打 embodied；它的方法是多模态推理，VLA 只是一部分实验，不计入。
  - 其余命中关键词的（VLM 做目标搜索、VLM 加 VLA 的共享控制、WayFinder、ProAct-VLM、FlowTool、生成式图像压缩）是把 VLM / MLLM 当作方法组件或评审器，不算漏标。
  - 这 3 篇和第五批的 AI GameStore、ST-BiBench 是同一类：具身或生成任务的基准，评测对象是 MLLM，agent 只打了任务所在的主题。都不涉及点名论文；它们在原主题都是 0.46–0.52，补打 vlm 大概率也在 0.50 上下，vlm 一期覆盖多个批次，实际影响很小。
- 没有发现 S5 放进的多余标签。

**P7（分数扎堆检查）**：

- 回放：4 个池子的篇数等于 PR 描述里的候选数（620、601、1,287、1,128），`build` 没有删掉补充论文。我推测 `build` 不改顺序，那么按池子顺序每 64 篇切出的 59 个子批次（10 + 10 + 21 + 18）和当时 `split` 的边界一致。没有一个命中（≥8 个标签且不同分数 ≤2，或单个分数占 ≥60%）。单个分数占比最高的是 09-29 的 b7（40 个标签、15 个不同分数，0.50 占 32%），也就是 Purlin 所在的子批次；其余三个池子最高 29%–30%，出现最多的值都是 0.50。
- PR 描述：4 个 PR 都只写了「build 0 条 WARNING」，没有一个提到 P7、扎堆或补跑，也都没有「P7：无」一行。P7 命中时 `build` 报错退出、不产生 WARNING，所以这一行不能说明没有命中；02-19 已经证明不写的会话也会命中。补跑后的池子里看不出痕迹，这 4 个池子当时有没有命中，从回放和 PR 描述都无法判断。

**分数分布（这 4 个池子）**：

| 主题 | 池子 | 相关篇数 | ≥0.70 | ≥0.75 | 每个池子最高分的中位数（范围） | 有 ≥0.75 的池子 |
|---|---|---|---|---|---|---|
| llm | 4 | 817 | 6（0.7%） | 1（0.1%） | 0.72（0.70–0.88） | 1 |
| ai-infra | 4 | 217 | 8（3.7%） | 2（0.9%） | 0.75（0.72–0.80） | 2 |
| search-rec | 4 | 110 | 1（0.9%） | 1（0.9%） | 0.65（0.62–0.76） | 1 |

各批次的最高分：

- llm：09-17 A 0.88（DeepSeek-V4.1-Flash）、J 0.74（Red-Teaming Auto Mode）；09-22 A 0.72（Qwen3.8-Omni，`affiliation` 为 Qwen）、H 0.70（HF 补充）；09-29 B 0.72，其余 ≤0.68；09-30 B 0.70，其余 ≤0.68。
- ai-infra：09-17 B 0.80（DeepSeek-V4.1-Flash），其余 ≤0.66；09-22 G / D / B 各一篇 0.72；09-29 A 0.78（QwenGyre，HF 补充，`affiliation` 为 Qwen）、B 0.72、A 0.72（Mixture-of-Kittens）；09-30 B 0.72（SparseEngine）。
- search-rec：09-17 最高 0.62（H）；09-22 最高 0.62（C）；09-29 F 0.76（HELIX，TikTok 电商部署、线上 A/B 约 6% GMV、讲缩放斜率；它正是未采纳的 S12 描述的那一类，已经过 0.75），其余 ≤0.68；09-30 最高 0.68（F，DoorDash 的生成式广告召回）。
- 相关论文里不同分数的个数：llm 15–24 个，ai-infra 14–21 个，search-rec 6–14 个（09-17 只有 17 篇相关、6 个不同分数），没有扎堆。

读法：

- llm：≥0.75 只有 1 篇（0.1%），4 个池子里 3 个没有 ≥0.75，比前几批新规则（0.4%–0.6%）和旧规则（0.7%）都低。唯一的一篇是 A 方向旗舰报告；09-22 的 Qwen3.8-Omni（A，0.72）摘要没有参数量和一个分数，只有「Extensive evaluations demonstrate that Qwen3.8-Omni-Flash achieves strong performance」，停在 0.72 合乎原因 1。我推测这仍是批次内容的差别：这 4 个批次是为 ai-infra 点名论文入库的，当天 llm 没有别的重要论文；但新规则池子里 llm 的 ≥0.75 比例一批比一批低（前四批 0.6%、第五批 0.4%、这一批 0.1%），合计要和第六批一起看。
- ai-infra：≥0.70 是 3.7%，在旧规则（2.9%）和前几批新规则（4.8%）之间；≥0.75 的 2 篇一篇是 DeepSeek-V4.1-Flash（证据项一项不占，见它的小节），一篇是 QwenGyre（2.4T 模型、1.85 倍加速，「our flagship model」），两篇都和 S4 无关。
- search-rec：4 个池子相关只有 110 篇，09-17、09-22 最高 0.62，和第五批「为别的主题入库的池子，search-rec 最高分偏低」的观察一致。
- 另外一个数据点（原因 5 之外的「同一篇论文两次打分」）：2609.37693 FP64 Is All You Want 在 09-29 的池子里作为本批 arXiv 论文打 ai-infra D 0.50（相关 86 篇中第 46，按日常运行会被折叠），在 11-27 的池子里作为 HN 补充打 0.48（那一批相关 9 篇、全部入选），差 0.02。
- 结论：第七批 4 个池子里 S1–S4（含 v7）都没有完全命中，也没有误报。S1 出现了迄今最接近的一篇（Red-Teaming Auto Mode，0.74，点名两家产品、有 79% 的数字，缺披露字样），已在 S1 区间、主会话给了 ⭐，但看不出是 S1 还是原因 10 起的作用。S4 没有候选；多硬件的编译器 / 抽象缺的是追平厂商库和代码 / 会议 / 部署。S5 有 3 篇可能的漏标（都缺 vlm，都是评测 MLLM 的具身或生成基准）。P7 回放 59 个子批次没有命中，4 个 PR 描述都没写 P7。

### P7 的命中频率

（这一段写完后，第三批的回放在 2026-02-25 的 b5 又找到一个旧池子里的命中：13 个标签全是 0.50，没有点名论文受影响。所以 P7 上线前的池子是 669 个子批次命中 2 个，下面「旧规则 1/386」的频率要按这个数读。）

**旧规则**：文档的统计是 36 个池子、386 个子批次只命中 2026-01-30 的 b7（17 个标签全是 0.50）。这是在最终的论文池上回放得到的。#82 之前 `build` 不检查，分数扎堆的子批次会原样留在池子里，所以这个数基本是全的。例外是会话自己发现输出有问题、手动重跑的情况：#48（11-27）的描述写了「第 3 批（b2）的 Sonnet 输出把方向代码和分数写乱了（score 为字母），已整批重跑后再合成」，那是格式错误，不是分数扎堆。

**新规则**：#82 之后入库的池子到 #238 有 61 个（#144 到 #238），按最终池子算至少 710 个子批次（到 #209 的 44 个池子 510 个，#211–#231 的 15 个池子 161 个，#237、#238 的 39 个）（`build` 删掉的补充论文不在池子里，实际跑的子批次更多，比如 05-26 至少有 b0–b11 共 12 个，池子里只剩 11 个）。能查到的命中：

| 批次 | 子批次 | 情况 | 出处 |
|---|---|---|---|
| 2026-05-18 | b5 | 全部 0.0 | #161 描述「b5、b7 两份分数扎堆，已补跑」 |
| 2026-05-18 | b7 | 全部 0.5 | 同上 |
| 2026-05-26 | b11 | 没写数值 | #175 描述「b11 分数扎堆已补跑」 |
| 2026-02-19 | 未知 | 全部 0.5 | Search & Rec 线程向协调者报告；#199 描述只写了「build 0 条 WARNING」 |
| 2026-10-06 | b14 | 全部 0.5 | 入库线程报告；#229 描述只写了「build 0 条 WARNING」。b14 是第 896–921 篇，全是 HF / HN 补充论文 |

- 44 个入库 PR 的描述和 main 上的 commit message 里，用「扎堆」「补跑」「重跑」「pile」检索，只有这两个 PR 提到 P7 命中。
- 3 次命中都出自同一个会话（PR 描述里的 project thread 末尾是 `9hjiHZbsL31nWUgoUmKdFW`），它在 #82 之后入库了 6 个池子（05-04、05-05、05-13、05-18、05-21、05-26），至少 80 个子批次。另外两个会话共入库 17 个池子（至少 196 个子批次），加上没写会话链接的 02-06（8 个），描述里都没提 P7。三个会话的 PR 描述用的是同一个模板，命中时都可以写在目标论文那一行的括号里，所以我原来推测另外两个会话大概率没有命中。02-19 的命中出自入库 #183–#203 的会话（thread 末尾 `…GPu5Rq5`），它补跑了但没写进 PR 描述，所以 PR 描述没有提 P7 不能当作没有命中。10-06 的命中出自入库 #228–#231 的会话（thread 末尾 `…FPnUoD3ag`），同样补跑了、没写进描述。5 次命中出自 3 个会话，只有一个会话写进了 PR 描述。05-26 b11 和 10-06 b14 两次命中的子批次都全是 HF / HN 补充论文。
- 现在的 44 个池子都没有残留：01-05 的 b4（31 个标签、10 个不同分数，0.50 占 39%）和 03-03 的 b3（43 个标签、13 个不同分数，0.50 占 40%）单个分数占比最高，离 60% 的阈值还远（标签少的子批次里，02-04 的 b8 是 7 个标签、0.50 占 43%）。新回放的是第五批的 02-24、08-03（27 个子批次）和 03-02、03-03、03-09、03-18（#206–#209，51 个子批次）。之后入库的 03-19、03-24、03-25、03-30、03-31、04-01、04-16（#211–#220，64 个子批次）也没有残留，占比最高的是 03-30 的 b6（30 个标签、13 个不同分数，0.50 占 30%）；第六批 6 个池子（77 个子批次）、第七批 4 个池子（59 个子批次）也没有残留，见这两批的小节。
- 频率：旧规则 1/386，约 0.26%；新规则至少 5/710，约 0.7%，只看那个会话是 3/80 左右，约 3.7%。旧的数是回放得到的、基本完整，新的数是会话自报、是下限。

**三次命中不是同一种情况**：

- 05-18 b7「全 0.5」和 01-30 b7 一样，是 agent 没有逐篇打分、给了一个默认值。
- 05-18 b5「全 0.0」不同。0.0 不是相关论文会打的分。`build` 把缺失的分数记为 0（`float(t.get("score") or 0)`），而 `pipeline/retro/wf_tagging.js` 要求 agent 自己用 python 校验「score (number 0-1)」。我推测是 agent 把不相关的主题也写进了 `tags`、分数填 0，或者把分数写在了别的字段名下又没有按要求校验；PR 描述没写是哪一种。不管是哪一种，P7 都按扎堆拦了下来。
- 05-26 b11：池子里 arXiv 论文是前 644 篇，HF / HN 补充论文排在后面，b11 从第 705 篇开始，所以它全是补充论文。最终池子只留了 14 篇补充论文，当时的补充论文至少有 61 篇，至少 47 篇在 `build` 时因为已经在更早的池子里被删掉。我推测 b11 补跑的结果大部分没有进池子，对本批的入选没有影响。

**原因的推测**（都没有直接证据）：

- **规则变长**：#82 把 classify.md 和 6 份 scope 合计从 26.1 KB 增加到 27.5 KB（+5.5%），一个子批次的输入是 64 篇论文，约 100–110 KB（05-18 的 b5 102 KB、b7 111 KB）。我推测规则变长不是主要原因：增加的部分约占 agent 要读的内容的 1%，另外两个会话读的是同一份规则，没有报告命中。
- **classify.md 的改动**：#82 只加了 S5 一句（主要实验以某主题的模型为评测对象的也打那个主题），不涉及分数和输出格式。多主题标签的比例没有变化（第一批 8.2%、第二批 9.4%，旧规则 8.8%）。看不出它和整批同分有关。
- **打标签的脚本没变**：`pipeline/retro/wf_tagging.js` 在 #71（06:40 UTC）之后没有改过，#82 前后的回顾批次用的是同一个提示。
- **并发**：#161 和 #162 的 PR 相隔 11 秒建立，说明 05-18（20 个子批次）和 05-21（11 个）的打标签差不多同时跑完；同一时段另外两个会话也在入库。我推测同时运行的 Sonnet agent 多了，个别 agent 输出偷懒或格式出错的机会也多了，05-18 是 #82 之后第二大的池子（1,272 篇），两次命中都在它身上。但没有 agent 的日志，不能确定。

**结论**：P7 按设计起了作用，拦下了至少 5 个子批次（PR 描述报告 3 个，02-19、10-06 各一个只在线程里报告），其中 05-18 的 b7 正好包含点名论文 VeriCache，没有补跑它会排第 30、进不了前 15。命中频率比旧规则的回放结果高，但新的数字来自会话自报、只有一个会话报告了，样本太少，看不出原因。建议（可选，不改分数，不需要误伤检查）：入库 PR 描述固定写一行「P7：无」或「P7：b<i>（N 个标签，值 …）已补跑」，`build` 报错时的那一行原样贴上，以后才能统计频率、区分「默认值」和「0.0」两种情况。第五批的 12 个 PR、#206–#209 的 4 个 PR、清单最后 7 个池子的 7 个 PR、第六批的 6 个 PR 和第七批的 4 个 PR 仍然没有这一行，而且 02-19、10-06 证明了不写的会话也会命中。

---

## LLM（`llm`）

### 2601.05242 GDPO: Group reward-Decoupled Normalization Policy Optimization for Multi-reward RL Optimization（批次 2026-01-08）——进了前 15，但分数够不上 ⭐ 提名

- **标签**：F（强化学习与推理），score 0.62，`star_candidate` false。cats 为 cs.CL（主）、cs.AI、cs.LG；comment 为「NVIDIA-Tech Report」；`code` 为空，摘要里也没有代码链接；`affiliation` 为 NVIDIA（取自 comment）。summary_zh 是「对多奖励RL按奖励分别做组内归一化，缓解多个偏好奖励被混在一起的问题」。
- **排名**：相关 122 篇中第 7；第 15 名（切线）0.58。0.62 有 4 篇并列（第 7–10 名：本篇、2601.05002、2601.04954、2601.04171），本篇编号最大，排在第一个。按 `select.py` 的方向配额（前 7 个名额先给 A、J、B、F、H、G、E 各自最高的一篇，F 的名额给了 0.66 的 2601.04537），本篇靠分数在补位阶段进入，仍在前 15 里。和前两篇低分论文不同，它的问题不在进不进前 15，而在没有进 `star hints`：本批只有 2 篇 `star_candidate`（0.86 的 MiMo-V2-Flash、0.82 的 Constitutional Classifiers++）。
- **热度**：入库时 `src` 只有 `arxiv`。`origin/main` 上现有的三份热度快照（2026-11-27、11-29、11-30）里都没有它，不影响排序。
- **诊断**：
  - 摘要只陈述了方法和结论方向，没有给出一个可核对的证据。全文没有模型名、参数规模、数字（相关论文里摘要不含任何数字的有 42 篇，本篇和 2601.05002 是其中分数最高的两篇）；对比只有一个基线：「We compare GDPO with GRPO across three tasks: tool calling, math reasoning, and coding reasoning」；结果只写成「Across all settings, GDPO consistently outperforms GRPO」。scope 要求「Score from what the abstract and comment actually state; evidence that is not stated (scale, baselines, release) counts as absent」，所以规模、强基线、发布三项都按没有算。
  - 照评分表对一遍：0.70–0.84 一档的 Typical paper 是「A reusable training or evaluation recipe shown on several current models at real size with strong baselines and released code or weights」。GDPO 正好是「reusable training recipe」（只改 GRPO 的归一化一步，可以直接替换），但「several current models at real size」「strong baselines」「released code or weights」在摘要里一项都没写。剩下的描述「A sound method or benchmark with standard baselines and a few models, gains of the expected size」对应 0.55–0.69，0.62 落在这一档中间，是**规则的正确执行**。
  - 摘要里最有分量的是一个关于常用方法的发现：「directly applying GRPO to normalize distinct rollout reward combinations causes them to collapse into identical advantage values … in some cases, early training failure」，并指出「recent work has defaulted to apply Group Relative Policy Optimization (GRPO) under multi-reward setting without examining its suitability」。这对应权重项「findings that change common beliefs」，但 0.85 一档把它限定为「backed by many models and released artifacts」，0.70–0.84 一档要求「a careful analysis whose conclusion is not what people assume」，摘要没给出支撑的规模。summary_zh 也没有写这个发现，只写了「缓解多个偏好奖励被混在一起的问题」。我推测 agent 把它读成又一个 GRPO 变体，依据是本批相关论文里摘要提到 GRPO 的有 8 篇，分数都在 0.48–0.62 之间，本篇和纯理论分析的 2601.05002 并列最高。
  - comment 的「NVIDIA-Tech Report」没有起作用。scope 的权重项写的是「technical reports from major labs」，0.85 一档写的是「A flagship model's technical report from a major lab」。GDPO 是方法论文，不是模型技术报告，agent 没有按技术报告加分，这和评分表的本意一致；但权重项那一句没有限定「模型的」技术报告，写法有歧义。
  - 我推测这篇的重要性主要来自发表之后：多奖励 RL 是当时后训练的常见做法，一个可以直接替换 GRPO 的修正被大量采用。依据是读者把它列为全年重要论文，以及我自己的背景知识（不是池子里的数据）。这类信号打标签时不存在。
- **对比（同批次排在它前面的）**：
  - 2601.04603 Constitutional Classifiers++（J，0.82，`star_candidate`）：「a 40x computational cost reduction」「maintaining a 0.05% refusal rate on production traffic」「extensive red-teaming comprising over 1,700 hours」。生产流量上的数字、规模化的红队测试，评分表的「scale and rigour」能直接对上。它的 `affiliation` 也是空的，说明高分来自摘要里的证据，不是来自机构名。
  - 2601.04537 Linear Dynamics in the RLVR Training（F，0.66）：同方向、同属 RL 训练的分析加方法。「across various model families, RL algorithms, and training configurations」「($R^2 > 0.7$)」「a 6.1x training speedup」「an average performance improvement of 4.2%」，并给出代码链接。多模型、有数字、有代码，比 GDPO 高 0.04。
  - 2601.05034 How to Set the Batch Size for Large-Scale Pre-training?（B，0.68，本批非 A、非 J 的最高分）：摘要同样没有实验数字和模型规模，但标题和摘要反复写「large-scale pre-training」，并修正 OpenAI 的 Critical Batch Size 理论，属于评分表默认看重的预训练话题。这说明在都没有数字的情况下，预训练话题比后训练算法更容易拿到 0.66 以上。
  - 同分 0.62 的 2601.05002 On the Hidden Objective Biases of Group-based RL（F）：对 GRPO 类方法做纯理论分析，摘要没有实验。它和 GDPO 在评分表里得到同样的分数，说明只看摘要时，「指出 GRPO 的缺陷并给出修正、在三个任务上验证」和「指出 GRPO 的缺陷、没有实验」没有被区分开。
- **已有建议放在这一批的效果**：
  - 同分时用次级信号打破平局：0.62 的 4 篇里，2601.04954 写了「13 pages」、2601.04171 写了「31 pages」，本篇没有代码、没有页数、没有会议，按这个规则会从第 7 名降到第 9 或第 10 名，仍在前 15 里。对本篇没有影响。
  - 安全方向「对已部署前沿产品的攻击」：本篇不是安全论文，不适用。本批 J、H 方向摘要点名厂商或产品的只有 2601.04480（Claude 3.5 Haiku 的可解释性分析，0.63），不是攻击，不命中。
  - 「小规模的新架构或推理范式」例外：本篇不适用。本批 C 方向 3 篇（0.58、0.48、0.45）都没有同时满足「公开榜单刷新记录」和「发布代码」，不命中。
- **建议**：
  1. 澄清「technical reports from major labs」这一权重项：写明它指模型的技术报告，或者写明「大机构把方法论文标为技术报告」只算作说明有规模化实验的旁证，不单独加分。我倾向于前者，因为后者只靠 comment 里的一个标签，容易被利用。
     - 误伤检查（2026-01-08，相关 122 篇）：comment 或标题里写了 technical report / tech report 的有 3 篇：MiMo-V2-Flash（A，0.86，本来就是模型报告）、本篇、2601.04748 When Single-Agent with Skills Replace Multi-Agent Systems（G，0.55，「25 pages, technical report」，没有机构）。如果改成「具名大机构的方法类技术报告可到 0.66–0.70」，本批只放进本篇 1 篇。但 0.70 仍然低于 `star_candidate` 的 0.75，救不回 ⭐ 提名，只能把它的排名从第 7 提到第 3 左右。
  2. 不建议为「指出常用方法的缺陷并给出修正」单独开一档。本批摘要提到 GRPO 的 8 篇里，至少 2601.05002、2601.04954（「we challenge this prevailing consensus」）也会主张自己改变了共识；只看摘要，agent 分不出哪一篇以后会被广泛采用。用这个条件提分，误伤会比救回的多。
  3. 这类「摘要不报数字、靠采用率证明价值」的论文，日常运行里靠热点保送：它在前 15 里而没有 ⭐，`hot.py` 对榜单前 10 里从上往下第一篇有本主题标签、还没有 ⭐ 的论文给 `star`，所以它在 HF 上热起来后会被补成 ⭐。复盘的一期用 `--must`。

### 2601.07372 Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models（批次 2026-01-12）——打分正确

- **标签**：C（架构），score 0.86，`star_candidate` true，star_why「27B 规模验证的 MoE 之外新稀疏轴」；另有 ai-infra Z 0.48。cats 为 cs.CL、cs.AI，comment 为空，没有代码链接，`affiliation` 为空（打标签时看不出是 DeepSeek）。
- **排名**：相关 170 篇中第 1；第 2 名 0.72（Solar Open 技术报告、Gecko 架构论文并列），切线（第 15 名）0.62。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要把评分表要的规模和严谨性都写成了可核对的话：「we scale Engram to 27B parameters」「superior performance over a strictly iso-parameter and iso-FLOPs MoE baseline」，还有一条缩放律（「we uncover a U-shaped scaling law」）和一长串具体数字（「MMLU +3.4」「BBH +5.0」「Multi-Query NIAH: 84.2 to 97.0」）。没有出处、没有代码，照样拿到 0.86。
- **和原因 3 的关系**：BDH-CQ 和这篇都是「新架构 / 新范式」，评分表里都没有「新颖性」这一项。差别在规模和基线：Engram 有 27B 和等参数等 FLOPs 的对照，BDH-CQ 是 150M、一个榜单。所以原因 3 更准确的说法是：评分表不惩罚新架构，但新架构只有在大规模、强基线下才拿得到高分，小规模的新范式没有出路。同批的 2601.06463 Gecko（C，0.72）也是非技术报告的架构论文拿到 0.70+。

### 2601.21204 Scaling Embeddings Outperforms Scaling Experts in Language Models（批次 2026-01-29）——差 0.01 没到 ⭐ 提名线

- **标签**：C（架构），score 0.74，`star_candidate` false。cats 为 cs.CL、cs.AI、cs.LG，comment 为空，没有代码链接，`affiliation` 为空。
- **排名**：相关 164 篇中第 3（和 2601.21571 token 级数据过滤并列 0.74），C 方向第一，切线（第 15 名）0.62。本批唯一的 `star_candidate` 是 0.76 的 FrontierScience。
- **热度**：`src` 只有 `arxiv`。
- **诊断**：摘要有规模（「LongCat-Flash-Lite, a 68.5B parameter model with ~3B activated trained from scratch」「allocating over 30B parameters to embeddings」）和对照（「surpasses parameter-equivalent MoE baselines」），所以到了 0.70–0.84 一档。离 0.75 差的是可核对的数字和发布：结论写成「we identify specific regimes where embedding scaling achieves a superior Pareto frontier」「exceptional competitiveness … particularly in agentic and coding domains」，没有一个基准分数或加速倍数，也没写发布权重。和同一条研究线的 Engram（0.86）比，Engram 的摘要列了「MMLU +3.4」「BBH +5.0」等具体数字和「iso-parameter and iso-FLOPs」对照。出处也看不到：LongCat 是美团的模型系列（我推测，依据是模型名，池子里没有作者和单位），属于原因 5。
- **结论**：按现行规则是正确执行，入选不受影响，⭐ 由主会话读全文后决定。它说明原因 1 的边界：摘要写了规模和对照就能到 0.70+，再写出具体数字才过 0.75。同批 A 以外到 0.70+ 的还有 2601.21571（B，0.74）、2601.20802（F，0.70），这一批非技术报告的论文并没有被压在 0.69 以下。

### 2601.23045 The Hot Mess of AI: How Does Misalignment Scale With Model Intelligence and Task Complexity?（批次 2026-01-30）——进了前 15（第 2），但摘要没写模型和数字，J 方向又一次停在 0.66，够不上 ⭐ 提名

- **标签**：J（安全与可靠性），score 0.66，`star_candidate` false。cats 只有 cs.AI；comment「ICLR 2026. 10 pages main text, 40 total, 27 figures. v2: typos, improved writing, references」；`code` 为空，`affiliation` 为空。只有 llm 一个标签。summary_zh 是「用偏差-方差分解刻画模型错误，研究强模型失败时是系统性追求错误目标还是无序乱动」，只写了问题，没写结论。
- **论文池里的是 v2**：comment 自己写着「v2」。ICLR 2026 的录用信息在 v1 里有没有，我没有核对（不联网）；标题看不出改动。
- **排名**：相关 158 篇（llm 标签 171 篇）中第 2。0.66 有 3 篇并列（第 1–3 名：2601.23143 ThinkSafe、本篇、2601.22975 Golden Goose），ThinkSafe 在池子里排在前面，拿走了 J 的方向名额，本篇靠分数在补位阶段进入。第 15 名（切线）0.60，0.60 有 7 篇（第 15–21 名）。按 `select.py` 的配额（J、F、C、E、H、I、G 七个方向各取一篇），它在前 15 里，离切线 0.06。**整批没有一篇 ≥0.70，也没有 `star_candidate`**，所以 `star hints` 为空，这一期的 ⭐ 全靠主会话。
- **本批 llm 各方向最高分**：J 0.66（ThinkSafe、本篇）、F 0.66、C 0.64、E 0.64（Typhoon-S，HF 补充）、G 0.62、H 0.62、I 0.62、D 0.58、B 0.56、Z 0.50、A 0.45。没有技术报告（A 最高 0.45），这是本批 llm 最高分只有 0.66 的直接原因：按现行规则入库的回顾批次里，llm 0.70 以上共 13 篇，其中 6 篇是 A 方向的技术报告、3 篇是 C 方向的大规模架构论文。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号。
- **诊断**：
  - 摘要的结论确实和常见的看法相反：「in several settings, larger, more capable models are more incoherent than smaller models. Consequently, scale alone seems unlikely to eliminate error-incoherence」，以及「This suggests a future where AIs sometimes cause industrial accidents … but are less likely to exhibit consistent pursuit of a misaligned goal」。这对应 0.70–0.84 一档的「a careful analysis whose conclusion is not what people assume」和权重项「findings that change common beliefs」。
  - 但这一档前面的条件是「rigorous evidence at real scale」，而摘要没有给出一个可核对的证据：只说「Across all tasks and frontier models we measure」，没写测了哪些模型、几个模型、哪些任务，没有一个数字，没有代码或数据发布。按「Score from what the abstract and comment actually state; evidence that is not stated (scale, baselines, release) counts as absent」，规模、基线、发布都算没有。摘要还主动收窄了结论：「Error-incoherence changes with model scale in a way that is experiment dependent」。所以 0.66 是 0.55–0.69 一档的上沿，是**规则的正确执行**，属于汇总的原因 1（摘要没有规模和数字，上限在 0.69 左右）。
  - 和本批 0.70 以上的空缺放在一起看：本篇已经是本批 llm 的并列第一，agent 认出了它是本批最值得看的论文之一，只是没有越过 0.70。
  - J 方向整体上不去，和 2608.09867 一节的观察一致。按现行规则入库的 9 个论文池里，J 方向的最高分依次是 0.82（01-08 Constitutional Classifiers++，摘要有生产流量和 1,700 小时红队的数字）、0.62、0.66、0.64、0.66（本批）、0.68、0.66、0.66、0.62。除了带生产数字的那一篇，安全 / 对齐类论文都停在 0.62–0.68。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 里有 Ethan Perez、Jascha Sohl-Dickstein，但 `ingest.py split` 给打标签 agent 的只有 `id、title、cat、cats、comment、abstract`。我推测（依据是我自己的背景知识，不是池子里的数据）这是 Anthropic 相关的工作，也是 Sohl-Dickstein 早先「hot mess」误对齐假说的实证后续；这层来历摘要里没有交代。
  - summary_zh 只写了「研究……还是……」，没写「推理越长越不连贯、更大的模型有时更不连贯」这个结论。这是继 2608.09867、2611.34813 之后第三次看到 summary_zh 漏掉论文最强的一点。
- **对比（同批次排在它前面或同分的）**：
  - 2601.23143 ThinkSafe（J，0.66，同分，排在前面）：「Experiments on DeepSeek-R1-Distill and Qwen3」「in about one-seventh of the wall-clock time」「Code, models, and datasets are available」，comment「NeurIPS 2026」。点名模型、有数字、有发布，评分表的三项都能对上；本篇一项都没写，却和它同分，说明 agent 已经为「改变看法的结论」加了分。
  - 2601.22975 Golden Goose（F，0.66，同分）：「GooseReason-0.7M」「new state-of-the-art results for 1.5B and 4B-Instruct models across 15 diverse benchmarks」。规模不大，但有数据集、有 15 个基准，属于「clear, reusable recipes」。
  - 2601.23086 Chain-of-thought obfuscation … can generalise to unseen tasks（J，0.58）：同为对齐风险的实证发现（「obfuscation of CoT reasoning … also follows when we penalise only the model's final actions」），同样没写模型和数字，没有录用信息，低 0.08。我推测两篇的 0.08 差距主要来自 ICLR 录用和「frontier models」这两个说法，依据是两篇摘要里其余可计分的证据（模型名、数字、发布）同样都没有。
- **#82 新规则**：不变。新增的 J 条件是「an attack or vulnerability demonstrated on deployed frontier products of named vendors … with quantified real-world impact and responsible disclosure」，本篇不是攻击，也没点名厂商；线上 A/B、小规模新范式两条也不适用。
- **建议**：不改打分规则。
  - 可以考虑的写法是在 0.70–0.84 一档补一句「对前沿模型的实证分析，结论与常见看法相反，覆盖多个前沿模型和任务，并已被主会议录用：0.70–0.76」。误伤检查（本批相关 158 篇）：comment 里有主会议录用的 40 篇，其中 H / I / J 方向 20 篇。至少还有 2 篇会主张自己推翻了一个常见看法：2601.22548 Are LLM Evaluators Really Narcissists?（I，0.60，ICML 2026，「only 51% of examples in previous findings retain statistical significance」）、2601.22594 Language Model Circuits Are Sparse in the Neuron Basis（H，0.62，ICML Spotlight，「MLP neurons are as sparse a feature basis as SAEs」）。「结论与常见看法相反」要靠 agent 判断，这条规则在本批至少放进 3 篇，救回的只有本篇。另外，回顾批次的 comment 是最新版本，「NeurIPS 2026」「ICML 2026」这类录用信息在 2026 年 1 月还不存在，用录用信息加分会让回顾批次系统性偏高。所以不建议。
  - 本篇在前 15 的第 2 名，日常运行里会出现在那一期正文，⭐ 由主会话读全文决定；`star hints` 为空不影响它被看到。损失和 GDPO、2601.21204 同类，只是少了一个 ⭐ 提名。
  - summary_zh 漏写结论的问题，支持 2611.34813 一节的建议 2（「有结论的论文写结论和关键数字」）。

### 2602.10604 Step 3.5 Flash: Open Frontier-Level Intelligence with 11B Active Parameters（批次 2026-02-11）——打分正确

- **标签**：A（技术报告与模型发布），score 0.82，`star_candidate` true，star_why「开源196B MoE前沿Agent模型技术报告」。comment「Technical report for Step 3.5 Flash」。
- **排名**：相关 158 篇中第 1，第 2 名 0.73，切线 0.62。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要写了评分表顶档要的规模和发布（「a 196B-parameter foundation with 11B active parameters」），comment 写明是技术报告。分数没到 0.85，我推测是因为摘要没写出 Kimi K3 那样的「release the full … weights」和具体基准数字，打标签时看不到出处（StepFun）也有关系（原因 5）。不影响入选和提名。

### 2602.14080 Empty Shelves or Lost Keys? Recall Is the Bottleneck for Parametric Factuality（批次 2026-02-16）——进了前 15（第 8），但打低了：摘要有 13 个模型、点名的前沿模型、数字和与常见看法相反的结论，仍停在 I 方向常见的 0.66

- **标签**：I（评测与 Benchmark），score 0.66，`star_candidate` false。cats 为 cs.CL（主）、cs.AI；comment 为空；`code` 为空，摘要里也没有数据或代码链接；`affiliation` 为空。只有 llm 一个标签。summary_zh 是「按事实粒度刻画LLM知识的可召回性，在13个模型的400万条回答上发现召回是主要瓶颈」，结论和规模都写了。
- **论文池里的版本**：comment 为空，摘要里没有录用或版本信息，看不出和 v1 有没有差别（不联网，没有核对）。
- **排名**：
  - llm 相关 144 篇（llm 标签 171 篇）中第 8。0.66 有 5 篇并列（第 6–10 名：2602.14872 Implicit Curriculum、2602.14721 WebWorld、本篇、2602.14111 Sanity Checks for SAEs、2602.12670 SkillsBench），本篇在池子第 274 位，排 5 篇里第 3。纯按分数第 15 名（切线）0.62，0.62 有 2 篇。本批 llm 有 20 个不同分数。
  - 按 `select.py` 的配额（F、J、I、G、H、C、E 七个方向各取一篇），**I 的名额给了 0.67 的 2602.11988 Evaluating AGENTS.md（HN 补充论文）**，本篇靠分数在补位阶段进入。实际入选的最低分是 0.60（E 方向配额给了 0.60 的 Small Reward Models）。
  - 本篇降到 0.64 仍在前 15（第 13），降到 0.62 就掉出去（第 15 名的位置被池子顺序更靠前的同分论文占走）。离掉出只有 0.04。
- **本批 llm 各方向最高分**：F 0.82（2602.10177 Towards Autonomous Mathematics Research，HN 补充，唯一的 `star_candidate`）、J 0.74（2602.15001 Boundary Point Jailbreaking）、I 0.67（AGENTS.md，HN 补充）、G 0.66、H 0.66、C 0.62、E 0.60、B 0.58、D 0.56。I 方向本批 arXiv 论文里本篇最高。0.70 以上只有 2 篇。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号。
- **诊断**：
  - 和 Hot Mess、Spike & Sink 不同，本篇的摘要写出了评分表要的规模、模型和数字：「Across 4 million responses from 13 LLMs, we find that encoding is nearly saturated in frontier models on our benchmark, with GPT-5 and Gemini-3 encoding 95--98% of facts」。结论和常见看法相反，摘要明确写出被推翻的是什么：「However, recall remains a major bottleneck: many errors previously attributed to missing knowledge instead stem from failures to access it」，并给出对研究方向的含义：「future gains may rely less on scaling and more on methods that improve how models utilize what they already encode」。这对应 0.70–0.84 一档的「rigorous evidence at real scale plus something reusable or surprising」和 Typical paper「a careful analysis whose conclusion is not what people assume」，以及权重项「scale and rigour (real models at meaningful size, multiple seeds/benchmarks …)」「findings that change common beliefs」。
  - 摘要缺的是发布：WikiProfile 是新基准，但摘要没写会发布。这一项按「counts as absent」算没有。只缺这一项，按评分表本篇应在 0.70–0.74，0.66 **低于规则给的位置**。这和汇总原因 1 的说法（「写了规模和对照能到 0.70–0.74」）不符，是一个新情况。
  - 我推测原因是 I 方向被 0.55–0.69 一档的 Typical paper「A sound method or benchmark with standard baselines and a few models」锚住了：本篇引入了一个新基准（WikiProfile），方向又是「评测与 Benchmark」，agent 按「基准」而不是按「分析」打分。依据是 I 方向在 15 个现行规则池子里的分布：相关 333 篇，≥0.70 只有 1 篇（01-29 的 2601.21165 FrontierScience，0.76），其余各池的 I 方向最高分是 0.67、0.66（5 个池子）、0.64（2 个）、0.62（3 个）、0.60、0.58（2 个）、0.56。证据多少不同的 I 方向论文都落在 0.66 附近：本批的 SkillsBench（87 个任务、18 种配置、「from 33.9% to 50.5%」）0.66，AGENTS.md（「does not generally improve task success rates, while increasing inference cost by over 20%」，没写模型名）0.67，本篇 0.66。
  - 这和 H、J 两个方向的情况是同一类。15 个池子里 H 134 篇、I 333 篇、J 322 篇，共 789 篇，≥0.70 只有 4 篇：01-08 的 Constitutional Classifiers++（J 0.82，生产流量数字）、本批的 Boundary Point Jailbreaking（J 0.74，攻破已部署的分类器）、02-17 的 Obfuscation Atlas（J 0.70，见下一节）、FrontierScience（I 0.76，新基准）。0.70–0.84 一档里的「a careful analysis whose conclusion is not what people assume」在这 789 篇里没有一次单独把一篇论文抬过 0.70。同类的跨批次例子：07-27 的 2607.22925 Not All LLM Reasoning is Visible in the Chain-of-Thought（J 0.68）也写了「We evaluate 13 frontier language models」「accuracy improvements of up to 13 percentage points」「Claude Opus 4.5」，同样停在 0.68。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Nitay Calderon、Eyal Ben-David、Zorik Gekhman、Eran Ofek、Gal Yona，打标签时看不到。我推测（依据是作者名单和我自己的背景知识，不是池子里的数据）这是 Google Research 的工作，Gekhman 此前有关于微调引入新知识与幻觉的研究，本篇是这条研究线的延续。
  - 打标签这一批（b4，池子第 256–319 位）有 15 个不同分数，llm 的 20 个标签从 0.40 到 0.66，本篇是这一批 llm 的最高分，分布正常，不是原因 9 那种整批同分。
- **对比（同批次排在它前面或同分的）**：
  - 2602.13517 Think Deep, Not Just Long（F，0.68，第 3）：comment「Accepted to ICML 2026」，「Across four challenging mathematical and scientific benchmarks (AIME 24/25, HMMT 25, and GPQA-diamond) and a diverse set of reasoning-focused models (GPT-OSS, DeepSeek-R1, and Qwen3)」，提出一个可用的 Think@n。点名了模型和基准，有可复用的方法，没有具体数字；比本篇高 0.02。两篇都主张推翻一个直觉（长度不等于推理质量 / 错误不等于不知道），证据规模本篇更大（13 个模型、400 万条回答），分数反而低。我推测差别来自 F 方向的「reusable recipe」和 ICML 录用信息，依据是两篇摘要里其余可计分的证据本篇不少于它。
  - 2602.14689 Exposing the Systematic Vulnerability of Open-Weight Models to Prefill Attacks（J，0.67，第 4）：「the largest empirical study to date of prefill attacks, evaluating over 20 existing and novel strategies across multiple model families」，没有模型名、没有数字，comment 只有页数。证据比本篇少，高 0.01。
  - 2602.14111 Sanity Checks for Sparse Autoencoders（H，0.66，同分）：「SAEs recover only $9\%$ of true features despite achieving $71\%$ explained variance」「our baselines match fully-trained SAEs in interpretability (0.87 vs 0.90)」。同样是有数字、和流行看法相反的分析，同样停在 0.66。说明 0.66 是分析类论文的常见上限，不是本篇单独被打低。
- **#82 新规则**：不变。llm v5 新增的三条：J 方向的「an attack or vulnerability demonstrated on deployed frontier products of named vendors」本篇不是攻击；「an engineering report of a model deployed in a named, widely used product」不适用；「Exception to "small models only"」本篇不是新架构。classify.md 的跨主题一句也不影响它。
  - 顺带记一下本批 S1 的情况：S1 要的是「demonstrated on deployed frontier products of named vendors … with quantified real-world impact and responsible disclosure」。本批的 Boundary Point Jailbreaking 写了「succeeds against GPT-5's input classifier」「universal jailbreaks against Constitutional Classifiers」，是已部署产品上的攻击，但摘要没有量化影响的数字，也没写负责任披露，严格按条文不命中。它在旧规则下已经是 0.74。
- **P7（分数分布检查）**：本池 757 篇按 64 篇一批重新切成 12 个子批次，每批 14–43 个标签、9–19 个不同分数，出现最多的一个分数最多占 36%（b5，22 个标签里 8 个 0.50）。**没有命中**。
- **建议**：
  1. 不改打分规则。可以考虑的写法是在 0.70–0.84 一档把「a careful analysis whose conclusion is not what people assume」写具体：「对 10 个以上当前模型（含点名的前沿模型）的分析，给出数字，并明确指出被推翻的通行解释：0.70–0.76」。误伤检查（15 个现行规则池子，llm 的 H / I / J 方向）：摘要写了 10 个以上模型、又点名了 GPT / Gemini / Claude 等前沿模型的有 15 篇，其中大多数是普通的领域基准（ThaiSafetyBench 0.55、MedMCP-Calc 0.46、Time Puzzles 0.52 等）。再加上「明确指出被推翻的通行解释」，摘要里写得出来的有 3 篇：本篇、2608.08634 Can Open-Weight Models Compete on Financial Text Comprehension?（I 0.52，「challenging the assumption that reasoning architectures or proprietary weights are a prerequisite」）、2607.22925 Not All LLM Reasoning is Visible（J 0.68，要靠 agent 判断）。金融文本那一篇是领域应用评测，会从 0.52 抬到 0.70，是误报。这条规则在 15 个池子里放进 3 篇，救回本篇和 2607.22925，误报 1 篇。救回的收益也小：本篇已经在前 15，抬到 0.70–0.74 仍够不着 0.75 的 `star_candidate`。所以不建议。
  2. 值得记进汇总的是现象本身：H / I / J 三个分析类方向的上限和证据多少关系不大，评分表里「careful analysis」这条路实际上没有走通。以后再出现同类论文，可以直接引用这一条，不必逐篇分析。
  3. 本篇在日常运行里会以第 8 名出现在那一期正文，⭐ 由主会话读全文决定。损失和 GDPO、Hot Mess 同类：少了一个 ⭐ 提名。它离切线只有 0.04，比 Hot Mess（0.06）更近。回顾刊用 `--must`，不受影响。

### 2602.15763 GLM-5: from Vibe Coding to Agentic Engineering（批次 2026-02-17）——打分正确

- **标签**：A（技术报告与模型发布），score 0.90，`star_candidate` true，star_why「旗舰模型报告，含DSA与异步Agent RL」。comment 为空，cats 为 cs.LG、cs.CL。
- **排名**：相关 58 篇中第 1，第 2 名 0.72，切线 0.60。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：标题里的「GLM-5」和摘要的「a next-generation foundation model」「Building upon … its predecessor」让 agent 认出这是一个已知系列的旗舰模型报告，对上 0.85 一档的「A flagship model's technical report from a major lab」。摘要没写参数量，也没写发布权重，分数仍是 0.90，说明出处能从模型名认出来时，「没写的算没有」对技术报告没有压分。和 Step 3.5 Flash（0.82，写了规模但模型名不如 GLM 知名）对照，我推测模型系列的知名度在实际打分里起了作用。

### 2602.15515 The Obfuscation Atlas: Mapping Where Honesty Emerges in RLVR with Deception Probes（批次 2026-02-17）——第 3 名、J 方向最高，0.70 不是摘要证据给的：没有模型、规模和数字，我推测 ICML Oral 的录用信息和「可用作训练信号」的结论抬了分

- **标签**：J（安全与可靠性），score 0.70，`star_candidate` false。cats 为 cs.LG（主）、cs.AI；comment「Accepted at ICML 2026 (Oral presentation). 30 pages, 14 figures」；`code` 为空，摘要里也没有代码链接；`affiliation` 为空。只有 llm 一个标签。summary_zh 是「在真实编程环境中证明针对欺骗检测器训练会出现混淆，并给出结果分类」，没写「足够高的 KL 正则和检测器惩罚能得到诚实策略」这个结论。
- **论文池里的是新版本**：comment 写着 ICML 2026 录用和 Oral。我推测 2026-02-17 当天日常入库看到的 v1 没有这条信息，依据是 ICML 2026 的录用结果在 2 月还没有公布（DFlash 一节是同样的情况）。v1 的摘要是否相同我没有核对（不联网）。
- **排名**：
  - llm 相关 58 篇（llm 标签 66 篇）中第 3，没有同分。纯按分数第 15 名（切线）0.60，**0.60 有 5 篇并列（第 12–16 名）**。本批 llm 有 16 个不同分数。
  - 按 `select.py` 的配额（A、B、J、I、F、E、C 七个方向各取一篇），本篇是 J 方向最高分，靠方向配额入选。
  - 本篇降到 0.62 会和池子更靠前的 2602.15799 The Geometry of Alignment Collapse（J，0.62，池子第 8 位；本篇第 95 位）同分，失去 J 的配额，但仍在补位阶段以第 9 名进入；降到 0.60 是第 14 名，仍在前 15；降到 0.58 掉出去。
- **本批 llm 各方向最高分**：A 0.90（2602.15763 GLM-5，唯一的 `star_candidate`）、B 0.72（2602.15327 Prescriptive Scaling）、J 0.70（本篇）、B 0.68（Data Darwinism，HF 补充）、I 0.64、F 0.62、E 0.62、C 0.60、H 0.58、G 0.55、D 0.48。0.70 以上 3 篇。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号。
- **诊断**：
  - 摘要没有一个可核对的规模证据。没有模型名、参数规模、数字，也没有代码或数据发布；实验写成「We construct a realistic coding environment where reward hacking via hardcoding test cases naturally occurs, and show that obfuscation emerges in this setting」和「Empirically, obfuscated activations arise from representation drift during RL」。按「evidence that is not stated (scale, baselines, release) counts as absent」，规模、基线、发布都算没有。汇总原因 1 的说法是「摘要没有规模和数字的论文，上限在 0.69 左右」，本篇是第一个反例。
  - 摘要里能计分的是三点：结论推翻了一个顾虑（训练对抗欺骗检测器会不会只是教会模型躲检测器），并落到一个可操作的做法上：「Sufficiently high KL regularization and detector penalty can yield honest policies, establishing white-box deception detectors as viable training signals for tasks prone to reward hacking」，这对应权重项「clear, reusable recipes」和「findings that change common beliefs」；设定比前人真实：「Prior work has studied obfuscation only in artificial settings」；有理论：「we theoretically show this is expected for policy gradient methods」。这些是 0.70–0.84 一档「something reusable or surprising」的那一半，「rigorous evidence at real scale」那一半摘要没有。
  - 录用信息有没有抬分，看三组对比：
    - 同一话题、证据同样少的三篇 J 方向论文，分数正好按录用信息排列：01-30 的 2601.23086 Chain-of-thought obfuscation … can generalise to unseen tasks（没有录用信息，0.58）、01-30 的 Hot Mess（comment「ICLR 2026」，0.66）、本篇（ICML Oral，0.70）。三篇摘要都没有模型名和数字。
    - 同批的 J 方向论文里，证据比本篇多的反而分低（见下方对比的 Intent Laundering）。
    - 但录用信息在整体上没有被系统地用来加分。15 个现行规则池子里，llm 相关、comment 带 Oral 或 Spotlight 的 21 篇，分数中位数 0.55，≥0.70 的只有 2 篇，正好都在本批（本篇和 Prescriptive Scaling「ICML 2026 Oral」0.72），而且两篇在不同的打标签子批次（b1、b2），不是同一个 agent；带主会议录用、不带 Oral / Spotlight 的 325 篇中位数 0.52，≥0.70 只有 1 篇；没有录用信息的 1489 篇中位数 0.52。
    - 我推测本篇的 0.70 是「可用作训练信号」的结论和 ICML Oral 一起抬起来的，两者的作用分不开。依据是上面第一组对比（同话题、同证据，按录用排列），以及「可操作的结论」是本篇和 2601.23086、Hot Mess 之间唯一的内容差别。如果 v1 没有录用信息，我推测当天的分数在 0.62–0.66 之间，仍是 J 方向最高或并列最高，仍进前 15；要掉到 0.58 才会出局。
  - J 方向的情况比 Hot Mess 一节写的要复杂一点。15 个现行规则池子里 J 方向 322 篇，各池最高分是 0.82（01-08）、0.74（02-16）、0.70（本批）、0.68（07-27）、0.66（5 个池子）、0.64、0.62（3 个）、0.60（2 个）。0.70 以上的 3 篇里，Constitutional Classifiers++ 靠生产流量数字，Boundary Point Jailbreaking 靠攻破已部署的分类器，本篇靠的不是摘要里的证据。所以 J 方向「整体上不去」的结论仍然成立，本篇是例外，例外的原因很可能是回顾入库带来的录用信息。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Mohammad Taufeeque、Stefan Heimersheim、Adam Gleave、Chris Cundy，打标签时看不到。我推测（依据是作者名单和我自己的背景知识）这是 FAR.AI 的工作；「训练对抗白盒检测器」是可扩展监督里讨论很多的问题，本篇给的是一个正面的结论。
  - 打标签这一批（b1，池子第 64–127 位）有 11 个不同分数，llm 的 17 个标签从 0.40 到 0.70，本篇是这一批 llm 的最高分，分布正常。
- **对比（同批次排在它前面或同分的，和别的批次同话题的论文）**：
  - 2602.15327 Prescriptive Scaling（B，0.72，第 2）：comment「ICML 2026 Oral」，摘要有「5k existing and 2k newly evaluated model checkpoints」「out-of-distribution coverage error remains below 2%」「0.83 on IFEval and 0.54 on MATH Lvl 5」，并发布 Proteus-2k 数据集。规模、数字、发布齐全，同样是 ICML Oral，只比本篇高 0.02。按摘要证据，两篇的差距应该更大。
  - 2602.16729 Intent Laundering（J，0.60，同方向）：comment「v2 preprint: updated with more models and a new dataset」，摘要点名「Gemini 3 Pro and Claude Sonnet 3.7/4」，有数字「ranging from 90.00% to 100.00%, under fully black-box access」，结论也和常见看法相反（「current adversarial safety datasets fail to faithfully represent real-world adversarial behavior」）。证据比本篇多，没有录用信息，低 0.10。
  - 2602.15799 The Geometry of Alignment Collapse（J，0.62，同方向第二）：「We show that the prevailing explanation … offers false reassurance」，有理论（「quartic scaling law」），没有实验规模和数字，comment 只有页数。和本篇一样是理论加反常结论，没有录用信息，低 0.08。
  - 2601.23086 Chain-of-thought obfuscation … can generalise to unseen tasks（01-30，J，0.58）：同样研究训练压力下的推理混淆，「obfuscation of CoT reasoning … also follows when we penalise only the model's final actions」，没有模型名、数字和录用信息。结论是警告，没有给出可用的做法，低 0.12。
- **#82 新规则**：不变。llm v5 新增的 J 方向一条是「an attack or vulnerability demonstrated on deployed frontier products of named vendors … with quantified real-world impact and responsible disclosure」，本篇研究的是训练方法，不是对已部署产品的攻击；线上 A/B、小规模新范式两条也不适用。classify.md 的跨主题一句不影响它。本批 S1 的潜在命中只有 Intent Laundering（对 Gemini 3 Pro、Claude 的越狱，有成功率），但摘要没写负责任披露，严格按条文不命中。
- **P7（分数分布检查）**：本池 340 篇按 64 篇一批重新切成 6 个子批次，每批 15–38 个标签、9–15 个不同分数，出现最多的一个分数最多占 35%（b3，23 个标签里 8 个 0.50）。**没有命中**。
- **建议**：不改打分规则。
  - 本篇的分数偏高，但方向是对的：它是本批 J 方向最值得看的论文，日常运行里以第 3 名出现在那一期正文，⭐ 由主会话读全文决定。
  - 本篇说明的是回顾批次的读法：comment 里的录用信息（尤其是 Oral）可能抬了分，复盘回顾批次时，分数要当成日常运行的上限看。汇总文首已经有「回顾批次的分数可能高于当天日常入库会打出的分数」，文首举的例子是 2601.19092 TIRx（comment 带 ASPLOS 录用），可以把本篇加作第二个例子，并写明本篇有同话题对比作为依据。
  - 不建议在回顾入库时去掉 comment 里的录用信息。全部 Oral / Spotlight 论文的分数并没有系统地偏高，去掉它对排序影响有限，而 comment 里同时有代码链接和页数，按句删除容易误删。
  - summary_zh 没写「足够高的 KL 正则和检测器惩罚能得到诚实策略」，是第 6 次看到 summary_zh 漏掉论文最强的一点（本次复盘的第 2 次），支持 P8。

### 2602.22661 dLLM: Simple Diffusion Language Modeling（批次 2026-02-26）——进了前 15（第 5，C 方向第一），但评分表和 ⭐ 标准都没有给开源框架 / 工具库的一档，0.62 是规则的正确执行

- **标签**：C（架构），score 0.62，`star_candidate` false。只有 llm 一个标签（没有 ai-infra，也没有 diffusion：diffusion 的 scope 只收视觉生成）。cats 为 cs.CL（主）、cs.AI、cs.LG；comment 是「Code available at: https://github.com/ZHZisZZ/dllm」，`code` 字段也是这个链接；`affiliation` 为空。comment 里没有录用信息；回顾入库拿到的是最新版本的元数据，v1 的标题和摘要我没有核对（不联网）。summary_zh 是「开源统一框架，标准化扩散语言模型的常用组件以便复现和扩展。」。
- **排名**：llm 标签 96 篇，相关 77 篇，本篇第 5。0.62 有 3 篇并列（第 4–6 名：2602.22724 AgentSentry、本篇、2602.22538 RAIN-Merging），本篇在中间。切线（按分数第 15 名）0.58，0.58 有 6 篇（第 11–16 名），最后一篇（HF 补充的 2602.20273）落选。按 `select.py` 的方向配额，前 7 个名额给 J、B、C、E、F、H、G 各自最高的一篇，C 的名额就是本篇，所以它在两种算法下都在前 15 里。本批 llm 各方向最高分：J 0.72、B 0.63、C 0.62、E 0.62、F 0.60、H 0.60、G 0.58、I 0.56、A 0.55、D 0.48。整批 0 篇 `star_candidate`，0.70 以上只有 1 篇（2602.23329 LLM Novice Uplift，J，0.72），不同分数 17 个。问题不在进不进前 15，在于离 `star_candidate` 的 0.75 差 0.13。
- **热度**：`src` 只有 `arxiv`；四份热度快照（11-26、11-27、11-29、11-30）里都没有它。历史批次排序只按分数。
- **诊断**：
  - 摘要里没有一个数字。能对上权重项的只有两条：「released weights/data/code」（「an open-source framework」「We also release the checkpoints of these small DLMs」，comment 有代码链接）和「clear, reusable recipes」（「minimal, reproducible recipes for building small DLMs from scratch with accessible compute, including converting any BERT-style encoder or autoregressive LM into a DLM」）。「scale and rigour」没有：支持的大模型只写了名字（「reproduce, finetune, deploy, and evaluate open-source large DLMs such as LLaDA and Dream」），没有写规模和任何结果；自己训的模型是「small DLMs」，正好对上 0.45–0.54 一档的「small models only」。「findings that change common beliefs」也没有，摘要没有结论。
  - 照评分表对一遍：0.70–0.84 一档的 Typical paper 是「A reusable training or evaluation recipe shown on several current models at real size with strong baselines and released code or weights」。框架论文能满足「reusable」和「released code or weights」，但「shown on several current models at real size with strong baselines」需要实验和对照，框架论文的摘要通常没有要比的基线，也就没有「gains」。0.55–0.69 一档写的是「A sound method or benchmark」，框架既不是方法也不是 benchmark，agent 只能就近放进这一档。0.62 在这一档中间，是**规则的正确执行**。
  - **评分表里没有框架 / 工具库这一类**。权重项和五档 Typical paper 写的都是方法、配方、分析、benchmark、技术报告；scope 的 FALSE 一句「pure systems/serving work with no model-side contribution (that is AI Infra)」又把偏系统的工作推给 AI Infra，而 AI Infra 的评分表看的是硬件、吞吐和主流系统基线，研究用的代码库在那里也拿不到分（本篇没有打 ai-infra 标签）。框架论文的价值在被多少人用、统一了多少方法、能不能直接换进现有流程，这些在摘要里最多写成「unified」「easy to customize」，按「evidence that is not stated … counts as absent」算不了分。
  - 全部 24 个论文池里，主要贡献是一套软件（框架、库、工具包、平台）的 llm 论文我找到 13 篇：SciEvalKit 2512.22334（0.45）、MoCo 2601.21257（0.50）、LoRA 变体统一研究 2601.22708（0.55）、本篇（0.62）、MiroFlow 2602.22808（0.55）、RewardUQ 2602.24040（0.55）、GRADIEND 2602.23993（0.45）、SkillNet 2603.04448（0.50）、Judge Reliability Harness 2603.05399（0.56）、MUSE 2603.02482（0.50）、ALTK 2603.15473（0.45）、DataFlex 2603.26164（0.55）、MoEXViz 2611.35407（0.45）。分数在 0.45–0.62 之间，中位数 0.50，本篇是最高的一篇。作为参照，AI Infra 的 MOLT 2607.21653（HF 补充，07-27）同样是开源框架，拿到 0.72，因为摘要写了「from a 4B model to a 753B one」「2.40 times faster」「92% of a Megatron-based stack」，对上了 AI Infra 的规模和主流基线两项。
  - ⭐ 标准同样没有给框架留路：前提是「the paper's main contribution addresses a core LLM question」，然后三条里要满足两条（大规模严谨证据；开源权重 / 数据 / 代码或大机构技术报告；改变常识的发现）。框架论文按设计只满足「开源代码」一条。所以即使分数到了 0.75，主会话照 ⭐ 标准读全文后多半也不会给它 ⭐。
  - 重要性来自摘要之外。打标签的输入没有作者；池子里的 `authors` 是 Zhanhui Zhou、Lingjie Chen、Hanghang Tong、Dawn Song。我推测读者看重它是因为它后来成了扩散语言模型研究常用的代码库，依据是读者把它列为全年重要论文，以及我自己的背景知识（不是池子里的数据）。这属于原因 5。
- **对比（同批次排在它前面或同分的）**：
  - 2602.23329 LLM Novice Uplift on Dual-Use, In Silico Biology Tasks（J，0.72，第 1）：「novices with LLMs were 4.16 times more accurate than controls (95% CI [2.63, 6.87])」「up to 13 hours for the most involved tasks」，有对照组、置信区间和反直觉的结论（「standalone LLMs often exceeded LLM-assisted novices」），对上「careful analysis whose conclusion is not what people assume」。没有代码，靠证据拿分。
  - 2602.22755 AuditBench（J，0.66，第 2）：「56 language models with implanted hidden behaviors」「We release our models, agent, and evaluation framework」。同样是给社区用的基础设施，但它是 benchmark，有规模（56 个模型、14 类行为），还有发现（「a tool-to-agent gap」）。比本篇高 0.04。
  - 2602.23225 Why Diffusion Language Models Struggle with Truly Parallel (Non-Autoregressive) Decoding?（C，0.60，同方向）：同属扩散语言模型，有代码链接，提出一个诊断（「a mismatch between DLM objectives and the highly sequential structure of widely used training data」）和方法 NAP，但自称「proof-of-concept」，结果没有数字。和本篇只差 0.02，说明在没有数字的情况下，「框架 + 开源 + 权重」和「诊断 + 方法 + 代码」被放在了几乎同一个位置。
  - 同分 0.62 的 2602.22538 RAIN-Merging（E）：comment「41 pages, ICLR 2026 Oral」，「four instruction-following benchmarks and nine reasoning & general capability benchmarks」「consistent across model scales and architectures」，没有代码。多榜单、多规模的方法论文和本篇同分。
- **新规则（PR #82）下**：S1（攻击）、S3（线上 A/B）不适用；S2 要求「genuinely new architecture or reasoning paradigm … sets a new record … on a public, hard leaderboard」，本篇是框架、没有榜单，不命中；S5 只影响跨主题标签，扩散语言模型不在 diffusion 的范围里，不会多出标签。分数不变。P7：本池 9 个子批次，没有命中（≥8 个标签的子批次里，单个分数占比最高 0.21，不同分数最少 11 个；b8 只有 2 个标签，不检查）。本篇在 b3（池子第 243 篇），b3 的 19 个 llm 标签有 0.66 到 0.35 共 11 种分数，本篇是第 2 高。
- **建议**：
  1. （可选，记为 S8）在 LLM 的 0.70–0.84 一档之下单独写一句框架的分数：「An open-source training or inference framework for LLMs (not an evaluation harness, benchmark, agent application or visualization tool) whose release is stated in the abstract or comment, that unifies the main published methods or the whole training–inference–evaluation pipeline of an active LLM sub-area and runs named current open models: 0.64–0.70.」上限故意不到 0.75：框架的价值在采用，入库时看不到，⭐ 仍由主会话或 `--must` 决定。本篇会从 0.62 升到 0.64–0.70，排名从第 5 升到第 2–4，不会因此得到 ⭐ 提名。
     - 误伤检查（2026-02-26、02-27、03-27、03-05、11-27、11-30 六个池子，llm 标签共 442 篇）：先用「摘要或 comment 写了开源 / GitHub / 代码发布」加「标题或摘要有 framework / library / toolkit / codebase / package / platform」筛出 58 篇（16、10、8、17、5、2），逐篇对条件：只有本篇四条全中。MiroFlow 是 agent 应用、没有点名模型，RewardUQ 和 Judge Reliability Harness 是评测框架，GRADIEND 是可解释性工具包，MUSE 是安全评测平台，MoEXViz 是可视化工具，都按第一条排除。DataFlex（03-27）没写开源，不命中。六个池子只放进本篇 1 篇。
     - 扩到全部 24 个池子的 13 篇框架论文：仍只有本篇命中。MoCo（01-29，0.50）有代码、「26 model collaboration methods」，但摘要没有点名模型，不命中；如果去掉「named current open models」，它会被放进来，升到 0.64 以上。
     - 这条建议的收益很小：本篇本来就在前 15，DataFlex 又因为没写开源救不回来。我倾向于先不改，等再出现一两篇同类论文再决定。
  2. 不建议把框架抬到 0.75 以上，也不建议为框架改 ⭐ 标准。只看摘要分不出哪个框架以后会被广泛使用：上面 13 篇里每一篇都自称「unified」「extensible」或「open-source」。读者点名的框架论文由回顾刊的 `--must` 和读者 boost 处理。

### 2603.05498 The Spike, the Sparse and the Sink: Anatomy of Massive Activations and Attention Sinks（批次 2026-03-05）——按规则打分正确，摘要没有模型、规模和数字；它在 9 篇 0.62 里排第一，进前 15 靠的是池子顺序，不是方向配额

- **标签**：H（可解释性与机制分析），score 0.62，`star_candidate` false。cats 为 cs.AI（主）、cs.CL；comment 为空；`code` 为空，摘要里也没有代码链接；`affiliation` 为空。只有 llm 一个标签。summary_zh 是「通过系统实验指出大规模激活与注意力汇聚的共现主要是现代Transformer设计的产物」，写了第一个结论，没写 pre-norm 是关键这一点。
- **论文池里的版本**：comment 为空，摘要里没有版本或录用信息，看不出和 v1 有没有差别（不联网，没有核对）。
- **排名**：
  - llm 相关 100 篇（llm 标签 114 篇）中第 9。第 15 名（切线）0.62，**0.62 有 9 篇并列（第 9–17 名）**，本篇排在 9 篇的第一个。本批 llm 只有 16 个不同分数。
  - 按 `select.py` 的配额：前 7 个名额（15 // 2）给 A、F、H、I、J、B、G 各自最高的一篇。**H 的名额给了 0.68 的 2603.05488 Reasoning Theater，本篇不靠方向配额**；0.62 里拿到配额的是 B 的 2603.04964 Replaying pre-training data 和 G 的 2603.04257 Memex(RL)。剩下 8 个名额按分数补位：0.66 的 BeyondSWE、0.64 的 EVMbench 和 CRISP 先占 3 个，留给 0.62 的还有 5 个，而 0.62 里不靠配额的有 7 篇。本篇是这 7 篇的第一个，所以进了前 15；排在第 6、7 个的 SWE-CI、$V_1$（两篇 HF 补充论文，在池子末尾）进「其他相关」。
  - 本篇在池子里第 5 位：带 cs.AI，落在 `fetch` 的第一组分类里，又是投稿最晚的一批，所以同分时天然排在最前。如果它在 7 篇里排到第 6 或第 7，就会掉出前 15。它进前 15 是池子顺序决定的，和 2608.09867 是同一种情况（原因 2），只是这一次顺序对它有利。
- **本批 llm 各方向最高分**：A 0.86（Qwen3-Coder-Next 技术报告，HF 补充，唯一的 `star_candidate`）、F 0.70（KARL）、H 0.68（Reasoning Theater）、I 0.66、J 0.66、B 0.62、G 0.62、C 0.60、E 0.60、D 0.58、Z 0.50。0.70 以上只有 2 篇。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号；历史批次没有热度快照，排序只按分数。
- **诊断**：
  - 摘要没有一个可核对的证据。全文没有模型名、参数规模、数据集名和数字，实验只写成「Through systematic experiments, we show that …」。本批相关论文里摘要不含任何数字的有 24 篇，本篇 0.62 排在其中第 3（前两篇是 0.66 的 Self-Attribution Bias、IF-RewardBench）。scope 写明「Score from what the abstract and comment actually state; evidence that is not stated (scale, baselines, release) counts as absent」，所以规模、基线、发布都按没有算。
  - 结论确实和常见的看法不同：「we show that the co-occurrence is largely an architectural artifact of modern Transformer design, and that the two phenomena serve related but distinct functions」，以及「We identify the pre-norm configuration as the key choice that enables the co-occurrence, and show that ablating it causes the two phenomena to decouple」。这对应 0.70–0.84 一档的「a careful analysis whose conclusion is not what people assume」和权重项「findings that change common beliefs」。但这一档前面的条件是「rigorous evidence at real scale」，摘要没写在什么规模、哪些模型上做的消融；0.85 一档的「a finding that changes how people train or evaluate LLMs, backed by many models and released artifacts」也需要多模型和发布。剩下的位置是 0.55–0.69 一档，0.62 在这一档中间偏上，是**规则的正确执行**，属于汇总的原因 1。和 Hot Mess（0.66）是同一类：结论有分量，摘要没有证据规模。
  - H 方向整体上不去，和 J 方向的情况一样。按现行规则入库的 12 个论文池里，llm 的 H 方向相关论文共 109 篇，最高分是 0.68（就是本批的 Reasoning Theater），其次是两篇 0.63、九篇 0.62，**没有一篇到 0.70**。本篇的 0.62 已经是 H 方向常见的上限。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Shangwen Sun、Alfredo Canziani、Yann LeCun、Jiachen Zhu，`ingest.py split` 给打标签 agent 的只有 `id、title、cat、cats、comment、abstract`，看不到作者。我推测（依据是作者名单和我自己的背景知识，不是池子里的数据）这是 NYU / LeCun 组的工作，massive activations 和 attention sink 都是被广泛引用的现象，「两者共现是 pre-norm 造成的」这个结论会影响量化和架构设计；这层背景摘要里没有交代。
  - 同一话题的论文在别的批次也是这个分数段：2601.22966 A Unified View of Attention and Residual Sinks（01-30，C，0.64）有一个修法和数字（「average gain of 2 points」「1.2 points degradation under W4A4 quantization」），比本篇高 0.02；2611.32585 Understanding the Importance of Massive Activations through Adversarial Robustness（11-24，v1 规则，H，0.50）实验在 MNIST、CIFAR10、ResNet18 上，命中「small models only」。
  - 打标签这一批（b0，池子第 0–63 位）有 16 个不同分数，llm 的 14 个标签从 0.48 到 0.68，分布正常，不是原因 9 那种整批同分。
- **对比（同批次排在它前面或同分的）**：
  - 2603.05488 Reasoning Theater（H，0.68，同方向，拿到 H 的配额）：「across two large models (DeepSeek-R1 671B & GPT-OSS 120B)」「probe-guided early exit reduces tokens by up to 80% on MMLU and 30% on GPQA-Diamond with similar accuracy」。点名了两个大模型、有数字、有一个可用的应用，比本篇高 0.06。两篇都是「推翻一个直觉」的机制分析，差别只在摘要写没写模型和数字。
  - 2603.04582 Self-Attribution Bias（J，0.66）：摘要同样没有数字，只有「Across four coding and tool-use datasets」，但写出了部署上的后果（「leading developers to unknowingly deploy inadequate monitors in agentic systems」）。和本篇一样没有规模，高 0.04，我推测差别来自「对部署有直接影响」这一点，依据是两篇摘要里其余可计分的证据都没有。
  - 2603.04964 Replaying pre-training data improves fine-tuning（B，0.62，同分）：「We surprisingly find that replaying the generic data during fine-tuning can actually improve performance」，有规模和数字（「150M parameter models」「up to $1.87\times$」「fine-tuning 8B parameter models」）。它也主张推翻一个常见做法，又有数字，却和本篇同分；0.62 是它拿到 B 的配额后在 0.55–0.69 一档里的位置，「small models only」压住了它。
- **#82 新规则**：不变。llm v5 新增的三条：J 方向的「an attack or vulnerability demonstrated on deployed frontier products of named vendors」本篇不是攻击；「an engineering report of a model deployed in a named, widely used product」不适用；「Exception to "small models only": a genuinely new architecture or reasoning paradigm … that sets a new record … and releases code」本篇是分析论文，不是新架构，也没有榜单和代码。classify.md 新增的跨主题一句（「A paper whose main experiments evaluate a topic's models … also belongs to that topic」）也不影响它，它的研究对象本来就是 LLM。
- **P7（分数分布检查）**：本池 561 篇按 64 篇一批重新切成 9 个子批次，每批 15–40 个标签、10–17 个不同分数，出现最多的一个分数最多占 26%（b2，30 个标签里 9 个 0.50）。**没有命中**。
- **建议**：不改打分规则。
  - 可以考虑的写法是给 H 方向补一句「对广泛使用的模型中已知现象做机制分析，用消融或因果干预找到架构上的原因：0.66–0.72」。误伤检查（本批 H 方向相关 6 篇）：Reasoning Theater（探针 + 强制作答）、2603.05414 Emergent Introspection（在大型开源模型上复现并分析内省机制）、2603.05197 Masked diffusion LLMs can use EoS tokens（「we perform a causal intervention」）、2602.22600 Transformers converge to invariant algorithmic cores（「causally validate them」）都会主张满足这个条件，6 篇里至少放进 5 篇，救回的只有本篇；而且本篇摘要并没有写在多大的模型上做的消融。这条规则太宽，不建议。
  - 汇总的 P1（同分时用次级信号打破平局）对本篇不利。7 篇不靠配额的 0.62 里，`code` 字段有链接的是 2603.05028 Survive at All Costs、2603.04918 BandPO、2603.04737 Interactive Benchmarks；如果「有代码」排在前面，本篇从第 1 降到第 4，仍在 5 个名额里；如果把 2603.04601 Vibe Code Bench comment 里的「Live leaderboard」也算作数据链接，本篇降到第 5，正好是最后一个名额。P1 定下来之前要知道：它会把没有代码的分析论文整体往后推。
  - 本篇在日常运行里会以第 9 名出现在那一期正文，⭐ 由主会话读全文决定。损失和 GDPO、Hot Mess 同类：少了一个 ⭐ 提名，以及进前 15 有运气成分。回顾刊用 `--must`，不受影响。

### 2603.14473 AI Can Learn Scientific Taste（批次 2026-03-16）——低于切线：摘要没有模型、规模、数字和代码，按「没写的算没有」落在 0.55–0.69 一档的底部，在 17 篇 0.55 里排第 11，差 0.03 才能拿到方向名额

- **标签**：E（后训练与对齐），score 0.55，`star_candidate` false。cats 只有 cs.CL；comment「47 pages, 5 figures」；`code` 为空，摘要里也没有代码链接；`affiliation` 为空。只有 llm 一个标签。title_zh「AI能学会科学品味」，summary_zh「训练AI判断和提出具有长期影响力的研究想法，学习科学品味。」，没写摘要里唯一的结果「learned judgement generalises to future-year papers, other community metrics, and unseen fields」。
- **论文池里的版本**：comment 只有页数和图数，没有录用信息，回顾入库拿到的新版本在这一点上没有带进当天不存在的信号。v1 的标题和摘要是否相同我没有核对（不联网）。
- **排名**：
  - llm 相关 142 篇（llm 标签 179 篇）中第 46。0.55 有 17 篇并列（第 36–52 名），本篇在池子第 458 位，是其中第 11 个。纯按分数第 15 名（切线）0.62，**0.62 有 8 篇并列（第 9–16 名）**。本批 llm 有 20 个不同分数。
  - 按 `select.py` 的配额，前 7 个名额给了 C、J、G、I、B、F、H 七个方向各自最高的一篇，最后一个是 H 方向 0.58 的 2603.22295（池子第 474 位）；D（最高 0.58）和 E（最高 0.55）排在第 8、第 9 个方向，没有名额。实际入选的最低分是 0.58。
  - E 方向的最高分是同为 0.55、池子第 407 位的 2603.14602 PA3，所以本篇在 E 方向里也只排第 2。
  - 按 `select.py` 重算本篇换分数后的结果：E 方向 0.56、0.57 仍不进；**0.58 就进**，它成为 E 的最高分，又因为池子位置（458）在 H 方向那篇 0.58（474）前面，拿走第 7 个配额名额。如果方向打成 F，要 0.60 才进（F 的最高分是 0.60）。所以本篇离前 15 只差 0.03。
  - 本批 llm 只有 2 篇 `star_candidate`（Attention Residuals 0.86、Mamba-3 0.78），本篇就算进了前 15 也不会进 `star hints`。
- **本批 llm 各方向最高分**：C 0.86（Attention Residuals）、J 0.68、G 0.68（daVinci-Env，HF 补充）、I 0.64（HorizonMath）、B 0.62（Data Darwinism Part II）、F 0.60、H 0.58、D 0.58、E 0.55（PA3、本篇）、Z 0.46。
- **热度**：`src` 只有 `arxiv`；历史批次没有热度快照，排序只按分数。
- **诊断**：
  - 摘要里没有一个可以核对的证据。结果只有两句：「Experiments show that Scientific Judge outperforms strong LLM baselines and that learned judgement generalises to future-year papers, other community metrics, and unseen fields」「Scientific Thinker proposes research ideas with higher potential impact than those proposed by baselines」。没有模型名和规模，没有训练数据量（多少篇论文、多少引用），没有数字，基线只写了「strong LLM baselines」没有点名，也没有代码。scope 写明「Score from what the abstract and comment actually state; evidence that is not stated (scale, baselines, release) counts as absent」，所以评分表的「scale and rigour」「released weights/data/code」「strong baselines」全部按没有算。剩下的描述只对得上 0.55–0.69 一档的「A sound method or benchmark with standard baselines and a few models」，甚至比这一档的 Typical paper 还少「a few models」。0.55 是**规则的正确执行**，属于汇总的原因 1。
  - 同批的数据也是这个规律：llm 相关论文里摘要不含任何数字的有 44 篇，最高 0.62（2 篇），0.55 以上 14 篇，本篇和另外 3 篇并列第 11–14。
  - 我推测 agent 还把它部分当成了「AI for science」的应用论文。依据：摘要里「LLM」只出现在「strong LLM baselines」一处，其余都写成「AI」「scientific discovery」；scope 的 FALSE 写的是「papers that merely *use* an LLM as a tool for a domain application」，0.20–0.44 一档写的是「application papers that only use an LLM」。同批研究「AI 做科研」的 llm 论文分数都在 0.55 及以下：2603.15164 HindSight（I，0.55）、2603.08127 EvoScientist（G，0.55，HF 补充）、2603.14575 CausalEvolve（G，0.45）。只有 HorizonMath（I，0.64）高一些，见对比。
  - 摘要最有分量的是一个结论：学到的判断能外推到之后年份的论文、别的社区指标和没见过的领域。这对应权重项「findings that change common beliefs」，但摘要自己把问题写成「Whether AI can learn this ability remains an open question」，是回答一个开放问题，没有说推翻了什么通行看法；0.70–0.84 一档的「a careful analysis whose conclusion is not what people assume」又要有支撑的规模。标题是强论断（「AI Can Learn」），但按规则标题不是证据。
  - 方向 E 还是 F 不影响结论。RLCF 的命名照着 RLHF，打成 E（后训练与对齐）说得通；scope 写「RL *algorithms* → F here」，打成 F 也说得通。两种方向下进前 15 的门槛分别是 0.58 和 0.60，差别很小。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Jingqi Tong、Mingzhe Li 等，打标签时看不到。我推测这篇的分量来自问题本身（用社区反馈训练模型判断研究的长期影响）和发表后的关注，依据只有读者把它列为全年重要论文，池子里没有它的热度数据。
- **对比（同批次排在它前面或同分的）**：
  - 2603.14602 PA3（E，0.55，同方向同分，池子第 407 位）：摘要有「outperforms the baseline by 16 points」「surpasses comparable in-context baselines of similar model size by 3 points, while using 40% fewer words」，comment「Accepted to EMNLP 2026 (main)」。有数字、有录用信息，分数和本篇一样。说明 E 方向在这一批整体只到 0.55，本篇没有数字并没有让它比同方向的论文更低。
  - 2603.15164 HindSight（I，0.55，同话题）：同样研究研究想法的长期影响，而且摘要有数字和一个与常见做法相反的结论：「the retrieval-augmented system produces 2.5$\times$ higher-scoring ideas ($p{<}0.001$)」「HindSight scores are \emph{negatively} correlated with LLM-judged novelty ($ρ{=}{-}0.29$ …), suggesting that LLMs systematically overvalue novel-sounding ideas」。证据比本篇多，分数相同。我推测「AI 做科研」这个话题本身被锚在 0.55 附近，这和原因 10 说的「分数和摘要证据关系不大」是同一种现象，出现在一个话题上，不是一个方向上。
  - 2603.14420 Data Darwinism Part II: DataEvolve -- AI can Autonomously Evolve Pretraining Data Curation（B，0.62，B 方向配额入选）：标题同样是「AI can …」式的论断，摘要写了「672B tokens from Nemotron-CC」「Training 3B models on 500B tokens」「+3.96 points」「surpassing DCLM, Ultra-FineWeb, and FineWeb-Edu」。规模、点名的强基线和数字都有，比本篇高 0.07，也只到切线。
  - 2603.15617 HorizonMath（I，0.64，I 方向配额入选）：comment「ICML AI4Math Best Paper Award」，摘要点名「GPT-5.4 Pro and GPT-5.6 Sol」。ICML 在 7 月，3 月 16 日当天不可能有这个奖项，这是回顾入库拿到新版本的又一例；我推测它比同话题论文高出的 0.09 里有一部分来自这条 comment。它不是本节的论文，只说明同话题里分数较高的那篇带着当天不存在的信号。
- **#82 新规则**：不变。S1（对已部署产品的攻击）、S3（具名产品的线上 A/B）不适用。S2 的例外要求「a genuinely new architecture or reasoning paradigm」并且「sets a new record or a new cost–accuracy frontier on a public, hard leaderboard and releases code」，RLCF 是训练信号上的新做法，摘要没有榜单记录也没有代码，两个条件都不满足。classify.md 新增的跨主题一句也不适用，本篇只属于 llm。
- **P7（分数分布检查）**：本池 1174 篇按 64 篇一批切成 19 个子批次，出现最多的一个分数最多占 38%（b11，29 个标签里 11 个 0.50），不同分数最少 6 个（b14，只有 8 个标签）。本篇所在的 b7 有 41 个标签、13 个不同分数，最多的 0.50 占 20%。**没有命中**。
- **建议**：不改打分规则。
  - 本篇离 0.58 差的是规模、数字、点名的基线和代码，摘要里一样都没有；任何能把它抬上去的规则都只能依据标题和结论的说法，和「没写的算没有」冲突。考察过一条：「学到的能力外推到未来时间段或没见过的领域」可以加分。误伤检查（2026-03-16，llm 相关 142 篇）：摘要同时写了「generalise」和「unseen / future / out-of-distribution / held-out」的有 3 篇，本篇、2603.14672 Seamless Deception（J，0.52）、2603.14501 CangjieBench（I，0.52），另外两篇都是一般的评测或分析论文，命中 3 篇里 2 篇是误报，不建议。
  - 和 GDPO 一样，这类摘要笼统的论文日常运行里靠热点保送和读者 boost，回顾刊用 `--must`。
  - summary_zh 只写了做什么，没写「能外推到之后年份和没见过的领域」这个结论，支持 P8。

### 2603.15031 Attention Residuals（批次 2026-03-16）——打分正确

- **标签**：C（架构），score 0.86，`star_candidate` true，star_why「替换标准残差连接，Kimi Linear 48B/1.4T验证」。cats 只有 cs.CL；comment「attnres tech report」；`code` 为空；`affiliation` 为「Moonshot AI」。只有 llm 一个标签。
- **排名**：llm 相关 142 篇中第 1，第 2 名 0.78（Mamba-3），切线 0.62。C 方向配额入选。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要写了评分表要的规模和严谨性：「Scaling law experiments confirm that the improvement is consistent across model sizes」「integrate AttnRes into the Kimi Linear architecture (48B total / 3B activated parameters) and pre-train on 1.4T tokens」，还有消融和「a practical drop-in replacement for standard residual connections」这一可复用的结论。comment 写明是技术报告。`affiliation` 的 Moonshot AI 不在摘要和 comment 里，我推测 agent 是从「Kimi Linear」认出来的（作者里的「Kimi Team」打标签时看不到），对上了权重项「technical reports from major labs」。
- **和原因 1 的关系**：摘要**没有一个下游基准的数字**，结果只写了「improves downstream performance across all evaluated tasks」，没有代码，仍到 0.86。这和 GLM-5（没写参数量和权重发布，0.90）一样：出处能从模型名认出来、规模又写了时，「没写的算没有」不压分。原因 1 里「再写出具体数字才过 0.75」不是硬条件。

### 2603.15569 Mamba-3: Improved Sequence Modeling using State Space Principles（批次 2026-03-16）——打分正确，但按摘要证据只够 0.62–0.68；我推测是「Mamba」系列名和 comment 里的 ICLR 2026 一起把它抬过了 0.75

- **标签**：C（架构），score 0.78，`star_candidate` true，star_why「状态空间架构新一代，ICLR 2026」；另有 ai-infra E 0.55。cats 只有 cs.LG；comment「ICLR 2026」；`code` 为空；`affiliation` 为空。summary_zh「改进状态空间模型的序列建模，在保持次二次复杂度下提升质量与推理效率」，没写 1.5B 和任何数字。
- **排名**：llm 相关 142 篇中第 2，切线 0.62。C 方向的配额给了 Attention Residuals，本篇在补位阶段以第 2 名进入。分数降到 0.68 也还在前 5。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要有规模、点名的强基线和数字：「At the 1.5B scale, Mamba-3 improves average downstream accuracy by 0.6 percentage points compared to the next best model (Gated DeltaNet)」「a total 1.8 point gain」「comparable perplexity to Mamba-2 despite using half of its predecessor's state size」。结果和读者的判断一致。
- **录用信息起了多大作用**：
  - 单看摘要证据，它不比同批两篇架构论文强。2603.14360 M$^2$RNN（C，0.68）在「a 7B MoE model」上比 Gated DeltaNet 混合模型好 0.4–0.5 困惑度，还有 LongBench 上「up to $8$ points」；2603.15619 MoDA（C，0.62）同样是 1.5B、有数字，还发布了代码。本篇是 1.5B、没有代码，规模比 M$^2$RNN 小，分数却高 0.10。按评分表，摘要证据对应的是 0.62–0.68。
  - 多出来的分，我推测来自两处摘要之外的信号：标题里的「Mamba-3」让 agent 认出这是一个知名架构系列的下一代（和 GLM-5 一节说的模型系列知名度是同一回事，star_why 写的是「状态空间架构新一代」），以及 comment 的「ICLR 2026」（star_why 原样写了进去）。
  - 单靠 ICLR 不够：同批 llm 相关论文里 comment 写了 ICLR 2026 的另外 6 篇是 0.45–0.55；comment 有任何会议或期刊录用信息的 39 篇中位数 0.52，没有的 103 篇中位数 0.50。所以录用信息没有被系统地加分，起作用的是系列名和录用信息叠在一起。我推测没有这两样，本篇会在 0.66–0.70，仍在前 15，但不进 `star hints`。录用信息影响的是 ⭐ 提名，不影响入选。
  - 这条 comment 不是回顾入库才有的。我推测 3 月 16 日当天的 v1 就写着「ICLR 2026」，依据是 ICLR 2026 的录用结果在 1 月底公布（我的背景知识，不联网没有核对），比这个批次早。所以这里的分数和日常运行会打出的分数应当一致，不属于原因 10 说的回顾批次虚高。

### 2603.26164 DataFlex: A Unified Framework for Data-Centric Dynamic Training of Large Language Models（批次 2026-03-27）——低于切线（第 23）：摘要没写开源，0.55 合乎规则；它是本批唯一的 B 方向论文，但方向配额只有 7 个名额，轮不到它

- **标签**：B（预训练与数据），score 0.55，`star_candidate` false。只有 llm 一个标签。cats 为 cs.LG（主）、cs.CL；comment 为空，`code` 为空，摘要里也没有代码链接或「open-source」字样；`affiliation` 为空。comment 里没有录用信息。summary_zh 是「基于 LLaMA-Factory 统一数据选择、混合比例调整和样本重加权，在 Mistral-7B 等模型上验证。」，写了「验证」，没写结论。
- **排名**：llm 标签 72 篇，相关 54 篇，本篇第 23。0.55 有 7 篇并列（第 20–26 名），本篇是其中第 4 篇。切线（第 15 名）0.58，0.58 有 3 篇（第 15–17 名），按池子顺序只有第 15 名的 PAPO 进了。入选的最低分 0.58，本篇差 0.03 加同分顺序。本批 llm 各方向最高分：A 0.78、D 0.72、E 0.68、F 0.68、C 0.62、G 0.62、H 0.62、I 0.62、J 0.60、B 0.55（本篇）。B 方向只有本篇 1 篇。唯一的 `star_candidate` 是 HF 补充的 Intern-S1-Pro（0.78）。
- **热度**：`src` 只有 `arxiv`；四份热度快照里都没有它。
- **诊断（分数）**：
  - 摘要有规模和实验，但证据偏薄：「Dynamic data selection consistently outperforms static full-data training on MMLU across both Mistral-7B and Llama-3.2-3B」「DoReMi and ODM improve both MMLU accuracy and corpus-level perplexity over default proportions when pretraining Qwen2.5-1.5B on SlimPajama at 6B and 30B token scales」「DataFlex also achieves consistent runtime improvements over original implementations」。模型在 1.5B–7B，对照组是「static full-data training」和「default proportions」，属于弱基线；速度提升没有数字；结论只是已有方法在框架里能复现。
  - 最关键的一项没写：摘要和 comment 都没说代码开源。框架论文的价值主要来自发布，按「evidence that is not stated (scale, baselines, release) counts as absent」，「released weights/data/code」这一项算没有。摘要里和发布最接近的是「built upon LLaMA-Factory」「drop-in replacement for standard LLM training」「reproducible infrastructure」，都不是发布声明。
  - 照评分表：「A sound method or benchmark with standard baselines and a few models, gains of the expected size」对应 0.55–0.69，本篇在这一档的下沿，是**规则的正确执行**。和 dLLM 一样，评分表没有框架这一类（见上一节的 13 篇统计）。
  - 和 dLLM 比：DataFlex 的实验证据更多（三个具名模型、两个 token 规模、MMLU 和困惑度），dLLM 一个数字都没有，但 dLLM 写了「open-source framework」、comment 有代码链接、发布了 checkpoint，分数高 0.07。我推测差别主要来自是否写明发布，依据是两篇在其余权重项上都只有「reusable」一项，而发布是唯一一项一篇有、一篇没有的。两篇在不同的子批次（dLLM 在 02-26 的 b3，DataFlex 在 03-27 的 b2），不是同一个 agent 打的分，所以这个推测不能完全排除 agent 之间的差异。
  - 我推测读者看重它是因为它可以直接接进 LLaMA-Factory 的训练流程，依据是摘要里的「fully compatible with the original training workflow」「drop-in replacement」。作者（Hao Liang、Zhengyang Zhao 等）打标签时看不到。
- **诊断（出刊机制）**：
  - **方向配额轮不到它**。`select.py` 先给每个方向最高的一篇保底，但最多占一半名额（15 // 2 = 7）。本批有 10 个非 Z 方向，按各自最高分排序，前 7 个是 A、D、E、F、C、G、H；I（0.62）、J（0.60）、B（0.55）没有保底。I 和 J 靠分数进了，B 只有本篇一篇、分数最低，所以 B 方向在这一期一篇都没有。这不是异常：24 个 llm 池子里有 23 个出现过「某方向一篇都没入选」，共 52 次，这些方向的最高分在 0.45–0.62 之间，D（长上下文）占 16 次。
  - **HF / HN 补充论文占了 9 个名额**。本批相关论文里有 17 篇补充论文，11 篇 ≥0.55；入选的 15 篇里 9 篇是补充论文（前 6 名全是），是 24 个 llm 池子里最多的一次（24 个池子入选的 360 篇里补充论文 75 篇，每期中位数 2.5 篇）。只算本批 arXiv 论文，本篇排第 13，在前 15 里。
  - 两种改法都试过：把方向配额放开到所有方向（`cap // 2` 改成 `cap`），本篇能进，但 24 个池子共要换进 52 篇（最低 0.45），换出的都是 0.55–0.64 的论文，误伤大于收益；把补充论文限制在 5 篇以内，本批换进 2603.26233、2603.26380、2603.26663、2604.08571 四篇，2603.26380 是 0.55 同分里的第一篇，本篇前面还有 2603.26323 和 2603.26846，名额在它之前就用完了，还是进不去。所以不建议为它改出刊机制。
- **对比（同批次排在它前面或同分的）**：
  - 2603.26535 PAPO（F，0.58，第 15 名，最后一个入选）：comment「EMNLP 2026 Main Conference」，「Experiments across multiple model scales and six benchmarks」「reaching 51.3% vs.\ 46.3% on OlympiadBench」。有具体数字和会议，是一个 GRPO 的小改进，高 0.03 进了。
  - 2603.26663 Weight Tying Biases Token Embeddings Towards the Output Space（H，0.56）：没有规模和数字，有一个机制性的发现（「tied embedding matrices align more closely with output (unembedding) matrices」）。高 0.01。
  - 同分 0.55 的 2603.26380 Switch Attention（C）：comment「EMNLP 2026 main」，「twenty-three benchmark datasets」，没有数字和代码，在池子顺序上排在本篇前面。说明在 0.55 这一层，带会议录用的方法论文和没写发布的框架论文没被区分开。
- **新规则（PR #82）下**：S1–S5 都不适用，分数不变。上一节建议的 S8 要求写明发布，本篇也不命中。P7：本池 8 个子批次没有命中（≥8 个标签的子批次里单个分数占比最高 0.19，在 b2 和 b6；b7 只有 7 个标签，不检查）。本篇在 b2（池子第 168 篇），b2 的 9 个 llm 标签最高 0.58，本篇和另一篇 0.55 并列第 2。
- **建议**：
  1. 不改打分规则。缺的是发布声明，放宽「没写的算没有」会让所有自称框架的论文都受益。
  2. 不改出刊机制，理由见上面的两次模拟。
  3. 这类论文在日常运行里只能靠读者 boost（它在「其他相关」里，有 boost 按钮），回顾刊用 `--must`。

### 2604.03128 Self-Distilled RLVR（批次 2026-04-03）——低于切线：摘要没有模型、数字、基线和代码，comment 只有「Work in progress」，按「没写的算没有」落在 0.55；要到 0.62 才进前 15

- **标签**：F（强化学习与推理），score 0.55，`star_candidate` false。cats 为 cs.LG（主）、cs.CL；comment「Work in progress」；`code` 为空，摘要里也没有代码链接；`affiliation` 为空。只有 llm 一个标签。title_zh「自蒸馏RLVR」，summary_zh「让同一模型借助参考答案等特权信息当教师，把在线自蒸馏与RLVR结合。」这句写的是 OPSD（摘要里被本文否定的做法）加上 RLVR，没写本文的结论「learning signals solely derived from the privileged teacher result in severe information leakage and unstable long-term training」，也没写 RLSD 的分工（自蒸馏只定更新幅度，RLVR 定更新方向）。
- **论文池里的版本**：comment 没有录用信息，回顾入库没有带进当天不存在的信号。
- **排名**：
  - llm 标签 130 篇，相关（≥0.45）113 篇，19 个不同分数。高于 0.55 的有 41 篇，所以按分数并列算是第 42 名；0.55 有 14 篇并列（第 42–55 名），本篇在池子第 39 位，是并列里的第 4 个，实际排序第 45。
  - 纯按分数第 15 名（切线）0.62，**0.62 有 9 篇并列（第 9–17 名）**，实际入选的最低分是 0.62。
  - 按 `select.py` 的配额，前 7 个名额给了 F、E、D、A、J、H、G 七个方向各自最高的一篇，F 的名额给了 0.80 的 GrandCode。按 `select.py` 重算本篇换分数后的结果：打成 F 或 E 都要 **0.62 才进**（池子第 39 位排在 0.62 并列的大多数论文前面），0.61 不进。离前 15 差 0.07。
  - HF 补充论文占了 15 个名额里的 6 个（2604.01193、2604.02007、2604.00073、2604.01168、2604.01220、2604.00025）。把补充论文全部去掉重算，切线降到 0.60，本篇仍然不进，所以不是补充论文挤掉的。
  - 本批 llm 的 `star_candidate` 有 2 篇：GrandCode（F 0.80）和 HF 补充的 2604.01193 Embarrassingly Simple Self-Distillation（E 0.76）。
- **本批 llm 各方向最高分**：F 0.80（GrandCode）、E 0.76（SSD，HF 补充）、D 0.70、A 0.67（JoyAI-LLM Flash）、J 0.66、H 0.66、G 0.64（HF 补充）、C 0.62（HF 补充）、I 0.62（HF 补充）。
- **热度**：`src` 只有 `arxiv`；历史批次没有热度快照，`origin/main` 上的 4 份快照（11-26 至 11-30）里也没有它，排序只按分数。
- **诊断**：
  - 摘要里没有一个可以核对的证据。全文没有数字、没有模型名和规模、没有点名的基线和榜单，结果只有一句「achieving a higher convergence ceiling and superior training stability」。scope 写明「Score from what the abstract and comment actually state; evidence that is not stated (scale, baselines, release) counts as absent」，所以「scale and rigour」「released weights/data/code」「strong baselines」全部按没有算，只对得上 0.55–0.69 一档的「A sound method or benchmark with standard baselines and a few models」，而且连「a few models」也没写。0.55 是**规则的正确执行**，属于汇总的原因 1，情况和 GDPO、Scientific Taste 相同。
  - 同批数据也是这个规律：llm 相关 113 篇里摘要不含任何数字的有 24 篇，最高 0.64（2604.00073 Terminal Agents，comment 有 TMLR 录用、代码和数据链接），其次两篇 0.62（2604.03058 带「COLM 2026」，2604.01220 Universal YOCO 带 YOCO 系列名）。没有数字的论文要靠 comment 里的录用、代码或可认出的系列名才过 0.60；本篇三样都没有，comment 的「Work in progress」反而说明还没完成。我推测这条 comment 也让 agent 往下压了一点，依据只有同批另一篇写「Work in Progress」的 2604.00626（OPD 综述，0.42），它是综述，不能单独说明问题。
  - 摘要最有分量的是一个关于当时流行做法的否定结论：OPSD 只用特权教师的信号会「severe information leakage and unstable long-term training」。这对应权重项「findings that change common beliefs」，但 0.70–0.84 一档的「a careful analysis whose conclusion is not what people assume」要有支撑的规模，0.85 一档要「backed by many models and released artifacts」，摘要都没给。summary_zh 把本文写成了它否定的那种做法，说明 agent 至少在写摘要时没有抓住这个结论。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Chenxu Yang、Chuanyu Qin、Qingyi Si 等，打标签时看不到。我推测这篇的分量来自时机：on-policy 自蒸馏在 2026 年初是热门方向，本篇较早指出它的信息泄漏问题并给出与 RLVR 的分工。依据只有读者把它列为全年重要论文和同批 SSD 的高分（同一话题的热度），池子里没有本篇的热度数据。
- **对比（同批次排在它前面或同分的）**：
  - 2604.01193 Embarrassingly Simple Self-Distillation Improves Code Generation（E，0.76，`star_candidate`，HF 补充）：同属自蒸馏话题。「SSD improves Qwen3-30B-Instruct from 42.4% to 55.3% pass@1 on LiveCodeBench v6」「generalizes across Qwen and Llama models at 4B, 8B, and 30B scale」「Our code is available at https://github.com/apple/ml-ssd」。点名的模型、三档规模、数字、代码都有，高 0.21。话题相同，差别全在摘要写出的证据。
  - 2604.02967 FoE（F，0.60，同方向）：同样声称推翻通行看法（「This observation challenges widely accepted test-time scaling laws」），但写了「five benchmarks and six backbone models」「outperforms eight competitive baselines」「performance gains of up to 19.0% while reducing token consumption by 37.7% ~ 70.4%」。有规模和数字，也只到 0.60，仍低于切线。说明即使本篇摘要补上一般的数字，F 方向在这一批也很难过 0.62。
  - 2604.02795 Rubrics to Tokens（F，0.56）和 2604.02766 Random Is Hard to Beat（E，0.56）：同为 E、F 方向摘要不含数字的论文，后者还有代码链接，分数和本篇只差 0.01。本篇在同类论文里没有被压得更低。
- **#82 新规则**：不变。S1（对已部署产品的攻击）、S3（具名产品的线上 A/B）不适用。S2 的例外要求「a genuinely new architecture or reasoning paradigm」并「sets a new record … on a public, hard leaderboard and releases code」，RLSD 是训练信号的组合，摘要没有榜单也没有代码，不命中。classify.md 新增的跨主题一句不适用。
- **P7（分数分布检查）**：本池 506 篇按池子顺序切成 8 个子批次，每批 17–56 个标签、11–18 个不同分数，出现最多的一个分数最多占 23%。本篇所在的 b0 有 48 个标签、14 个不同分数，最多的一个分数占 17%。**没有命中**。
- **建议**：不改打分规则。
  - 考察过一条：「E、F 方向指出一个点名的流行训练范式有缺陷并给出修正」可以加分。误伤检查（2026-04-03，llm 相关 113 篇）：E、F 方向摘要里同时出现流行范式名（GRPO、RLVR、DPO、OPD、自蒸馏、CoT、test-time scaling）和「popular / widely accepted / has become / surprising」一类说法的有 4 篇，其中声称否定通行做法的是本篇、FoE、Random Is Hard to Beat 三篇。只看摘要分不出哪一篇以后会被采用，和 GDPO 一节建议 2 的结论相同，不建议。
  - 这类摘要笼统、价值靠话题时机的论文，日常运行里靠热点保送和读者 boost，回顾刊用 `--must`。
  - summary_zh 把被否定的做法写成了本文的方法，比「只写做了什么、不写结论」更进一步，支持 P8。

### 2604.07729 Emotion Concepts and their Function in a Large Language Model（批次 2026-04-09）——打分正确，但 0.82 不是摘要证据给的：没有一个数字，只有一个模型；抬分的是「研究对象是当前前沿闭源模型」和「结论关系到失准行为」，原因 10 要改写

- **标签**：H（可解释性与机制分析），score 0.82，`star_candidate` true，star_why「因果证明情绪表征影响失准行为」。cats 为 cs.AI（主）、cs.CL；comment 为空，没有代码链接，`affiliation` 为空（摘要里没写 Anthropic，agent 照 classify.md 没有填）。summary_zh「在 Claude Sonnet 4.5 中找到情绪概念的内部表征，并证明其会因果影响偏好与奖励黑客、勒索、谄媚等失准行为。」写出了结论。
- **排名**：llm 标签 117 篇、相关 98 篇中第 1；第 2 名 0.68（2604.08477 SUPERNOVA），切线 0.60。本批唯一的 `star_candidate`。
- **热度**：`src` 只有 `arxiv`。
- **摘要给了什么**：研究对象点名「We investigate why this is the case in Claude Sonnet 4.5」；结论是因果性的并且关系到对齐：「these representations causally influence the LLM's outputs, including Claude's preferences and its rate of exhibiting misaligned behaviors such as reward hacking, blackmail, and sycophancy」。**没有一个数字**，只有一个模型，没有代码，没有 comment。按评分表的证据项，「scale and rigour」「multiple seeds/benchmarks」「released weights/data/code」都按没有算。
- **出处能不能从摘要认出**：能。摘要分析的是 Claude Sonnet 4.5 的内部表征，只有模型所属的实验室才能做；「technical reports from major labs」这一项我推测按这个推断起了作用。但只有出处不够：同为 Anthropic 对自家 Claude 做的机制分析，2601.04480 When Models Manipulate Manifolds（2026-01-08，H，0.63）写了「we mechanistically investigate how Claude 3.5 Haiku accomplishes one such task: linebreaking」「We validate our findings through causal interventions」，同样有因果干预、同样没有数字，只到 0.63。两篇的差别在结论关系到什么：换行计数是一个窄任务，本篇关系到奖励黑客、勒索、谄媚这些对齐问题。
- **和证据更多的分析类论文对比**：
  - 2604.04064 Extracting and Steering Emotion Representations in Small Language Models（2026-04-06，H，0.52）：同一话题，摘要自己说是在追问「the internal emotion representations recently discovered in frontier models」。证据比本篇多得多：「evaluating 9 models across 5 architectural families」「Mann-Whitney p = 0.007」「92% success rate, 37/40 scenarios」，还写了 Qwen 的跨语言安全问题。分数低 0.30，评分表的「small models only」把它压到 0.45–0.54。
  - 2603.05488 Reasoning Theater（2026-03-05，H，0.68）：「two large models (DeepSeek-R1 671B & GPT-OSS 120B)」「reduces tokens by up to 80% on MMLU」，规模和数字都有，结论也和通行看法相反，0.68。
  - 2602.14080 Empty Shelves（2026-02-16，I，0.66）：13 个模型、点名 GPT-5 和 Gemini-3、有数字、明确推翻通行解释，0.66（见该节）。
- **原因 10 怎么修正**：统计结论仍然成立，但「分析类方向很难到 0.70」的说法要改成「H、I、J 能不能过 0.70 主要看结论是否关系到当前前沿模型的安全或真实风险，和摘要写了多少证据关系不大」。依据：26 个现行规则池子（2026-11-23 至 11-25 三个 v1 池子除外）里 llm 的 H、I、J 相关 1,308 篇（H 236、I 557、J 515），≥0.70 只有 8 篇（J 6、I 1、H 1），本篇是 H 方向唯一的一篇。这 8 篇里 7 篇的结论落在前沿模型或已部署产品的安全、风险上：Constitutional Classifiers++（J 0.82，生产流量）、本篇（H 0.82，Claude Sonnet 4.5 的失准行为）、2603.20957 Alignment Whack-a-Mole（04-08，J 0.78，「cause GPT-4o, Gemini-2.5-Pro, and DeepSeek-V3.1 to reproduce up to 85-90\% of held-out copyrighted books」，comment 带 COLM Oral Spotlight）、Boundary Point Jailbreaking（J 0.74，攻破 GPT-5 输入分类器）、2603.12277 Prompt Injection as Role Confusion（02-23，J 0.72，「60% attack success against frontier models」，comment「ICML 2026」）、2602.23329 LLM Novice Uplift（02-26，J 0.72，生物两用风险的人类实验）、Obfuscation Atlas（J 0.70）；剩下一篇是 FrontierScience（I 0.76，前沿模型的新基准）。这里面有没有数字都有（本篇、Obfuscation Atlas 没有），而证据多、结论不涉及安全的 Empty Shelves、Reasoning Theater、2604.04064 都停在 0.68 以下。所以原因 10 的问题不只是分析类论文被 0.55–0.69 一档锚住，还有反方向：结论涉及前沿模型安全时，没有数字也能到 0.82。0.70–0.84 一档的「a careful analysis whose conclusion is not what people assume」在 1,308 篇里仍然没有单独把一篇不涉及安全的分析抬过 0.70。
- **这篇的分数对不对**：对读者是对的（读者点名了它），按条文偏高。我不建议为它改规则：把本篇压回 0.70 以下的规则（例如「只有一个模型、没有数字的分析不过 0.70」）在 26 个池子里会同时压下本篇和 Obfuscation Atlas，两篇都是读者点名的论文。
- **#82 新规则、P7**：S1 要「an attack or vulnerability demonstrated on deployed frontier products」，本篇不是攻击，不适用；S2、S3 不适用；分数不变。本池 554 篇切成 9 个子批次，出现最多的一个分数最多占 30%（b1）；本篇所在的 b5 有 39 个标签、14 个不同分数。没有命中。

### 2604.12374 Nemotron 3 Super: Open, Efficient Mixture-of-Experts Hybrid Mamba-Transformer Model for Agentic Reasoning（批次 2026-04-14）——打分正确；ai-infra 0.60 也合乎评分表，可作 DeepSeek-V4 的对照

- **标签**：llm A 0.92，`star_candidate` true，star_why「开放的 120B 混合 Mamba MoE，NVFP4 预训练」；ai-infra E（量化与高效推理）0.60。cats 为 cs.LG（主）、cs.AI、cs.CL；comment 为空；`affiliation` 为 NVIDIA（从标题的「Nemotron」认出）。
- **排名**：llm 标签 140 篇、相关 121 篇中第 1，第 2 名 0.72（2604.13016），切线 0.62。ai-infra 相关 39 篇中第 5，0.60 有 4 篇（同分第 2），切线 0.55；本批 ai-infra 第 1 是上面提到的 Alps 训练报告（0.76）。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：llm 一侧，摘要写了「120 billion (active 12 billion)」「pre-trained … on 25 trillion tokens」「base, post-trained, and quantized checkpoints, are open-sourced on HuggingFace」，正对顶档。ai-infra 一侧，「the first model in the Nemotron 3 family to 1) be pre-trained in NVFP4」「include MTP layers for inference acceleration through native speculative decoding」「up to 2.2x and 7.5x higher inference throughput compared to GPT-OSS-120B and Qwen3.5-122B」是测出来的吞吐倍数，对照是别家的具名模型，比 DeepSeek-V4 只和自家前代比 FLOPs、KV cache 多一层证据，所以高 0.08；仍没写 GPU 和推理框架，停在 0.55–0.69 一档中间。
- **#82 新规则、P7**：不变。本池 613 篇切成 10 个子批次，出现最多的一个分数最多占 24%（b8）；本篇所在的 b3 有 44 个标签、14 个不同分数，最多的占 20%。没有命中。
- **建议**：不改。summary_zh「介绍 120B（激活 12B）混合 Mamba-Attention MoE 模型的 NVFP4 预训练、后训练与量化。」没写 2.2 倍、7.5 倍吞吐，支持 P8。S10 若采纳，本篇 ai-infra 会到 0.62–0.68。

### 2606.19348 DeepSeek-V4: Towards Highly Efficient Million-Token Context Intelligence（批次 2026-04-27）——llm 打分正确；ai-infra 0.52 是按 AI Infra 评分表打的分：摘要里能算作系统证据的只有和自家前代比的 FLOPs、KV cache 比例，它在 9 篇同分里靠池子顺序排第 15，正好在切线上

- **标签**：llm A（技术报告与模型发布）0.95，`star_candidate` true，star_why「头部实验室旗舰 MoE 报告，百万上下文」；ai-infra B（推理服务）0.52，`star_candidate` false。cats 为 cs.CL（主）、cs.AI；comment 为空，没有录用信息；`code` 为空（摘要里有 HuggingFace 权重链接）；`affiliation` 为 DeepSeek（从标题认出，摘要和 comment 都没写机构）。summary_zh「DeepSeek-V4 预览版含 1.6T 与 284B 两个 MoE 模型，采用混合压缩注意力、mHC 与 Muon，支持 100 万 token 上下文。」，没写「27% FLOPs、10% KV cache」。
- **llm 侧（打分正确）**：标签 180 篇、相关 137 篇中第 1，第 2 名是 2604.23747 SFT-then-RL（F，0.77），切线 0.58。摘要把顶档要的东西都写了：「DeepSeek-V4-Pro with 1.6T parameters (49B activated) and DeepSeek-V4-Flash with 284B parameters」「pre-train both models on more than 32T diverse and high-quality tokens」「redefines the state-of-the-art for open models」和权重链接，正对 0.85–1.00 一档的「A flagship model's technical report from a major lab」。和 Kimi K3、GLM-5 一样，这类论文的规则没有歧义。
- **ai-infra 排名**：标签 57 篇、相关 39 篇、13 个不同分数。0.52 有 9 篇（相关里第 12–20 名），本篇在同分里排第 4，总名次第 15。按 `select.py` 重算：方向配额给了 A、D、C、B、I、F、H 七个方向（F、H 的名额是同为 0.52 的 Salca 和 AgenticCache），补位的 8 个名额最后一个落在本篇。**它是本期最后一篇入选的论文，靠的是池子顺序**：cats 带 cs.CL、cs.AI，排在第一组；同分的 2604.23647、ClusterFusion++、Tessera、MatchRDMA、Multi-Plane HyperX 排在它后面，被折叠。
- **本批 ai-infra 各方向最高分**：A 0.68（2604.24073 FreeScale、2604.23838 JigsawRL）、D 0.66（2604.23466 CUDA Tile 评测）、C 0.62、B 0.62、I 0.55、F 0.52、H 0.52、E 0.48。没有 `star_candidate`。
- **热度**：`src` 只有 `arxiv`；历史批次没有热度快照。
- **诊断**：
  - AI Infra 的评分表按摘要里的系统证据计分：「measured on real hardware at meaningful scale (which GPUs, how many, which models); fair baselines (compared against strong mainstream implementations such as vLLM, SGLang …)」。本篇摘要里属于系统一侧的只有一句：「In the one-million-token context setting, DeepSeek-V4-Pro requires only 27% of single-token inference FLOPs and 10% of KV cache compared with DeepSeek-V3.2」。这是 FLOPs 和显存占用的比例，不是在硬件上测的延迟或吞吐；对照是自家前代模型；没有 GPU、没有推理框架。对上的正是 0.45–0.54 一档的「Single-GPU or single-model evaluation, self-built or outdated baselines」。0.52 是规则的正确执行。
  - 评分表里没有「出处」这一项。llm 的权重项写着「technical reports from major labs」，AI Infra 的没有对应的写法，0.85 一档的「A system running in production at a major lab or cloud」要求论文的研究对象是那个系统。classify.md 写明「Judge each topic independently against its own scope and scoring scale」，所以同一份报告在 llm 拿 0.95、在 ai-infra 拿 0.52 是按设计发生的。这和汇总原因 12 末尾 CUDA Agent 的情况一样：两个主题都打了标签，每个主题只按自己的维度计分。
  - 我推测正文有大量系统内容（混合注意力的 kernel、百万 token 推理、训练基础设施），依据是摘要的「highly efficient in long-context scenarios」「routinely support one-million-token contexts」和后来的 2608.08482 FlashBoot（2026-08-10，ai-infra 0.77）专门在 NVL72 上做 DeepSeek-V4-Pro / Flash 的权重加载。但摘要没有写出这些内容，打标签的 agent 看不到。
  - 同一份报告在 ai-infra 里打不打标签，在各个池子之间也不一致，这更像原因 7。35 个论文池里 llm A 方向 ≥0.70 的技术报告 19 篇，摘要写了系统一侧内容（效率数字、低精度训练、具名的训练 / 推理基础设施）的 11 篇，只有 3 篇打了 ai-infra 标签，分数都在 0.52–0.60：

    | 论文 | llm | ai-infra | 摘要里的系统内容 |
    |---|---|---|---|
    | DeepSeek-V4（04-27） | A 0.95 | B 0.52，第 15 | 27% FLOPs、10% KV cache，对 V3.2 |
    | Nemotron 3 Super（04-14） | A 0.92 | E 0.60，第 5 | NVFP4 预训练、MTP，吞吐是 GPT-OSS-120B 的 2.2 倍、Qwen3.5-122B 的 7.5 倍 |
    | GLM-5（02-17） | A 0.90 | A 0.58，第 3 | 「a new asynchronous reinforcement learning infrastructure」，没有数字 |
    | Kimi K3（07-27） | A 0.95 | 无 | 「infrastructure advances in multiple areas: algorithm-system co-design for KDA, perfectly balanced expert-parallel training …」，没有数字 |
    | MiMo-V2-Flash（01-08） | A 0.86 | 无 | MTP 做投机解码，「2.6x decoding speedup」 |
    | LongCat-Flash-Thinking-2601（01-27） | A 0.80 | 无 | 异步 RL 框架 DORA，「over 10,000 environments」 |
    | Step 3.5 Flash（02-11） | A 0.82 | 无 | 3:1 滑窗注意力、MTP-3「to reduce the latency and cost」，没有数字 |
    | Intern-S1-Pro、Macaron-V1、Motif 3、Beam | A 0.72–0.78 | 无 | 具名的 XTuner / LMDeploy、MinT、MXFP8、FP8/NVFP4 + 投机解码等，没有数字 |

    原因在 scope 的相关性定义：「TRUE when the paper's OWN research object is the systems side of AI」，FALSE 里有「papers about model accuracy/capabilities with no systems or efficiency contribution」。技术报告的研究对象是模型，但带有效率贡献，两句都能套上，agent 各自判断。
- **对比**：
  - 2604.12973 An Engineering Journey Training Large Language Models at Scale on Alps（2026-04-14，ai-infra A 0.76，`star_candidate`）：同样是一次大模型训练的报告（70B 的 Apertus），但摘要的主体是基础设施：「on one of Europe's largest systems … powered by NVIDIA GH200 Grace Hopper Superchips」「We detail the challenges encountered in readying HPC infrastructure」。研究对象是训练系统，硬件写明了，所以到 0.76。它和 DeepSeek-V4 的差别在摘要写的是什么，不在出处。
  - 2607.02518 GLM-5 Serving Parameter Tuning for OpenClaw（同批，B，0.53）：一份调 GLM-5 推理参数的技术报告，写了「a two-node, sixteen-GPU cluster」、吞吐「from 0.43 to 0.48 req/s」、TTFT「from 8.98 to 6.69 s」。证据是真实部署上测出来的，增益小，比 DeepSeek-V4 高 0.01，在池子里排在它前面。
  - 2604.24647 DepthKV（同批，B，0.52，同分第 1）：层间分配 KV 预算的剪枝方法，「Across multiple models and tasks」，没有模型名和数字。和 DeepSeek-V4 同分，说明在 AI Infra 的表里，一份把 KV cache 压到前代 10% 的旗舰报告和一篇没有数字的 KV 剪枝论文是同一个位置。
- **#82 新规则**：llm 不变（已是 0.95）。ai-infra 的 S4（编译器一档）不适用，分数不变。
- **P7**：本池 871 篇切成 14 个子批次，出现最多的一个分数最多占 22%（b6）；本篇所在的 b5 有 39 个标签、18 个不同分数，最多的占 15%。没有命中。
- **建议**：
  1. ⭐ 不受影响。AI Infra 的 ⭐ 前提是「the paper's main contribution addresses a core AI-infra problem」，技术报告的主要贡献是模型，即使分数更高也过不了前提；本篇在同一天的 llm 期是头条 ⭐。损失只在 ai-infra 期的位置：它落在切线上，池子顺序稍有变化（比如 cats 只有 cs.LG）就会被折叠。
  2. 可选（S10）：在 AI Infra 的 scope 里写明技术报告怎么处理：「A major lab's flagship model report whose abstract quantifies a system-side result (inference FLOPs, KV-cache, throughput or decoding speed against a named model, or low-precision pre-training) is relevant; score it 0.62–0.68 and never set `star_candidate` (the ⭐ prerequisite is not met)」。这样既定下了打不打标签，又让本篇稳进 ai-infra 期的前半。
     - 误伤检查（35 个池子，llm A ≥0.70 的 19 篇报告）：同时满足「头部实验室旗舰」（按 llm ≥0.85 算）和「摘要量化了系统一侧结果」的是 DeepSeek-V4、Nemotron 3 Super、MiMo-V2-Flash 3 篇。DeepSeek-V4 0.52 → 0.62–0.68，第 15 → 第 4–9；Nemotron 0.60 → 0.62–0.68，第 5 → 第 2–4；MiMo-V2-Flash 新增标签，2026-01-08 的 ai-infra 相关 19 篇，它进前 5，挤出一篇 0.47。Kimi K3 的「2.5x improvement in overall scaling efficiency」是模型一侧的训练效率，GLM-5、LongCat、Step 3.5 Flash、Beam 等 8 篇只写了基础设施的名字或「reduce the latency」，没有数字，按条件都不命中。每个池子最多多 1 篇。
     - 局限：「头部实验室」要 agent 从标题和 comment 判断，和 llm 的「technical reports from major labs」是同一个判断，原因 5 说过它覆盖不全（Engram 认不出 DeepSeek）。如果 agent 把 Motif 3、Beam 这类 0.70–0.80 的报告也算进来，命中会多一些，它们的摘要都没有数字，按条件不应命中。
     - 不做也可以接受：本篇在 llm 期是头条，读者两个每日主题都看。我倾向于把 S10 列为可选、排在 S4、S8 之后。
  3. summary_zh 漏写了「27% FLOPs、10% KV cache」，支持 P8。

### 2605.00768 Characterizing the Expressivity of Local Attention in Transformers（批次 2026-05-01）——低于切线：纯理论论文，评分表只按实验规模计分，形式化证明不算证据；36 篇带证明的架构 / 机制论文没有一篇到 0.60

- **标签**：C（架构），score 0.48，`star_candidate` false。cats 只有 cs.CL；comment「ACL 2026」；没有代码链接，`affiliation` 为空。summary_zh 是「从理论上刻画限制在有界窗口的局部注意力的表达能力」，只写了做什么，没写结论（全局和局部互不包含、混合后严格更强），是 P8 的又一例。
- **规则版本**：旧规则（llm v4）。论文池在 #82 之前合并（2026-12-01 08:17 UTC）。按新规则也不会变：S2 的例外要求「not a variant of existing Transformer / attention designs」且在公开榜单上刷新记录，本篇两条都不满足。
- **排名**：相关 67 篇中第 53；0.48 有 5 篇并列，本篇在其中排第 1。切线（第 15 名）0.58，差 0.10。C 方向 4 篇（0.58、0.52、0.50、0.48），方向名额给了 C 里最高的 2605.00161 Consistent Diffusion Language Models（0.58，按分排第 18，靠方向名额进前 15）。按分数要到 0.58 才能和 6 篇 0.58 同分（按池子顺序会排第 13），到 0.60 排第 11。
- **热度**：历史批次，`src` 只有 `arxiv`；热度快照从 2026-11-26 才开始，所有快照里都没有它，排序只按分。
- **诊断**：
  - 摘要的证据全部是理论：「We provide a formal account of this phenomenon in terms of recognizer expressivity」「We additionally prove that adding local attention introduces a second temporal operator, strictly enlarging the class of recognizable regular languages」「global and local attention are expressively complementary」。实验只有一句：「Experiments on formal language recognition and natural language modeling corroborate the theory」，没有模型规模、数据集名和数字。
  - 对照评分表的权重项「scale and rigour (real models at meaningful size, multiple seeds/benchmarks, strong baselines); released weights/data/code; technical reports from major labs; … findings that change common beliefs; clear, reusable recipes」，加上「evidence that is not stated (scale, baselines, release) counts as absent」，能计分的只有「findings that change common beliefs」一项的边缘：摘要说局部注意力「has also been found to improve model quality, a phenomenon that has so far lacked a satisfactory explanation」，它给出的是一个解释，不是推翻通行看法。按规则落在 0.45–0.54 一档的「One model family or one benchmark, small models only」，0.48 是**规则的正确执行**。评分表没有一项是「证明」，0.20–0.44 一档的「surveys and position papers without new evidence」又不适用（证明是新证据），所以 agent 只能把它放在相关的最低一档附近。
  - 我推测读者看重它，是因为局部 / 滑动窗口注意力和全局注意力交替的混合结构已经用在当前的开源模型里，这篇给出了为什么混合有效的形式化解释。摘要没有点出这层联系（只说「One common variant of attention is called local attention」），打标签的 agent 看不到。这是原因 5（重要性来自摘要之外）。
  - comment 的「ACL 2026」是回顾入库拿到的最新版本；arXiv v1 提交于 2026-05-01，当天大概率还没有这条。LLM 的评分表不把会议录用当权重项（search-rec 的才有「strong venue acceptance in comment」），这条信息没有抬分，和汇总里「录用信息没有被系统地用来加分」一致。
  - 已发布那一期的精读也支持不该给到 0.75：严格分离只在不加位置编码、注意力不看自身的设定下成立；理论解释的是窗口为 1 的头，按这套理论大窗口反而更弱，**没有解释实际使用的几千 token 滑动窗口为什么有用**；自然语言实验是 WikiText-2 上 GPT-2 small 规模、困惑度 160–300，没有给运行次数。读者要的是「混合为什么有效」的形式化回答，这在 0.58–0.62 的位置进入入选就够了。
- **对比（同批次排在它前面的）**：
  - 2605.00161 Consistent Diffusion Language Models（C，0.58，ICML 2026）：同方向，理论框架（「recovers masked diffusion, continuous consistency models … as analytic limits」）加实验结论「establishes a new state of the art on both conditional and unconditional text-generation, consistently outperforming strong base discrete diffusion models」。有 SOTA 和强基线的说法，所以比本篇高 0.10。
  - 2605.00206 State Stream Transformer V2（C，0.52）：「Co-trained into an existing 27B backbone」「61.11% on out-of-distribution GPQA-Diamond, a +15.15 point gain」。有规模和数字，但只用 GSM8K 小数据、靠 oracle 路由，停在 0.52。
  - 2605.00195 Diversity in Large Language Models under Supervised Fine-Tuning（E，0.60）：同样「Motivated by our theoretical analysis」，但有方法（TOFU loss）和「Across multiple models and benchmarks」。理论加多模型实验比纯理论高 0.12。
- **跨批次的同类论文**（37 个现行规则池子，不含 v1 的 11-23 至 11-25）：
  - 专门研究序列架构表达能力 / 理论能力的 6 篇都低于切线：2601.19467 On the Expressiveness of State Space Models via Temporal Logics（0.40，低于 `min_score`，和本篇是同一套时序逻辑框架）、2603.25860 On the Expressive Power of Transformers for Contextual Relations（0.30）、2603.05573 Why Depth Matters in Parallelizable Sequence Models（0.45）、2608.09558 Training-Free Universal Approximation by Prompting Random Transformers（0.45）、2603.11487 Attention Sinks Are Provably Necessary（H，0.49）和本篇（0.48）。
  - 按关键词粗筛（摘要含 prove / theorem / we characterize），LLM 的 C、D、H 方向共 36 篇，分数 0.30–0.58，中位数 0.50，7 篇低于 0.45，没有一篇到 0.60。
  - 唯一的高分例外是 2604.03444 Olmo Hybrid: From Theory to Practice and Back（C，0.82）：理论是「hybrid models … can express tasks beyond both」，高分来自「we train Olmo Hybrid, a 7B-parameter model largely comparable to Olmo 3 7B」。理论本身不计分，7B 的受控对比才计分。这正是原因 3 说的「只有在大规模、强基线下才拿得到高分」，从新架构扩展到了理论论文。
- **建议**：
  1. （可选，S11）在 LLM scope 的打分说明加一句：「对当前 LLM 实际使用的结构组件（注意力变体、局部 / 滑动窗口注意力、归一化、位置编码、状态空间层）给出形式化结果、用它解释一个实践中观察到的现象，并在自然语言建模上验证了预测：不套用『small models only』，可给 0.58–0.62」。0.60 在 2026-05-01 排第 11，进前 15；不到 `star_candidate`。
     - 误伤检查（37 个现行规则池子，上面 36 篇带证明的 C/D/H 论文，加上其中没有的 2 篇表达能力论文，共 38 篇）：要求「解释实践中的现象」和「自然语言建模上的验证」两条都写在摘要里，命中 3 篇：本篇；2601.19208 How Do Transformers Learn to Associate Tokens（H，0.55 → 0.60，ICLR 2026，「Experiments on real-world LLMs demonstrate that our theoretical weight characterizations closely match the learned weights」，2026-01-27 从第 26 升到第 9，进前 15）；2608.09417 Why Post-Norm Transformers Collapse（C，0.52 → 0.60，「48-layer decoder-only Transformers trained on C4」，2026-08-10 升到第 28，仍在切线外）。不命中的：Attention Sinks（只有合成任务）、2604.05217 On the Geometry of Positional Encodings（实验是 BERT 上的 SST-2 / IMDB 分类，不是语言建模）、SSM 时序逻辑和 Contextual Relations（没有实验）。所以这条规则在 37 个池子里改变 2 期的入选，各多进 1 篇，多进的 2601.19208 也是有真实模型验证的机制论文，我不认为是误报。
     - 风险：「解释实践中的现象」要靠 agent 判断，理论论文的摘要几乎都会这样写动机。把「在自然语言建模上验证」作为可核对的硬条件，能挡掉只有合成任务的论文。
  2. 不改分数的做法：这类论文价值不在证据规模，主要靠读者 boost 和回顾刊的 `--must`。本篇已经这样处理。

### 2605.02087 Model Spec Midtraining: Improving How Alignment Training Generalizes（批次 2026-05-04）——本批第 1（单独 0.73），按规则打分正确：只有一个模型、没有发布，差 0.02 没到 `star_candidate`

- **标签**：E（后训练与对齐），score 0.73，`star_candidate` false。cats 只有 cs.AI；comment 为空；没有代码链接，`affiliation` 为空。summary_zh「对齐微调前先用讨论Model Spec的合成文档训练，Qwen3-32B错位率由54%降到7%」，写了结论和数字。
- **规则版本**：新规则（llm v5）。
- **排名**：相关 149 篇中第 1，0.73 只有它一篇；切线（第 15 名）0.62。本批 LLM **没有一篇 ≥0.75**，`star_candidate` 为 0 篇，所以出刊时 `star hints` 为空。E 方向 12 篇，第二高只有 0.57。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它，排序只按分。
- **诊断**：
  - 摘要命中 0.70–0.84 一档的两种 Typical paper 各一半。「A reusable training … recipe」：MSM 是一个可复用的训练阶段（「after pre-training but before alignment fine-tuning, we train models on synthetic documents discussing their Model Spec」）。「a careful analysis whose conclusion is not what people assume」：奶酪偏好的例子（「a model fine-tuned only to express certain cheese preferences … generalizes to broadly pro-America values when we apply MSM with a spec attributing those preferences to pro-America values」），以及「explaining the values underlying rules improves generalization」。
  - 缺的是同一档的另一半：「shown on several current models at real size with strong baselines and released code or weights」。摘要只点名一个模型（「Qwen3-32B: 54% to 7%」），只有一个对照（「beating a deliberative alignment baseline (14%)」），没写发布。按「evidence that is not stated … counts as absent」，0.73 落在 0.70–0.84 的下部，是**规则的正确执行**。这是原因 1：写了规模和对照到 0.70–0.74，要过 0.75 还要多模型或发布。
  - E 方向本来就很难过 0.75：37 个现行规则池子里 E 方向相关 328 篇，≥0.70 只有 6 篇，≥0.75 只有 1 篇（2604.01193 Embarrassingly Simple Self-Distillation，0.76）。
  - 我推测读者看重它，是因为它直接回应前沿实验室按 Model Spec / Constitution 做对齐的实际做法（摘要第一句「Some frontier AI developers aim to align language models to a Model Spec or Constitution」），而且结论落在 agentic misalignment 上。这和原因 10 相近：结论关系到前沿模型安全的分析类论文更容易拿高分；但它归在 E 方向，又只有开源的 Qwen3-32B，没有点名前沿产品，所以没有像 Emotion Concepts 那样被抬过 0.75。摘要没有作者，出处无从判断（原因 5）。
  - 本批第二名也停在同一处，说明这一批的 0.75 线卡的是「多模型 + 发布」：2605.01188 Compute Optimal Tokenization（B，0.72）「We train 988 latent tokenized models (BLT) ranging from 50M to 7B parameters」，结论直接修正 Kaplan / Hoffmann 的做法（「model parameter counts scale proportionally to data size measured in bytes, not in tokens as commonly perceived」），模型数很多，但同样没写发布。0.85 档「backed by many models and released artifacts」它只满足前一半。
- **对比（同批次排在它后面的）**：
  - 2605.01188 Compute Optimal Tokenization（B，0.72）：见上。
  - 2605.02269 Towards Understanding Specification Gaming in Reasoning Models（J，0.66）：点名「Grok 4」「Claude models」，有开源（「we build and open source a diverse suite of tasks」），结论是「RL reasoning training substantially increases the rate at which models exploit their specifications」，但摘要没有一个数字，低 0.07。
  - 2605.02105 Sharpness-Aware Pretraining Mitigates Catastrophic Forgetting（B，0.67，「accepted to ICML2026」）：「20M to 150M parameters」，再加「OLMo-2-1B checkpoint reduces forgetting by 31%」。规模小，低 0.06。
- **建议**：不改规则。本篇是本批第 1，一定入选；没有 ⭐ 提名不影响主会话按 ⭐ 标准选它。如果要让它进提名，只能降低「several current models」的要求，这会把大量单模型的后训练论文一起抬上去，不建议。

### 2605.13301 Achieving Gold-Medal-Level Olympiad Reasoning via Simple and Unified Scaling（批次 2026-05-13）——本批第 2（0.72），按规则打分正确：摘要只有一个没点名的 30B-A3B 模型，「金牌水平」没有给分数，没有对照和发布；同方向过 0.75 的论文都写了具名模型和具体分数。补充论文占了本期 6 个名额，把切线从 0.62 抬到 0.64，对本篇没有影响

- **标签**：F（强化学习与推理），score 0.72，`star_candidate` false。cats 为 cs.AI（主）、cs.CL；comment「Technical Report. 77 pages」，没有录用信息；`code` 为空，摘要和 comment 都没写发布；`affiliation` 为空。summary_zh「用逆困惑度课程 SFT、两阶段 RL 和测试时扩展训出 30B-A3B 的 SU-01，达到 IMO 金牌水平。」，和摘要一致，没漏关键信息（摘要本身没有分数）。
- **规则版本**：新规则（llm v5）。S1–S3 都不适用。
- **排名**：标签 262 篇、相关 224 篇、21 个不同分数。本篇第 2：0.72 有 2 篇，本篇在同分里排第 1（另一篇是 2605.12715 Scaling Laws for Mixture Pretraining Under Data Constraints，B）。第 1 名是 2605.13829 Negation Neglect（E，0.77，本批唯一的 `star_candidate`）。切线（第 15 名）0.64。F 方向 27 篇，第二高只有 0.64（HF 补充论文 2605.12474 Reward Hacking in Rubric-Based RL）。本篇靠分数也靠方向名额都稳进前 15，离 `star_candidate` 差 0.03。
- **热度**：历史批次，`src` 只有 `arxiv`，没上 05-12、05-13 的 HF Daily；热度快照从 2026-11-26 才开始，里面没有它，排序只按分。
- **诊断**：
  - 摘要写了做法和规模：「a reverse-perplexity curriculum for SFT … a two-stage RL pipeline that progresses from RL with verifiable rewards to more delicate proof-level RL, and finally boosts solving performance with test-time scaling」「we train a 30B-A3B backbone with SFT on around 340K sub-8K-token trajectories followed by 200 RL steps」。结果只有一句定性的话：「achieving gold-medal-level performance on mathematical and physical olympiad competitions, including IMO 2025/USAMO 2026 and IPhO 2024/2025」。
  - 对照 0.70–0.84 一档的「A reusable training or evaluation recipe shown on several current models at real size with strong baselines and released code or weights」：配方可复用、规模算得上真实，这两项有；「several current models」只有一个，而且没写是哪个基座（只说「a post-trained reasoning backbone」「a 30B-A3B backbone」）；没有一个对照；没写发布。按「evidence that is not stated (scale, baselines, release) counts as absent」，0.72 落在这一档的下部，是**规则的正确执行**。这是原因 1：写了规模能到 0.70–0.74，要过 0.75 还要数字、对照或发布。
  - 「金牌水平」没有换成分数，agent 没法核对。对比同一类论文就能看出差别（见下）：过 0.75 的都写了具体分数和具名的基座模型。我推测如果摘要写出 IMO 2025 的得分（比如「35/42」），或点名基座模型并写明发布权重，本篇会到 0.75–0.78，依据是同方向的 MaxProof 和 Goedel-Architect。
  - comment 写了「Technical Report」，但标题和摘要看不出出自哪个实验室（原因 5）。llm 评分表的「technical reports from major labs」要从模型名或系列名认出处，「SU-01」不是已知的系列名。
- **对比**：
  - 2606.13473 MaxProof（2026-06-11，F，0.78，`star_candidate`，star_why「主流厂商模型达到IMO金牌线，验证器RL配方完整」）：同样是奥赛级证明加测试时扩展，摘要写了「in the MiniMax-M3 series」「merged into a single released M3 model」「reaches 35/42 on IMO 2025 and 36/42 on USAMO 2026, exceeding the human gold-medal threshold on both」。具名的模型系列、发布、两个分数，比本篇高 0.06。
  - 2606.06468 Goedel-Architect（2026-06-04，F，0.76，`star_candidate`）：「Using the open-weight DeepSeek-V4-Flash (284B-A13B) as the backbone」「99.2% pass@1 on MiniF2F-test and 75.6% pass@1 on PutnamBench」「4/6 on IMO 2025」「state-of-the-art performance for an open-source pipeline at a price point up to 500x less」。有具名基座、数字和对照，0.76。
  - 2604.04898 QED-Nano（2026-04-06，F，0.66）：4B 模型、点名了对照（Nomos-1、GPT-OSS-120B、Gemini 3 Pro），但只「approaches」专有模型。规模小、没到金牌，低 0.06。
  - 37 个现行规则池子加这 3 个新池子里，llm F 方向 ≥0.75 的 5 篇（Towards Autonomous Mathematics Research 0.82、GrandCode 0.80、MaxProof 0.78、SFT-then-RL 0.77、Goedel-Architect 0.76）全部写了具名模型或具体成绩（Codeforces 夺冠、IMO 得分、PutnamBench 百分比），或者有推翻已有结论的发现（SFT-then-RL「揭示多篇论文基线含 bug」）。本篇是唯一只写了「gold-medal-level」的。
- **HF / HN 补充论文的影响**（本批 arXiv 733 篇，补充论文 137 篇）：
  - **补充论文的来源**：`ingest.py` 的 `hot_extras` 只取批次当天和前一天的 HF Daily（每天最多 100 篇）和 HN 前两天的 arXiv 链接，再去掉最近 30 天论文池里已有的。补充论文的编号集中在 2605.07xxx–2605.12xxx（2605.08k 17 篇、09k 29 篇、10k 31 篇、12k 26 篇），按编号是 05-07 至 05-12 投稿的论文。05-06 至 05-12 的批次没有入库，这些论文不在任何论文池里，所以没被去重。你的推测成立，但范围要收窄：吸收的是 05-12、05-13 两天 HF Daily 上的论文，不是这一周所有的热门。同样的情况出现在 06-04（99 篇）和 06-11（81 篇），它们前一个批次也没入库；相邻批次已入库的 05-04、05-05 只有 6 篇和 3 篇。
  - **llm**：补充论文里 75 篇有 llm 标签、71 篇相关，分数比本批 arXiv 论文略高（中位数 0.55 对 0.52，≥0.62 的比例 21% 对 12%），因为上 HF Daily 本身就是一道筛选。前 15 里补充论文占 6 个名额（SlimQwen 0.68、Token Superposition 0.68、Multi-Stream LLMs 0.66、Many Faces of On-Policy Distillation 0.66、Beyond GRPO 0.64、Reward Hacking 0.64），挤出 6 篇本批 arXiv 论文（2605.15220 Always Learning, Always Mixing 0.63，以及 5 篇 0.62），切线从 0.62 抬到 0.64。
  - **ai-infra**：补充论文 11 篇相关，前 15 里占 5 个名额（FairyFuse 0.62 拿走了 E 方向的名额，它是 HN 上的 4 月论文 2604.20913；另有 Shepherd、SlimSpec、Missing Old Logits 各 0.58，Metal-Sci 0.50 拿走了 D 方向的名额）。切线不变（0.47，由方向名额决定），挤出 5 篇 0.50–0.55 的本批 arXiv 论文（PipeSD 0.55、Speculative Interaction Agents 0.52 等）。
  - **对点名论文**：没有影响。本篇第 2、MinT 第 1，有没有补充论文都一样。
  - 38 个回顾池子平均每期 llm 前 15 有 2.6 篇补充论文、ai-infra 有 1.2 篇；补充论文的篇数和 llm 前 15 里的名额数相关系数 0.75。补充论文最多的 5 个池子（05-13、02-11、02-05、06-04、06-11，81–137 篇）在 llm 占 4–7 个名额。日常运行里相邻批次都入库，HF Daily 上的论文大多已在自己批次的池子里，会被去重，所以这是回顾刊特有的现象。回顾刊为点名论文而做，这几个名额换的是 0.62–0.63 的本批论文，我认为不需要改；如果要改，可以在回顾入库时把 `hot_extras` 限制在批次窗口之前 3 天内投稿的论文，但这要改 `ingest.py`，收益只在回顾刊。
- **P7**：本池 870 篇切成 14 个子批次，没有命中；单个分数占比最高的是 b10（17 个标签、10 个不同分数，0.50 占 35%）。本篇所在的 b3 有 49 个标签、15 个不同分数，最多的一个值占 18%。
- **建议**：不改规则。本篇进了前 15（第 2），没有 ⭐ 提名不影响主会话读全文后给 ⭐。要让它进提名，只能放宽「several current models … strong baselines … released code or weights」，这会把大量单模型、无对照的 RL 配方论文一起抬上来（本批 F 方向 27 篇里只有本篇过 0.70）。

### 2605.22791 Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention（批次 2026-05-21）——进了前 15（第 10，比切线高 0.01），0.62 是规则的正确执行：1.3B、四个点名的强基线、有代码和 NeurIPS 录用，但摘要没有一个结果数字；比 Stable GDN-2 高 0.12，差在基线和代码

- **标签**：C（架构），score 0.62，`star_candidate` false。cats 只有 cs.AI；comment「Accepted at NeurIPS 2026」；`code` 为 https://github.com/NVlabs/GatedDeltaNet-2；`affiliation` 为空。没有 ai-infra 标签（主要贡献是架构，分块 WY 算法和反向传播是配套，正确）。summary_zh「把 delta 规则里同一个标量门拆成擦除与写入两个门，改进线性注意力的记忆编辑。」，漏了规模、对照、结论和代码，是 P8 的又一例。
- **规则版本**：llm v5（#162 写明）。S2 要求「not a variant of existing Transformer / attention designs」并在公开榜单刷新记录，本篇是 Gated DeltaNet 和 KDA 的推广，不适用；它也没有被按「small models only」压到 0.45–0.54，用不着这条例外。S6 是给「把训练失败追到机制」的论文的，本篇不是，不适用。
- **排名**：标签 165 篇、相关 141 篇、22 个不同分数。0.62 有 5 篇（第 10–14 名），本篇在池子第 14 位（cs.AI 一组、投稿最晚），排在 5 篇的第一个。第 15 名（切线）是 0.61 的 2605.21803（B）；本篇如果打 0.60，就会落进 9 篇 0.60 里，排第 16 名以后。C 方向 7 篇，最高的是 HF 补充论文 HRM-Text（0.64），方向名额给了它。前 15 里有 4 篇 HF 补充论文。本批唯一的 `star_candidate` 是 2605.22763（F，0.76，Lean 形式证明）。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 摘要的证据：规模「At 1.3B parameters trained on 100B FineWeb-Edu tokens」；对照「among Mamba-2, Gated DeltaNet, KDA, and Mamba-3 variants」，都是当前的强基线；代码「Code is available at https://github.com/NVlabs/GatedDeltaNet-2」；comment 有 NeurIPS 录用。结果只有定性的话：「achieves the strongest overall results … across language modeling, commonsense reasoning, and retrieval」「improves the evaluated multi-key retrieval setting」，没有一个数字。
  - 对照评分表：0.70–0.84 一档要「shown on several current models at real size with strong baselines and released code or weights」，本篇只有一个 1.3B 的规模；0.55–0.69 一档的「A sound method or benchmark with standard baselines and a few models, gains of the expected size」正对上，0.62 在这一档中部。原因 1 写的「C 等方向摘要没有规模和数字，上限约 0.69；再写出具体数字才过 0.75」，本篇有规模和对照、没有数字，落在 0.62，符合。
  - 精读里的 31.6B 混合 MoE、300B token 实验（「四类总平均 62.67 对 KDA 61.25」）和 RULER 多键检索 37.8% 对 28% 左右，摘要都没写。精读的保留意见是「1.3B 主表每个模型只训练一次，论文承认没有误差棒」「摘要说的长上下文最长只测到 8K」「31.6B 那组也是单次运行」，所以就算这些数字进了摘要，够不够 0.75 也难说。本篇的 ⭐ 来自 `--must`。
  - 出处：代码地址里的「NVlabs」能认出英伟达。classify.md 说 `affiliation`「only if an institution/company is stated in the abstract or comment」，代码地址在摘要里，但这次没有填；同一个会话入库的 05-18 里，comment 写了 NVlabs 地址的 LongLive-2.0 填成了「NVIDIA」。填与不填不一致，是原因 5 的又一个数据点；LongLive-2.0 填了也只有 ai-infra 0.74，看不出出处被用来加分。
  - 和 Mamba-3 的差别：60 个池子里 llm C 方向讲线性注意力、状态空间、delta 规则、RWKV 的论文 90 篇，≥0.68 的只有 3 篇：2604.03444 Olmo Hybrid（0.82，「a 7B-parameter model largely comparable to Olmo 3 7B」）、2603.15569 Mamba-3（0.78）、2603.14360 M²RNN（0.68，「on a 7B MoE model」「by up to 8 points on LongBench」）。之后是 5 篇 0.66，本篇和另两篇 0.62 并列第 9–11。Mamba-3 和本篇规模相当（1.5B 对 1.3B），摘要写了「improves average downstream accuracy by 0.6 percentage points compared to the next best model (Gated DeltaNet)」，有数字，没有代码；本篇的对照里就有 Mamba-3，有代码，没有数字，低 0.16。Mamba-3 是旧规则打的，但 #82 没有改 C 方向和 0.55–0.84 两档里和架构有关的条文。文档在 Mamba-3 一节里已经写过，它的摘要证据只够 0.62–0.68，是「Mamba」系列名和 ICLR 把它抬过了 0.75；本篇的「Gated DeltaNet」也是有来历的系列名，又有 NeurIPS，没有被抬分。我推测系列名能不能抬分，取决于打标签的 agent 认不认得这个名字，不稳定；依据是 Mamba-3 的 star_why「状态空间架构新一代，ICLR 2026」直接写了系列和会议，本篇没有 star_why。按摘要证据，不一致的是 Mamba-3 偏高，不是本篇偏低。
- **和 Stable GDN-2（2026-11-25，C 0.50）对照**：
  - Stable GDN-2 研究的就是本篇的 GDN-2 的训练失败，它的摘要写着「Compared to GDN-2, it boosts the 128K average RULER score by 6.80 points」。两篇规模相当（1.6B 对 1.3B）。
  - 证据差别：Stable GDN-2 只和 GDN-2 自己比、没有代码，有两个数字；本篇和四个当前强基线比、有代码和 NeurIPS 录用，没有数字。分数差 0.12（0.50 对 0.62），名次差别更大：Stable GDN-2 在 35 篇 0.50 里排第 25，切线 0.55，进不了；本篇第 10，进了。
  - 规则版本也不同：Stable GDN-2 是 v1 规则（只有「solid papers ≈0.5–0.7」一句，分数是 0.05 的倍数），本篇是 v5。所以 0.12 的差距不能全算在证据上，但方向一致。
  - 对原因 3 的补充：原因 3 说新架构只有在大规模、强基线下才拿得到高分。本篇说明，强基线加代码能让 1B 级的架构论文从 0.50 一档升到 0.62，进入前 15；没有大规模、没有数字，到不了 0.70。S6 给诊断类论文的区间是 0.58–0.65，Stable GDN-2 按 S6 会落在本篇附近，后续的诊断论文和原论文分数相当，这个次序是合理的。
- **建议**：不改。本篇在日常运行中会入选，⭐ 由主会话读全文决定。误伤检查（假设的规则：线性注意力 / 状态空间类的新层，在 ≥1B 规模上点名两个以上当前循环架构基线并发布代码，给 0.70）：60 个池子里按关键词只命中本篇一篇。但这条规则只会把本篇从第 10 抬到第 2 左右，仍不到 `star_candidate` 的 0.75，入选名单不变；精读又显示主表是单次运行、领先不到 1 个点，不值得为它加规则。

### 2605.26494 The MiniMax-M2 Series: Mini Activations Unleashing Max Real-World Intelligence（批次 2026-05-26）——打分正确

- **标签**：llm A（技术报告与模型发布），score 0.86，`star_candidate` true，star_why「大厂 Agent MoE 技术报告，含 RL 系统」；另有 ai-infra A 0.55。cats 为 cs.AI（主）、cs.CL、cs.LG；comment「Technical Report. 35 pages, 10 figures, 4 tables」；`code` 为空；`affiliation` 为 MiniMax（从标题认出）。summary_zh 写了 229.9B 总参数、9.8B 激活和 Forge。
- **规则版本**：llm v5。#175 没写 ai-infra 的版本，v6 和 v7 只差编译器一条，不影响 A 方向。
- **排名**：
  - llm：标签 175 篇、相关 152 篇、23 个不同分数，第 1（单独 0.86）。第 2 名只有 2605.27358 MobileMoE（C，0.72）。A 方向只有本篇。切线 0.60。
  - ai-infra：相关 43 篇，0.55 两篇，本篇在池子里排在 2608.14563 之后，第 15，正好在切线上；下一档是 0.52。
- **热度**：历史批次，`src` 只有 `arxiv`。
- **为什么打对了**：摘要对上 0.85–1.00 一档的「A flagship model's technical report from a major lab」：「The flagship M2 contains 229.9B total parameters with only 9.8B activated per token」，comment 写「Technical Report」，出处从标题认出（原因 5 的正面例子）。分数在旗舰报告里偏低（Kimi K3、DeepSeek-V4 0.95，GLM-5 0.90）：摘要的「frontier-tier performance on agentic coding, deep search, office-task, and reasoning benchmarks」没有分数，也没写发布权重。我推测这两点让它停在 0.86，依据是 Kimi K3 的摘要写了「We release the full Kimi K3 model weights」。对入选和 ⭐ 提名都没有影响。
- **ai-infra 0.55**：摘要写了 Forge 的做法（「windowed-FIFO scheduling, prefix-tree merging, inference optimization」），没有一个系统一侧的数字，和原因 7 里旗舰报告的 ai-infra 分数（DeepSeek-V4 0.52、GLM-5 0.58、Nemotron 3 Super 0.60）一致。S10 要求「在摘要量化了系统一侧结果」，本篇没有，S10 不会改变它的分数。
- **P7**：#175 写了「b11 分数扎堆已补跑」。本篇在池子第 376 位，属于 b5（46 个标签、16 个不同分数，最多的一个值占 22%），不受影响。
- **建议**：不改。

### 2606.05405 Agents' Last Exam（批次 2026-06-04）——进了前 15（第 6），0.66 是 I 方向的常见天花板：摘要有 250 多位专家、1K 多个任务、全部通过率低于 1%，但没有点名一个模型，结论不涉及前沿模型的安全或风险；同一档证据的 FrontierScience 拿过 0.76，I 方向的打分不稳定

- **标签**：I（评测与 Benchmark），score 0.66，`star_candidate` false。cats 为 cs.AI（主）、cs.CL、cs.LG；comment「Updated author list and affiliations; scientific content unchanged. Project website: https://agents-last-exam.org Code: https://github.com/rdi-berkeley/agents-last-exam」，说明回顾拿到的是改过作者表的新版本，没有录用信息；`code` 有 GitHub 链接。`affiliation` 为空：链接里的「rdi-berkeley」能看出机构，agent 没有提取（classify.md 要求「only if an institution/company is stated in the abstract or comment」，算在 comment 里）。summary_zh「与 250 多位行业专家共建的基准，用长程、有经济价值且结果可验证的真实任务评估 AI agent。」，漏了唯一的结果「平均全部通过率低于 1%」（P8）。
- **规则版本**：新规则（llm v5）。S1–S3 不适用。
- **排名**：标签 216 篇、相关 185 篇、16 个不同分数。第 1 名 2606.06468 Goedel-Architect（F，0.76）是本批唯一的 `star_candidate`；0.66 有 5 篇（相关里第 2–6 名），本篇在同分里排最后，总名次第 6。I 方向的名额给了同分、池子顺序在前的 2606.05818 Benchmarks in Leipzig，本篇靠分数补位进入。切线（第 15 名）0.60，0.60 有 14 篇。要掉出前 15 得低到 0.58，余量足够。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它，排序只按分。
- **诊断**：
  - 摘要的证据：「Developed in collaboration with 250+ industry experts」「a task taxonomy with 55 sub fields grouped into 13 industry clusters covering 1K+ tasks」「across mainstream harness and backbone configurations, the average full pass rate is below 1%」「ALE is designed as a living benchmark」。没有一个模型名，「mainstream harness and backbone configurations」没写是哪些；没有各模型的分数和排序；结论是「hardest tier remains far from saturated」，说的是难度，不是一个与通行看法相反的发现。
  - 对照评分表：0.55–0.69 一档的「A sound method or benchmark with standard baselines and a few models」它满足而且更多（规模大、有代码）；0.70–0.84 的「evaluation recipe shown on several current models at real size with strong baselines and released code」缺「several current models」，按「evidence that is not stated … counts as absent」不能计。0.66 合乎规则，落在 0.55–0.69 一档的上沿。
  - 对照原因 10：H、I、J 过 0.70 主要看结论是否关系到前沿模型或已部署产品的安全和真实风险。本篇的动机是经济价值（「closing the gap between benchmark success and GDP relevant impact」），不涉及安全，也没点名前沿模型，所以停在这三个方向的常见值 0.66。40 个现行规则池子（37 个旧的加本批这 3 个）里 llm I 方向相关 901 篇，≥0.70 只有 3 篇，0.66 有 15 篇。
  - 3 篇 ≥0.70 的 I 方向论文：
    - 2604.27470 HealthBench Professional（2026-04-30，0.74）：点名「ChatGPT for Clinicians」「GPT-5.4」，有 15,079 个候选样本、医生作为对照，结论「outperforms base GPT-5.4, all other models, and human physicians」，comment 链接 OpenAI 博客。符合原因 10 的「已部署产品」。
    - 2601.13295 CooperBench（2026-01-28，0.70）：600 多个任务，结论有数字而且和直觉相反（「agents achieve on average 30% lower success rates when working together」）。
    - 2601.21165 FrontierScience（2026-01-29，0.76，`star_candidate`，旧规则）：摘要的证据比本篇少：几百道题（开源 160 道），奥赛奖牌得主和博士出题，**没有任何模型结果和数字**。它的说法是「Recent model progress has nearly saturated existing science benchmarks」。我推测 agent 把「evaluating expert-level scientific reasoning in frontier language models」和出题人的资历读成了重要信号，依据是 star_why「现有科学基准已饱和，专家级新基准」只复述了动机。I 方向的评分表在 #82 前后没有改，所以本篇 0.66 和 FrontierScience 0.76 的差别来自打分的随意性，不是规则变化。
  - 本批同为 0.66 的 I 方向论文 2606.05818 Benchmarks in Leipzig：49 位数学家、100 道题、分阶段的数字（41 → 16 → 2 → 1 道未解），comment 写着 v2 加了 2026 年 9 月的重跑。两篇证据类型不同、分数相同，说明 I 方向在 0.66 处扎堆。
- **对比（同批次排在它后面的）**：
  - 2606.05661 Continual Learning Bench（I，0.62）：「the first difficult, expert-validated benchmark」，有反直觉结论「naive ICL outperforms systems dedicated to memory management」，但没有模型名和数字，低 0.04。
  - 2606.05080 AutoLab（HF 补充论文，I，0.62）：「Evaluating 17 state-of-the-art models」、点名「claude-opus-4.6」、开源，结论是「persistence」比首轮质量更重要。证据比本篇多（模型数、具名模型），分数反而低 0.04。这也是 I 方向打分不稳定的例子。
- **P7**：本篇在 b6（33 个标签、13 个不同分数，最多的一个值占 15%），没有命中。
- **建议**：
  1. 不改规则。本篇在前 15 里，⭐ 由主会话读全文决定。
  2. 考虑过给「多领域专家共建、已发布、当前前沿 agent 几乎全部失败」的评测开一档 0.70–0.74。误伤检查：40 个池子里 I 方向摘要同时写了专家参与、发布和「低于 x%」「far from」一类难度说法的有 11 篇，分数 0.50–0.66（本篇和 LongCoT 0.66 最高，Soohak 0.62，SWE-Bench ProMax 0.60，PhysicianBench 0.58，其余 0.50–0.56）。这条规则会把这 11 篇一起抬到 0.70 以上，而从摘要分不出哪一个基准会被广泛采用（和原因 12 的框架类论文是同一个问题），不建议。
  3. 记录一个次要问题：comment 里的 GitHub 组织名能看出机构时，`affiliation` 没填。这只影响页面显示，不影响分数。

### 2606.13392 MiniMax Sparse Attention（批次 2026-06-11）——打分正确：llm C 0.80、ai-infra D 0.77，两边都是本批第 1 和 `star_candidate`；和 DeepSeek-V4 的 ai-infra 0.52 差在摘要写了 H800 上的实测加速和开源 kernel，研究对象本身就是注意力实现

- **标签**：llm C（架构）0.80，`star_candidate` true，star_why「109B模型上与GQA持平，百万上下文稀疏注意力」；ai-infra D（算子与编译）0.77，`star_candidate` true，star_why「H800实测预填充14.2倍加速，配套kernel」。cats 只有 cs.AI；comment「30 pages, 14 figures」，没有录用信息；`code` 为 https://github.com/MiniMax-AI/MSA；`affiliation` 为 MiniMax（从标题认出）。summary_zh 写全了 109B、28.4 倍、H800 上 14.2 倍和 7.6 倍。
- **规则版本**：新规则（llm v5、ai-infra v6）。S2 的例外要求「not a variant of existing Transformer / attention designs」，本篇是 GQA 上的块稀疏注意力，也不是小规模，不适用；S4 只管编译器 / 内核抽象，不适用。
- **排名**：
  - llm：标签 174 篇、相关 134 篇、17 个不同分数，第 1（单独 0.80）。第 2 名 2606.13473 MaxProof（F，0.78）也出自 MiniMax（「in the MiniMax-M3 series」）。C 方向 5 篇，第二高只有 0.58。切线 0.60。
  - ai-infra：标签 40 篇、相关 29 篇、14 个不同分数，第 1（单独 0.77）。第 2 名是 HF 补充论文 2606.12370 Breaking Entropy Bounds（A，0.70）。D 方向 2 篇。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 摘要对两个主题各给了一套证据。llm 一侧：「On a 109B-parameter model with native multimodal training, MSA performs on par with GQA while reducing per-token attention compute by 28.4x at 1M context」，加上「A production-grade natively multimodal model powered by MSA has been publicly released」。真实规模、质量持平、模型已发布，对上 0.70–0.84 一档「rigorous evidence at real scale plus something reusable」的上部；出处能从标题认出（原因 5 的正面例子）。ai-infra 一侧：「we co-design MSA with a GPU execution path that uses exp-free Top-k selection and KV-outer sparse attention to improve tensor-core utilization」「14.2x prefill and 7.6x decoding wall-clock speedups on H800」「Our inference kernel is available」。在「GPU 型号 / 主流框架或厂商库 / 代码」里占 GPU 和代码两项，有真实大模型，符合原因 1 统计的 ≥0.75 的常见组合。
  - AI Infra 的 ⭐ 硬规则「quantization / pruning / sparsity / low-precision papers can be ⭐ only if they report real speedups … measured on real hardware」：本篇写了 H800 上的 wall-clock 加速，满足。
- **和 DeepSeek-V4（2026-04-27，ai-infra B 0.52）对照**：
  - 研究对象不同。AI Infra scope 的相关性写的是「the paper's OWN research object is the systems side of AI」，列表里有「attention implementations」和「efficient architectures *as efficiency methods*」。本篇的研究对象就是一种注意力及其 GPU 执行路径；DeepSeek-V4 的研究对象是模型，效率是它的一个特性。
  - 证据类型不同。DeepSeek-V4 摘要里的系统一侧只有「27% of single-token inference FLOPs and 10% of KV cache compared with DeepSeek-V3.2」，是 FLOPs 和显存比例，没有硬件、没有 wall-clock、没有 kernel。本篇的 28.4 倍 compute 是同一类比例，但后面跟了 H800 上的实测加速和开源 kernel。按评分表，0.45–0.54 一档的「a quantization / pruning paper that reports accuracy but no measured speed-up」对应的正是只有 FLOPs 的情况。
  - 同类的稀疏注意力论文 2603.12201 IndexCache（2026-03-12，ai-infra 0.68）有真实模型和加速倍数，但没写硬件、没和主流框架比、没有代码，比本篇低 0.09。三篇放在一起看，ai-infra 的分数跟着摘要里的硬件、实测和代码走，和出处关系不大。
- **对原因 7 的补充**：原因 7 说跨主题的论文每个主题只按自己的维度计分，常常两边都不高（CUDA Agent ai-infra 0.66、llm 0.55）。本篇说明，摘要对两个主题各写出了评分表要的证据时，两边都能拿到高分，双标签本身不压分。DeepSeek-V4 的 ai-infra 低分来自摘要内容和研究对象，S10 的必要性不因本篇改变。
- **P7**：本篇在 b1（36 个标签、21 个不同分数，最多的一个值占 8%），没有命中。
- **建议**：不改。本篇的回顾刊是 llm 06-11（`data/retro_plan.json`），它在 ai-infra 06-11 期也会是第 1。

### 2606.15007 Nemotron 3 Ultra: Open, Efficient Mixture-of-Experts Hybrid Mamba-Transformer Model for Agentic Reasoning（批次 2026-06-15）——打分正确；ai-infra E 0.58 合乎评分表，但在 4 篇同分里因池子顺序排最后，被折叠

- **标签**：llm A（技术报告与模型发布）0.93，`star_candidate` true，star_why「550B开放模型，附数据与训练配方」；ai-infra E（量化与高效推理）0.58，`star_candidate` false。cats 为 cs.CL（主）、cs.AI、cs.LG；comment 为空；`code` 为空；`affiliation` 为 NVIDIA（从标题的「Nemotron」认出，摘要只写了 HuggingFace）。summary_zh「550B总参、55B激活的混合Mamba-注意力MoE模型，预训练20T token，吞吐最高约6倍，开放权重与数据。」，写了规模和吞吐倍数，是 P8 的正面例子。
- **规则版本**：llm v5、ai-infra v6 或 v7（见第三批一节）。
- **排名**：
  - llm：标签 263 篇、相关 212 篇、25 个不同分数，第 1（单独 0.93）。第 2 名 2606.15079 Ling and Ring 2.6（A，0.76，`star_candidate`），第 3 名 2606.16140 VibeThinker-3B（A，0.72）。切线 0.62。
  - ai-infra：标签 82 篇、相关 60 篇、18 个不同分数。0.58 有 4 篇（相关里第 14–17 名）：SMEPilot（池子第 256 篇）、CoAgent（第 615 篇）、Director（第 722 篇）、本篇（第 758 篇）。按 `select.py` 重算，方向配额给了 F、E、B、D、A、C、H 七个方向（H 的名额是 0.58 的 CoAgent），补位的 8 个名额最后一个落在 SMEPilot，**本篇第 17，被折叠**。四篇的 cats 都带 cs.AI、cs.CL 或 cs.DC，都在池子的第一组（第一组到第 800 篇为止），组内按投稿时间降序，本篇投稿最早，所以排在同分的最后。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **llm 侧（打分正确）**：摘要把顶档要的东西都写了：「a 550 billion total and 55 billion active parameter Mixture-of-Experts Hybrid Mamba-Attention language model」「pre-trained Nemotron 3 Ultra on 20 trillion text tokens, then extended the context length to 1M tokens」「We open-source the base, post-trained, and quantized checkpoints, along with the training data and recipe on HuggingFace」，正对 0.85–1.00 一档的「A flagship model's technical report from a major lab」。和 Nemotron 3 Super（0.92）、DeepSeek-V4（0.95）、Kimi K3（0.95）一样，这类论文的 llm 打分没有歧义。
- **ai-infra 侧（打了标签，0.58 合乎评分表）**：
  - 摘要里属于系统一侧的有三处：「employing multiple key technologies - LatentMoE, Multi Token Prediction (MTP), NVFP4 pre-training」「achieves up to ~6x higher inference throughput as compared to state-of-the-art publicly available LLMs while attaining on-par accuracy」。有吞吐倍数和低精度预训练，但对照模型没有点名，没写 GPU、卡数和推理框架。对上评分表 0.55–0.69 一档的下部；比 0.45–0.54 档的「a quantization / pruning paper that reports accuracy but no measured speed-up」多了吞吐数字。
  - 和同系列的 Nemotron 3 Super（2026-04-14，E 0.60，相关 39 篇中第 5）比：Super 的对照写成了「2.2x and 7.5x higher inference throughput compared to GPT-OSS-120B and Qwen3.5-122B」，点名了两个模型；本篇只写「state-of-the-art publicly available LLMs」。证据少一层，低 0.02，方向同为 E。两篇的打分是一致的。
  - 和 DeepSeek-V4（2026-04-27，B 0.52，第 15，正好在切线上）比：DeepSeek-V4 的系统一侧只有和自家前代比的 FLOPs、KV cache 比例；本篇有对外部模型的吞吐倍数和 NVFP4 预训练，高 0.06。两篇都靠池子顺序决定进不进：DeepSeek-V4 在 9 篇同分里排第 4，刚好进了；本篇在 4 篇同分里排最后，没进。
  - 和 MiniMax Sparse Attention（2026-06-11，ai-infra D 0.77）比：那篇的研究对象就是注意力实现，摘要写了 H800 上的 wall-clock 加速和开源 kernel；本篇的研究对象是模型，系统内容是它的特性。AI Infra 的 ⭐ 前提「the paper's main contribution addresses a core AI-infra problem」本篇满足不了，即使分数更高也不会是 ai-infra 的 ⭐。
- **S10（可选，AI Infra：头部实验室旗舰报告在摘要量化了系统一侧结果时算相关，0.62–0.68）**：本篇满足条件（llm 0.93；「low-precision pre-training」和吞吐倍数都在摘要里），是 S10 在 35 个池子之外的第 4 个命中。按 0.62 算，本篇在 06-15 的 ai-infra 相关里排第 13（0.63 有 2 篇、0.64 有 1 篇），按 0.68 算排第 5–7，都进前 15，挤出的是 0.58 的 SMEPilot。和 DeepSeek-V4 一样，S10 只影响 ai-infra 期的位置，不影响 ⭐。
- **原因 7 的补充**：12 个第三批池子里 llm A 方向 ≥0.70 的报告 8 篇，摘要写了系统一侧内容的 4 篇，打了 ai-infra 标签的 2 篇：本篇（E 0.58，第 17，被折叠）和 2605.26494 MiniMax-M2 Series（05-26，A 0.55，第 15，和 2608.14563 同分、靠池子顺序排在切线上，摘要写了 RL 系统 Forge「windowed-FIFO scheduling, prefix-tree merging」，没有数字）。没打的两篇：2602.08676 LLaDA2.1（02-10，llm 0.74，HF 补充）写了「892 TPS on HumanEval+」；2606.15079 Ling and Ring 2.6（06-15，llm 0.76）写了「a unified co-design of model architecture, optimization objectives, serving systems」和异步 RL 框架 KPop，没有数字。打上标签的两篇都停在切线附近，和 35 个池子里的 DeepSeek-V4、Nemotron 3 Super、GLM-5（0.52–0.60）是同一个位置。
- **P7**：本篇在池子第 758 篇，属于 b11（35 个标签、13 个不同分数，最多的 0.55 占 14%），没有命中。
- **建议**：不改 llm 规则。本篇在 llm 06-15 期是头条 ⭐（`data/retro_plan.json` 的 llm 06-15 期点名的就是它），ai-infra 期的折叠和 DeepSeek-V4 是同一类问题，S10 的必要性略有上升（35 个池子 3 篇、47 个池子 4 篇命中，每个池子最多多 1 篇），仍列为可选。

### 2607.02770 Gemma 4 Technical Report（批次 2026-07-03）——打分正确；没有打 ai-infra 标签，摘要的效率改进没有数字，S10 也不会命中

- **标签**：llm A（技术报告与模型发布），score 0.90，`star_candidate` true，star_why「开放权重旗舰多模态模型系列的官方技术报告」；另有 vlm A 0.82（`star_candidate`）。没有 ai-infra 标签。cats 为 cs.CL（主）、cs.AI；comment「17 pages, 2 figures, technical report, updated」；`code` 为空；`affiliation` 为 Google（从「Gemma」认出）。summary_zh「发布 2.3B 至 31B 的开放权重原生多模态 Gemma 4 系列，含稠密与 MoE 架构及思考模式。」，和摘要一致。
- **规则版本**：llm v5（#194，2026-12-01 09:10 UTC 合并，在 #82、#160 之后）。
- **排名**：llm 标签 91 篇、相关 70 篇、16 个不同分数，第 1（单独 0.90）。第 2 名是 HF 补充论文 2607.00248 Seed2.0 Model Card（A，0.78），两篇是本批仅有的 `star_candidate`。切线（第 15 名）0.56。已出刊的 `site/data/llm/2026-07-03.json` 里本篇是 ⭐。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **为什么打对了**：摘要对上 0.85–1.00 一档的「A flagship model's technical report from a major lab」：「a new generation of open-weight, natively multimodal language models in the Gemma model family」「ranging from 2.3B to 31B parameters」，comment 写「technical report」。比 Kimi K3、DeepSeek-V4 的 0.95 低，我推测是因为摘要没有一个榜单分数（「establishes a leap in performance across STEM, multimodal, and long-context benchmarks」），也没有点名对照模型；规模（31B）也小于其他旗舰报告。对入选和 ⭐ 提名没有影响。
- **ai-infra（对照原因 7 和 S10）**：摘要写了一句系统一侧的内容：「We improve inference speed, memory, and compute efficiency, as well as long-context abilities through critical design choices」，但没有一个数字，也没说是哪些设计。agent 没有打 ai-infra 标签。按 AI Infra 的相关性定义，研究对象是模型本身，效率是模型设计的副产品，不打标签合乎规则。S10 要求「在摘要量化了系统一侧结果」，本篇没有，采纳 S10 也不会给它打上 ai-infra。原因 7 里旗舰报告打不打 ai-infra 不一致的统计，加上本篇是又一篇写了系统一侧内容、没打标签的报告。同池子里的 Seed2.0 摘要没有系统一侧内容，也没打。
- **第四批的其他 A 方向报告**（对照）：07-06 的 2607.04371 Nemotron-Labs-3-Puzzle-75B-A9B 摘要写了「on a single 8xB200 node, Puzzle-75B-A9B achieves approximately 2x higher server throughput than Nemotron-3-Super」「on a single H100 GPU … increases 1M-token concurrency from 1 request to 8 requests」，打了 ai-infra E 0.72（llm A 0.70）。它是压缩模型，不是旗舰报告，但说明摘要写出 GPU 和吞吐数字时，agent 会给模型类论文打 ai-infra，分数也能过 0.70。
- **P7**：#194 只写了「build 0 条 WARNING」，没写 P7。按池子回放，本篇在池子第 241 位，属于 b3，07-03 的 7 个子批次没有一个命中。
- **建议**：不改。

### 2607.05394 Weak-to-Strong Generalization via Direct On-Policy Distillation（批次 2026-07-06）——进了前 15（第 12），0.62 是规则的正确执行：摘要只有一个 1.7B 的学生模型、一个榜单数字和自建的对照，没写发布；F 方向过 0.75 的论文都写了更大规模或多个具名模型

- **标签**：F（强化学习与推理），score 0.62，`star_candidate` false。cats 为 cs.LG（主）、cs.AI、cs.CL；comment「Project Page: https://bytedtsinghua-sia.github.io/Direct-OPD/」，没有录用信息；`code` 为空；`affiliation` 为空。summary_zh「先在小模型上跑 RLVR，再用 Direct-OPD 把 RL 增益迁移给更强的目标模型，省去目标模型的大量 rollout。」，漏了摘要里唯一的模型名和数字（Qwen3-1.7B、AIME 2024 从 48.3% 到 58.3%）。
- **规则版本**：llm v5（#200，2026-12-01 09:15 UTC 合并）。S1–S3 都不适用。
- **排名**：llm 标签 148 篇、相关 127 篇、17 个不同分数。本篇第 12：0.62 有 3 篇（本篇、2607.04510、2607.03640，后两篇是 J 方向），本篇在池子第 4 位，同分里排第一。方向配额取了 A、F、G、J、H、I 各一篇，第 7 个名额给了 B 方向的 2607.04422 Full-Stack FP4（0.55，和 E 方向的 0.55 同分，靠池子顺序），所以第 15 名是 0.55；按分补满的最后一篇是 0.62，下一档 0.60 有 5 篇全部被折叠。本篇比按分的切线只高一档，但不靠同分顺序。F 方向 15 篇，本篇第 3（前两名 2607.05184 0.72、2607.05378 CompactionRL 0.68）。本批 llm 没有一篇 ≥0.75，`star_candidate` 0 篇，PR #200 的「Sonnet 提名的 ⭐ 候选」也只有 ai-infra 的 DSpark。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它，排序只按分。
- **诊断**：
  - 摘要写了做法和一个结论：「Direct-OPD compares the post-RL teacher with its own pre-RL reference and treats their log-ratio as a dense implicit reward for the student」「Our results show that RL outcomes can be reused across model scales as implicit reward signals, not merely as final models to imitate」。后一句接近 0.70–0.84 档的「a careful analysis whose conclusion is not what people assume」，但它是方法的结论，不是对常见看法的检验。
  - 证据只有一组：「it boosts Qwen3-1.7B from 48.3% to 58.3% on AIME 2024 in just 4 hours on 8 A100 GPUs」。学生模型 1.7B，弱教师没有点名，只有 AIME 2024 一个榜单；对照「step-matched direct RL」是作者自己跑的 RL，不是同类的蒸馏方法；comment 只有项目主页，没写代码或权重发布。对照 0.70–0.84 档的「A reusable training or evaluation recipe shown on several current models at real size with strong baselines and released code or weights」：配方可复用这一项有，「several current models」「real size」「strong baselines」「released」都没有。按「evidence that is not stated (scale, baselines, release) counts as absent」，只有小模型、一个榜单本来会落到 0.45–0.54（「One model family or one benchmark, small models only」），0.62 已经因为方法新、配方可复用给到了 0.55–0.69 一档的中间。是**规则的正确执行**，这是原因 1。
  - 「weak-to-strong」的说法在摘要里没有落到规模上：最强的目标模型就是 1.7B。我推测读者看重它，是因为「在小模型上做一次 RL、把策略变化迁移到大模型」直接回应 RL 后训练的成本问题（摘要第二、三句「it is expensive to repeat on every new strong model … As models scale, post-training itself becomes a bottleneck」），而论文正文可能有更大规模的实验；摘要没写，agent 无从判断。
  - 出处：项目主页的域名是「bytedtsinghua-sia」，`affiliation` 没填。classify.md 规定「only if an institution/company is stated in the abstract or comment」，网址里的缩写不算明确写出，没填合乎规则。即使认出出处，按原因 5 的经验，出处主要对模型名和系列名起作用，不太会让一篇 1.7B 的方法论文过 0.70。
  - F 方向的分布：71 个现行规则池子（不含 v1 的 11-23 至 11-25）里 F 方向相关 1,303 次打分，≥0.75 的 8 次（7 篇：PaCoRe、Towards Autonomous Mathematics Research、GrandCode、SFT-then-RL Outperforms Mixed-Policy Methods、AI-Driven Formal Proof Search、Goedel-Architect、MaxProof），没有一篇是蒸馏方法；标题带「distill」的 F 方向打分 85 次，最高 0.72（含同池的 2607.05184）。原因 1 里「F 方向 ≥0.75 都写了具名模型或具体成绩」仍然成立，本篇只有一个小模型的一个成绩。
- **对比（同池 F 方向的蒸馏论文）**：
  - 2607.05184 Rethinking On-Policy Self-Distillation for Thinking Models（F，0.72，第 2，comment「Accepted to NeurIPS 2026」）：「across five Qwen3 and OLMo thinking models evaluated on AIME24, AIME25, and HMMT25, privileged-context distillation causes a relative drop of up to 17% in avg@16 accuracy」，开头一句「Surprisingly」。五个模型、三个榜单、有数字，结论和常见看法相反，所以高 0.10。
  - 2607.05339 TREK（F，0.58）：「TREK with DeepSeek-V4 proposals improves Qwen3 models across all tested scales on AIME 2024 and AIME 2025; for Qwen3-8B, it improves AIME 2025 from 36.9 to 40.3」，再加 ALFWorld、ScienceWorld。具名教师、多个规模、两类任务，证据比本篇多，分数反而低 0.04。我推测这是打分波动（相邻池子同一篇论文两次打分的差中位数是 0.02），也可能是 TREK 的结论只是「扩大探索支持集」，没有本篇「RL 结果可以跨规模复用」那样的结论句。
  - 2607.04037 Reward-Gated On-Policy Distillation（F，0.58）：有代码和三个数字（「improves over reverse-KL by 2.9 points and over TSD-KD by 4.9 points」），没写模型。和本篇各缺一项，低 0.04。
- **建议**：不改规则。本篇在日常运行中会进前 15，⭐ 由主会话读全文决定。要让它进提名，只能降低「several current models at real size」的要求，会把大量单个小模型的 RL / 蒸馏方法论文一起抬上去（07-06 一个池子里 F 方向就有 15 篇），不建议。

### 2607.15495 Verbalizable Representations Form a Global Workspace in Language Models（批次 2026-07-17）——进了前 15（第 8，4 篇 0.60 里排第 2），按规则打分正确：没有点名一个模型、没有一个数字；结论涉及对齐审计，但摘要以意识理论的类比开头，agent 按分析类论文的常见分数给了 0.60，原因 10 的边界要补一条

- **标签**：H（可解释性与机制分析），score 0.60，`star_candidate` false。cats 为 cs.CL（主）、cs.AI、cs.LG；comment 为空；`code` 为空；`affiliation` 为空。summary_zh「用Jacobian lens识别模型准备言说的表征，并论证其具有全局工作空间特性。」，漏了摘要后半部分的两个结论：对齐审计里看到的「strategic deliberation, evaluation awareness, and trained-in misaligned dispositions」，以及 counterfactual reflection training。
- **规则版本**：llm v5（#202，2026-12-01 09:16 UTC 合并）。S1–S3 都不适用。
- **排名**：llm 标签 78 篇、相关 54 篇、14 个不同分数。0.60 有 4 篇（2607.15610、本篇、2607.13491 DeepLoop、2607.12227），本篇在池子第 216 位，排在第 178 位的 2607.15610 之后，所以是第 8，不是第 7。方向配额取了 C、I、F、G、H、J、B 各一篇，本篇是 H 方向第一，也占了 H 的方向名额；第 15 名是 B 方向的 0.52，按分补满的最后一篇是 0.55。本篇稳进前 15。第 1 名是 2607.16051 Loop the Loopies!（C，0.76，本批 llm 唯一的 `star_candidate`），第 2 名只有 0.67。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 摘要没有一项评分表要的证据：没有点名模型（只说「large language models」「the model」），没有数字（唯一的量是「holds on the order of tens of concepts at a time」），没有代码。按「evidence that is not stated … counts as absent」，H 方向的常见分数是 0.55–0.66，0.60 在这一档中间，是**规则的正确执行**。
  - 结论本身是 0.70–0.84 档「a careful analysis whose conclusion is not what people assume」的类型：「an analogous functional distinction has emerged in large language models」，并且落在对齐上：「In alignment audits, it reveals strategic deliberation, evaluation awareness, and trained-in misaligned dispositions that never appear in the model's outputs」「We find that post-training installs the Assistant's point of view in the workspace」。按原因 10 的说法，结论关系到前沿模型安全的分析类论文更容易过 0.70，本篇没有。
  - 我推测有两个原因让它停在 0.60。第一，没有点名模型：H 方向 ≥0.70 的论文多数点名了模型（见下面的对比），本篇的「alignment audits」没说审计的是哪个模型，agent 无法判断结论是否关系到前沿模型。第二，摘要以「consciously accessible」「conscious access」的类比开头和结尾，agent 把它读成了认知科学类比，依据是 summary_zh 只写了「论证其具有全局工作空间特性」，没有提对齐审计的结论。
  - 出处：作者是一个可解释性研究组（看作者列表可知），打标签时看不到（原因 5）。摘要里的「the Assistant's point of view」「alignment audits」是出处的间接线索，没有被当作证据。
  - H 方向的分布：71 个现行规则池子里 H 方向相关 722 篇，≥0.70 只有 5 篇。
- **对比（H 方向 ≥0.70 的 5 篇）**：
  - 2604.07729 Emotion Concepts（04-09，0.82）：「We investigate why this is the case in Claude Sonnet 4.5」，结论「causally influence … its rate of exhibiting misaligned behaviors such as reward hacking, blackmail, and sycophancy」。点名前沿模型、结论落在失准行为上，没有数字。
  - 2601.01828 Emergent Introspective Awareness（01-05，0.70）：「Claude Opus 4 and 4.1, the most capable models we tested, generally demonstrate the greatest introspective awareness」。点名前沿模型，没有数字，研究对象和本篇最接近（模型能否报告自己的内部状态），高 0.10。
  - 2601.10387 The Assistant Axis（01-20，0.72）：没有点名模型（「Across several different models」），没有数字，但结论直接落在有害行为上（「predicts "persona drift," a phenomenon where models slip into exhibiting harmful or bizarre behaviors」「stabilize model behavior … in the face of adversarial persona-based jailbreaks」）。它说明点名模型不是必要条件；和本篇的差别在于安全结论放在了摘要的主线上。
  - 2601.10825 Reasoning Models Generate Societies of Thought（01-19，0.70）：点名「DeepSeek-R1 and QwQ-32B」，有 RL 对照实验。
  - 2606.25092 How Modular Is a Frontier Mixture-of-Experts?（06-24，0.73）：点名「Command A+, a frontier open-weights MoE (218B total / 25B active)」，预注册、有数字、发布数据。
  - 同池 H 方向第二名 2607.15893 Induction in Both Directions（0.55）：扩散语言模型的归纳电路，结论和安全无关，没有规模和数字。
- **建议**：
  - 打分规则不改。从摘要看不出审计对象是不是前沿模型，加一条「对齐审计的结论」会把大量用小模型做 probe 的可解释性论文一起抬上去。
  - 原因 10 的边界要补一句：起作用的是「摘要把结论写成前沿模型的安全问题」，具体表现为点名前沿模型（Emotion Concepts、Introspective Awareness）或把安全结论放在主线上（Assistant Axis）；结论涉及对齐、但模型没点名、摘要以别的框架开头的论文（本篇）停在 0.60。
  - 这一类论文和原因 5、12 一样，主要靠 `--must`、读者 boost 和热点保送。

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

### 2609.01343 SMELT: Scaling Laws for Compute-Matched MoE Looped Transformers（批次 2026-09-01）——进了前 15（第 5，C 方向第一），0.68 在规则之内但偏保守：54B、四档规模、按架构各拟合一条缩放律、6.8–18.0% 的 FLOPs 节省都写了，缺的只有发布和出处；新规则池子里 C 方向过 0.75 的 4 篇都有其中一样

- **标签**：C（架构），score 0.68，`star_candidate` false。cats 只有 cs.LG；comment「36 pages, 25 figures」，没有录用信息；`code` 为空，摘要没写发布；`affiliation` 为空（作者 Shaowen Wang、Ge Zhang、Kairong Luo 等，打标签时看不到）。只有 llm 一个标签。summary_zh「在匹配 FLOPs、参数与 KV cache 下循环中间层，最高 54B 规模节省 6.8–18.0% 训练 FLOPs。」，把规模和主要数字都写进去了。
- **规则版本**：llm v5（#222）。S1–S3 不适用。
- **排名**：llm 打标签 224 篇、相关 189 篇、21 个不同分数。本篇按分数第 5：前面是 Qwen3.8-Next 架构报告（A 0.80，HF 补充，本批唯一的 `star_candidate`）和 Instella-MoE Technical Report（A 0.72）；0.68 有 4 篇（2609.01532 B、2609.01245 G、本篇、2608.27370 Puro-2B），本篇在池子第 536 位，同分里排第 3。入库线程报告的「第 3」我核对不出，按任何一种只算 arXiv 或只算方向的口径都不是第 3。方向配额给了 A、B、G、C、J、H、F 七个方向，C 的名额就是本篇；切线 0.62。HF 补充占了 15 个名额里的 5 个，不影响本篇。
- **热度**：历史批次，`src` 只有 `arxiv`，`origin/main` 上的 4 份热度快照（11-26 至 11-30）里没有它。
- **诊断**：
  - 摘要能计分的证据很全：「We scale SMELT across four sizes up to 54B non-embedding parameters and fit a separate Chinchilla-style scaling law for each architecture」「saving 6.8--18.0\% of training FLOPs on the compute-optimal frontier」；对照是严格匹配的「closely matching per-token FLOPs, total non-embedding parameters, and KV cache」，这正好回应了循环 Transformer 评测里最常见的混淆（摘要第一句「conflating architectural advantage with extra FLOPs」）；还有下游任务的方向（「largest on Code」）和机制分析（「the second visit reduces the attention sink」）。
  - 对照 0.70–0.84 档的「A reusable training or evaluation recipe shown on several current models at real size with strong baselines and released code or weights」：配方（SMELT 本身就是一个配方）、多个规模、实际规模、强对照都有，缺「released code or weights」。另一条「a careful analysis whose conclusion is not what people assume」也可以套上：结论「looping can improve Transformers even under budget matching」和同类论文里常见的说法相反（07-17 Loopie 的摘要写的是「increasing the parameter count by a factor of N usually outperforms looping N times」）。按字面，缺发布时落在 0.55–0.69 一档的顶部，0.68 合乎规则；给到 0.70–0.72 也说得通。属于原因 1。
  - 跨批次：50 个新规则池子里 C 方向 ≥0.75 的 4 篇都有发布或可认出的出处：MiniMax Sparse Attention 0.80（代码、MiniMax）、LongCat Sparse Attention 0.77（系列名）、LatentMoE 0.76（NVIDIA，「adopted by the flagship Nemotron-3 Super and Ultra models」）、Loopie 0.76（「the most powerful open-source looped Transformer to date」）。两样都没有的 C 方向论文最高是 HySparse 0.74（7B 和 80B 两档）。本篇 54B 的规模比 HySparse 大，分数低 0.06；我推测差在具体的榜单数字，HySparse 有「reducing KV cache storage by nearly 10x」，本篇下游只有定性描述，依据只有这两篇摘要的对照，样本太少。
  - 循环 Transformer 这个话题的分数：83 个现行规则池子里标题带「loop」的 C 方向打分 40 次，Loopie 0.76，其余 0.40–0.68，中位数 0.56，本篇是 Loopie 以外最高的（Parcae 0.66 是 1.3B 加缩放律，LOOM 0.66 是 1.7B 加代码）。agent 没有把这个话题整体压低。
  - 旧规则池子的 Engram（01-12，0.86）证据结构和本篇相近：27B、等参数等 FLOPs 对照、一条缩放律、没有代码和出处，但写了一串具体榜单数字（「MMLU +3.4」「BBH +5.0」）。评分表的分档从 #42 起没有变，两篇差 0.18，我推测一部分是旧规则池子打分偏松（汇总的分布表里旧规则 llm ≥0.75 占 0.7%，新规则 0.5%），一部分是榜单数字。
- **对比（同池）**：
  - 2608.30320 On the Design of Qwen3.8-Next Architecture（A 0.80，HF 补充，`star_candidate`）：同为架构消融，出处从系列名认得出。回顾刊 #227 把它和本篇一起做了 ⭐。
  - 2609.00791 Instella-MoE Technical Report（A 0.72）：模型发布报告，排在本篇前面。
- **建议**：不改规则。本篇在日常运行中会进前 15，而且是 C 方向第一，⭐ 由主会话读全文决定。要让它进提名，需要放宽「released code or weights」，会把大量没有发布的架构论文一起抬上去，不建议。

### 2609.10715 NCP-ArchPreview Technical Report: Moving towards Latent Space Language Models through Next Concept Prediction（批次 2026-09-10）——本批第 2（单独 0.70，C 方向第一），按规则打分正确：8.9B、5.73T token、点名 OLMo-3-7B 对照和四个数字都有，缺发布；出处「Intern-NCP Team」只在作者栏，打标签时看不到

- **标签**：C（架构），score 0.70，`star_candidate` false。cats 只有 cs.CL；comment 为空；`code` 为空，摘要没写发布；`affiliation` 为空。作者栏第一项是「The Intern-NCP Team」，打标签时看不到。summary_zh「在 8.9B 参数、5.73T token 上训练联合 NTP 与下一概念预测的模型，用 51.3% token 达到 OLMo-3-7B 的预训练损失。」
- **规则版本**：llm v5（#223）。
- **排名**：llm 打标签 119 篇、相关 100 篇、19 个不同分数。本篇第 2，0.70 只有它一篇；第 1 是 2609.10712 An Open Recipe for IMO Gold: Training Nemotron for Olympiad Mathematics（F 0.84，本批唯一的 llm `star_candidate`）。切线 0.58。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 证据：「We scale this architecture to 8.9B parameters and train it on 5.73T tokens from the Dolma-3 dataset, marking the largest demonstration of a latent-space language model to date」「by consuming only 51.3% of the total training tokens, NCP-ArchPreview achieves the final pretraining loss of OLMo-3-7B」「outperforms OLMo-3-7B by 2.45 points on the downstream macro-average, including a notable 5.99-point gain on GSM8K」「utilizing only 85% of the standard computation, NCP-ArchPreview approaches the training loss of a strictly parameter-aligned 8.9B baseline」。规模、点名的强对照、等参数对照、具体数字都有。
  - 缺的：没有发布；只训了一个模型；出处在摘要里认不出（标题有「Technical Report」，但没写是哪个实验室）。权重项「technical reports from major labs」用不上，0.70–0.84 档的「several current models … released code or weights」两项都缺。0.70 落在这一档的下限，是**规则的正确执行**，属于原因 1 和原因 5。
  - S2（小规模新范式的例外）不适用：它写的是新范式，但规模不小，按正常的分档表打分。这篇说明新范式在实际规模下按现行规则能到 0.70，到 0.75 要靠发布或出处。
  - 同一个对照在旧规则池子里：2604.03444 Olmo Hybrid（04-06，C 0.82）也是「7B 新架构对 Olmo 3 7B」的受控对照，没写发布和数字，出处从「Olmo」系列名认得出。两篇证据相近（本篇数字更多），差 0.12，主要差在出处能不能认出来，和原因 5 一致。
  - 新规则池子里没有发布、出处认不出的 C 方向论文最高 0.74（HySparse），本篇和 SMELT 是 0.70、0.68，差别在打分波动之内。
- **对比（同池和相近的池子）**：
  - 2609.10712 IMO Gold（F 0.84）：Nemotron 系列名、开源权重数据代码（star_why「开源 IMO 金牌级证明配方，含权重数据代码」）。
  - 2610.28559 Large Flow Language Models（10-20，C 0.66）：同为替代 next-token 的新范式（连续流），8B、有代码、「2.54x the throughput of an AR model」，没有点名对照模型，低 0.04。
- **建议**：不改规则。本篇本批第 2，日常运行中必然入选。

### 2609.19969 DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression（批次 2026-09-17）——打分正确：llm A 0.88、ai-infra B 0.80，两边都是本批第 1 和 `star_candidate`；和 DeepSeek-V4 的 ai-infra 0.52 差在标题和摘要把 KV cache 压缩写成了论文的主题，并写出了每 token 890 字节、FP4 KV cache 和 SSD / 主机内存一侧的部署优化；系统证据仍只有和自家前代的比例，没有 GPU、推理框架和实测速度

- **标签**：llm A（技术报告与模型发布）0.88，`star_candidate` true，star_why「DeepSeek 旗舰模型报告，KV 压缩 1/4 与 1/8」；ai-infra B（推理服务）0.80，`star_candidate` true，star_why「KV Cache 压到 890 字节每 token，面向真实部署」；另有 vlm A 0.62。cats 只有 cs.CL；comment 为空；`code` 为空（摘要里有 HuggingFace 权重链接）；`affiliation` 为 DeepSeek（从标题认出）。summary_zh「552B MoE 多模态模型，用跨层 KV 复用和 FP4 KV 把全局 KV 压到每 token 890 字节，支持百万上下文。」，写了 890 字节，没写 1/4、1/8。
- **排名**：llm 标签 147 篇、相关 107 篇中第 1，第 2 名 0.74（Red-Teaming Auto Mode，见「新规则的效果：第七批」），切线 0.60。ai-infra 标签 51 篇、相关 33 篇中第 1，第 2 名 0.66，切线 0.58。两个主题本批都只有它一篇 ≥0.75。已发布的 llm、ai-infra 两期都把它排第 1、给了 ⭐。
- **热度**：`src` 只有 `arxiv`；历史批次没有热度快照。
- **llm 侧**：「552B backbone parameters」「contexts of up to one million tokens」「pretrain … on a multimodal corpus comprising 45T tokens」和权重链接，对上 0.85–1.00 一档的「A flagship model's technical report from a major lab」。比 DeepSeek-V4 的 0.95 低 0.07，我推测是摘要没有 V4 那句「redefines the state-of-the-art for open models」，性能只写了「substantially better performance than the baseline」（对照是 V4-Flash），且是 Flash 一档；仍在顶档。
- **ai-infra 侧，这次摘要比 DeepSeek-V4 多写了什么**（V4 的系统一侧只有一句「requires only 27% of single-token inference FLOPs and 10% of KV cache compared with DeepSeek-V3.2」）：
  1. 标题的主语是系统问题：「Pushing the Limits of KV Cache Compression」。V4 的标题是「Towards Highly Efficient Million-Token Context Intelligence」，主语是模型能力。
  2. 开头一段把部署成本写成要解决的问题：「prefill remains computationally expensive, and large KV caches continue to strain HBM and SSD capacity and data-transfer bandwidth. Together, these compute, storage, and bandwidth demands constitute the primary bottleneck to further lowering deployment costs」。这正好落在 scope 相关性定义里的「KV-cache management and offloading」「long-context serving」。
  3. 给了绝对数和具体机制：「cross-layer KV cache reuse in Compressed Sparse Attention 2 (CSA2) with FP4 KV caching」「reduce its global KV cache footprint (always in HBM) to 890 bytes per token, roughly 1/4 of … DeepSeek-V4-Flash」。FP4 KV cache 是 scope 列出的「low-precision formats」。
  4. 有一项明说是部署一侧的优化，并分出了存储层级：「through a dedicated deployment optimization known as SWA Bounded Replay, DeepSeek-V4.1-Flash reduces its persistent KV cache footprint (always on SSD or in host memory) to roughly 1/8」。
  5. prefill 和 decode 分开计成本：「activates 16B parameters per token during decode but only 8B parameters during prefill, substantially improving cost efficiency for agentic workloads」。
- **诊断**：
  - 这些都还是模型设计带来的比例，对照是自家前代（V4-Flash），没有 GPU、没有 vLLM / SGLang 一类的对照、没有测出来的延迟或吞吐，也没有系统代码。按原因 1 的 AI Infra 三项证据（GPU 型号 / 主流框架或厂商库 / 代码），本篇一项都不占；按评分表的字面，「self-built or outdated baselines」更接近 0.45–0.54 一档。0.80 不是证据项给的。
  - 我推测起作用的是两件事：一是标题和开头让 agent 把研究对象读成了 KV cache 和部署成本，相关性和「核心问题」都没有疑问，star_why 写的正是「面向真实部署」；二是出处可认（原因 5）。依据是 V4 的系统证据（27% FLOPs、10% KV cache）和本篇（1/4、1/8、890 字节）是同一种比例，类型相同，分数差 0.28，差别只在摘要把什么写成主题。
  - 所以本篇的结果是对的（读者两个主题都点名了它），但到 0.80 的路径和评分表的证据项无关。原因 7 说的「旗舰报告打不打 ai-infra 标签、打多少分不一致」又多了一个例子，而且是方向相反的一例：94 个池子里 llm A 方向 ≥0.70 的报告 51 篇，打了 ai-infra 标签的 12 篇，分数 0.45–0.80，本篇是唯一过 0.75 的；其余最高的是 Nemotron-Labs-3-Puzzle（07-06，E 0.72，压缩方法本身就是论文主题）和 Nemotron 3.5 Bolt（10-16，E 0.66），DeepSeek-V4 0.52、MiMo-V2.6（10-08）0.56。
- **对比**：
  - 2606.19348 DeepSeek-V4（04-27，ai-infra B 0.52，第 15，落在切线上）：见上。同一家实验室、同一类比例证据，本篇高 0.28。
  - 2606.13392 MiniMax Sparse Attention（06-11，ai-infra D 0.77）：写了 H800 上的实测加速和开源 kernel，研究对象就是注意力实现。本篇的证据比它少（没有硬件、没有实测、没有 kernel 代码），分数高 0.03。
- **#82 新规则**：不涉及。S10（可选，未采纳）见建议。
- **P7**：本池 620 篇切成 10 个子批次，单个分数占比最高 30%（b8，30 个标签、14 个不同分数，0.50）。本篇所在的 b2 有 40 个标签、17 个不同分数，最多的占 15%。没有命中。
- **建议**：
  1. 不改分数规则。
  2. **S10 按原文采纳会误伤本篇**。S10 写的是「A major lab's flagship model report whose abstract quantifies a system-side result … is relevant; score it 0.62–0.68 and never set `star_candidate`」。本篇满足条件（头部实验室旗舰、摘要量化了 KV cache 的系统一侧结果），会从 0.80 压到 0.68 以下、去掉提名。名次不变（0.68 仍是第 1，第 2 名 0.66），但会失去 `star_candidate`；读者两个主题都点名了它，ai-infra 这期也给了 ⭐。改法：把 S10 改成下限，「is relevant and scores at least 0.62」，去掉「never set `star_candidate`」；或者只在标题和摘要的主题是模型能力时才限到 0.68。前者更简单：建议表里 S10 的 4 篇命中（DeepSeek-V4、Nemotron 3 Super、MiMo-V2-Flash、Nemotron 3 Ultra）原本都在 0.62 以下或没有标签，改成下限后同样被抬到 0.62 以上，能救回的不变，只是上限交给评分表。
  3. summary_zh 漏写了 1/4、1/8（star_why 写了），影响小，不计入 P8。

### 2610.08077 Self-Retrospection Distillation: Turning Post-hoc Experiences into Prior Foresight（批次 2026-10-06）——低于切线（第 41，216 篇相关里 6 篇 0.56 并列第 39–44）：打低了约 0.05，同池证据相当的同方向论文在 0.62–0.63；要 0.60 才进前 15；F 方向的蒸馏论文在 83 个池子里最高仍是 0.72

- **标签**：F（强化学习与推理），score 0.56，`star_candidate` false。cats 为 cs.AI（主）、cs.CL、cs.IR、cs.LG；comment 为空；`code` 为 github.com/SalesforceAIResearch/SRD，摘要末尾也写了「Training code can be found at …」；`affiliation` 为空：「Salesforce」只出现在代码网址里，classify.md 规定「only if an institution/company is stated in the abstract or comment」，和 Direct-OPD 一节的项目主页域名一样，不填合乎规则。只有 llm 一个标签。summary_zh「在 RLVR 中用事后轨迹监督行动前的预见预测，缓解组内奖励相同时信号消失的问题。」，写对了问题和做法，没写任何数字。
- **规则版本**：llm v5（#229）。
- **排名**：
  - llm 打标签 258 篇、相关 216 篇、17 个不同分数。高于 0.56 的 38 篇，0.56 有 6 篇（第 39–44 名），本篇在池子第 212 位，同分里排第 3，实际排序第 41。
  - 按分数第 15 名 0.60，0.60 有 6 篇，入选的最低分也是 0.60。方向配额给了 I、C、F、J、G、H、E，F 的名额给了 0.66 的 HF 补充 2610.06851 Base Models Can Reason。按 `select.py` 重算：本篇换成 0.60 进前 15（池子第 212 位排在其余 0.60 的论文前面），0.58 不进。离前 15 差 0.04。
  - HF 补充论文占了 15 个名额里的 5 个。去掉全部补充论文重算，入选的最低分是 0.58，本篇 0.56 仍然不进，所以不是补充论文挤掉的。
  - **本批 llm 最高只有 0.66**（I、C、F 各一篇），没有 `star_candidate`，PR #229 的「Sonnet 提名的 ⭐ 候选」只有 ai-infra 两篇。这是 41 个新规则池子里 llm 最高分最低的两个池子之一（另一个是 10-20），之前最低是 0.68。本批没有一篇 A 方向（技术报告）论文。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 摘要的证据：「Across 10 tool-integrated reasoning and long-horizon agentic tasks, SRD complements RLVR and self-distillation baselines with gains of up to 24.2 pp」「when 37--98% of rollout groups are reward-uniform across model scales」「In the 2B setting, where 98% of groups are all-failure, the RLVR training ends up at 0.0% success, while adding SRD reaches 60.6% under the same rollout budget」，加上代码。10 个任务、多个规模、两个数字、对照是 RLVR 和自蒸馏两类基线、代码发布。缺的是点名的模型（只有「2B setting」）、点名的榜单和对照方法。
  - 对照分档表：0.55–0.69 一档是「A sound method or benchmark with standard baselines and a few models, gains of the expected size」，本篇的增益（0% 到 60.6%）比「expected size」大，又有代码，证据在这一档的中上部；0.45–0.54 一档的「small models only」也不完全对得上，摘要写了「across model scales」，只是没写最大的是多少。0.56 落在 0.55–0.69 一档的底部，**比摘要证据低**。
  - 同池证据相当的 F 方向论文都在 0.62–0.63（见对比），本篇低 0.06–0.07，比相邻池子同一篇论文两次打分的差（中位数 0.02）大。我推测有两个原因：一是摘要前半段花在「prospective learning」这个新说法上（「can hindsight teach an agent what it could have anticipated before acting?」），读起来像概念论文；二是任务是工具调用和长程 agent 任务，agent 可能把它当作 G 方向的 agent 训练技巧来估计，而 G 方向在本批最高也只有 0.62。依据只有摘要的写法和本批 G 方向的分数，没有 star_why 可查。
  - 本篇所在的子批次 b3（池子第 192–255 篇）有 47 个标签、15 个不同分数，llm 24 个标签，最高 0.66（2610.08026 The Labeling Problem，有代码的评测论文），中位数 0.50，不是扎堆。b3 里的 llm 方法论文在 0.40–0.58，最高是 2610.08048 DAEDALUS（G 0.58，有代码），本篇 0.56 次之。b3 的中位数和全池一致，看不出这个子批次的 agent 整体打得更紧；同池 0.62–0.63 的几篇分在 b7、b13、b14 等别的子批次，不同 agent 之间的尺度差可能是一部分原因，但只有这一个池子的数据，不能确定。
  - F 方向的蒸馏论文：按 Direct-OPD 一节的口径在 83 个现行规则池子上重算，F 方向相关 1,528 次打分，≥0.75 的 9 次（8 篇，比 Direct-OPD 一节多了 09-10 的 IMO Gold），没有一篇是蒸馏方法；标题带「distill」的 F 方向打分 109 次，最高仍是 0.72（Rethinking OPSD、Self-Distilled Reasoner、Distribution-Aligned Sequence Distillation）。即使本篇打到同池同类的 0.63，也离 `star_candidate` 很远。
  - 我推测读者看重它，是因为它直接处理 GRPO 一类组相对目标的一个常见问题：组内奖励全部相同时优势为零、没有学习信号（摘要第二句「this signal vanishes when all rollouts receive the same reward」），而 2B 上从 0.0% 到 60.6% 的结果说明这个问题在小模型、难任务上很严重。这一点摘要写清楚了，评分表里对应的只有「clear, reusable recipes」。
- **对比（同池 F / E 方向，同为训练信号或蒸馏）**：
  - 2610.06804 Sharpen Without Search（F 0.63，HF 补充，第 4，有代码）：没有点名模型（「Gains hold across model families and sizes」），一串具体数字（「up to 23.0 points on MATH500 and 27.3 on GSM8K」「3.8, 4.0 and 5.4 points higher」对 GRPO）。证据结构和本篇几乎一样（代码、多规模、数字、不点名模型），多了点名的对照 GRPO 和榜单名，高 0.07。它在 b14，就是 P7 拦下、补跑过的子批次（见「新规则的效果：第六批」的 P7 一段）。
  - 2610.07342 Rationale-Guided Policy Optimization（F 0.62，第 8，comment「NeurIPS 2026」）：同样处理奖励稀疏，摘要没有一个数字、没有代码，只有「consistently improves performance over RLVR baselines」。证据比本篇少，靠录用信息高 0.06。
  - 2610.06851 Base Models Can Reason By Taking a Cue From Training Data（F 0.66，HF 补充，F 方向第一）：点名 Olmo-3-7B、Qwen3-14B 和数字，有代码，结论和常见看法相反。高 0.10 有摘要证据支撑。
  - 2610.07874 On-Policy Distillation with Negative-Policy Rollouts（E 0.60，Naver，有代码，没有数字）：比本篇少数字，高 0.04。
  - 同池同话题（RL / 蒸馏）的方法论文分数集中在 0.58–0.63，本篇是其中唯一低于 0.58 而证据不少于它们的一篇。
- **#82 新规则**：不变。S1、S3 不适用；S2 要求新架构或新推理范式并在公开难榜上创纪录，本篇是训练信号，不命中。
- **P7**：本篇所在的 b3 没有命中（见上）。本池的 b14 第一次打分全是 0.5，删掉重跑过，见「新规则的效果：第六批」。
- **建议**：不改规则。
  - 这是一次分档内的打分偏低，不是规则缺口：按现行规则，同类证据的论文在同一个池子里拿到 0.62–0.63，本篇拿到 0.56。没有规则能只修正这一篇，P7 也只查整批同分，查不到单篇偏低。
  - 考察过一条：「摘要写了组内奖励全同 / 优势为零这类具体失效场景并给出修正和数字」加分。误伤检查：83 个现行规则池子里 E、F、G 方向相关论文的摘要同时有这类说法（reward-uniform、all-failure、zero advantage、identical rewards、signal vanishes 等）和数字的有 14 篇，分数中位数 0.58、最高 0.62（2608.00782 Distill Where You Fail，08-03），其余如 SoftmaxGRPO（0.60）、MDP-GRPO（0.58）都是同一话题下的常规方法论文。加分会把这 14 篇一起抬上去，只看摘要分不出哪一篇以后会被采用，和 Self-Distilled RLVR 一节考察过的那条是同一个结论。不建议。
  - 这类论文日常运行里靠热点保送和读者 boost，回顾刊用 `--must`。

### 2611.34051 Stable Gated DeltaNet-2: Understanding and Mitigating Recurrent State Instability（批次 2026-11-25）——按规则打分正确，热度晚到一天，没赶上出刊

- **标签**：C（架构），score 0.50，`star_candidate` false。cats 为 cs.CL（主）、cs.LG；comment 为空，没有代码链接，`affiliation` 为空。summary_zh 是「分析 GDN-2 训练失败的原因，并提出缓解循环状态不稳定的方法」，没有一个数字。
- **排名**：相关 79 篇中第 25；0.50 有 35 篇并列（第 16–50 名），切线（第 15 名）0.55。C 方向有 14 篇，方向名额给了 C 里最高的 LoopTitan（0.60），所以它也拿不到方向保底的位置。
- **热度**：
  - 入库时 `src` 只有 `arxiv`。
  - `data/heat/2026-11-26.json`（2026-11-27 01:43 ET）里没有它；`data/heat/2026-11-27.json`（2026-11-27 11:19 ET）里第一次出现：HF 列表日期 2026-11-27，124 赞。之后 140（11-29）、147（11-30）。
  - 已发布的 15 篇和用 11-26 快照模拟 `select.py` 的结果完全一致，说明这一期是用 11-26 快照选的。那时同批、同分、同方向的 2611.34923 Mixture-of-Loops Transformer 已经在 HF 上（列表日期 11-26，68 赞），拿到 +0.15 进了前 15；2611.34147（HF 9 赞，+0.06）也靠热度进了前 15。
  - 用 11-27 快照模拟：它的热度加分是 0.04·log2(1+124/5) = 0.19，封顶为 0.15，rank 0.65，排第 5，进入前 15。也就是说，晚一天的快照就够了。
  - 实际是 `hot.py` 把它放在 2026-11-27 HF 榜第 1（+124），作为当天 HF 榜的 ⭐ 保送进来（`data/boosts.jsonl`：`from: others`）。
- **诊断**：
  - 按旧版打分说明，「solid papers ≈0.5–0.7」，0.50 是这一档的最低值；按现在的分档表，摘要命中 0.45–0.54 一档的「One model family or one benchmark, small models only」：「Experiments on ~1.6B parameter models」，对比对象只有 GDN-2 自己（「Compared to GDN-2, it boosts the 128K average RULER score by 6.80 points … and average accuracy across nine downstream tasks by 0.62 points」），没有代码。0.62 分的下游提升也接近「gains within noise」。两版规则下 0.50 都是**规则的正确执行**。
  - 摘要里最有价值的是诊断：「We trace these failures to the asymmetry between reading and modification directions during erasure, which yields non-normal erase operators whose directional gains accumulate across tokens, triggering exponential state growth even without new writes」，再加一个理论界「$O(\sqrt{T})$ upper bound on recurrent state growth」。评分表的权重项里没有「找到一个已有架构训练失败的机制原因」这一项，最接近的「findings that change common beliefs」在旧版只是权重之一，在新版的 0.85 档又限定为「changes how people train or evaluate LLMs, backed by many models」。这和 BDH-CQ 是同一类问题：评分表只认规模、基线、开源。
  - GDN-2 为什么重要，摘要里没有交代。我推测（依据是我自己的背景知识）Gated DeltaNet 这一族已经用在公开发布的混合架构模型里；同一批次的 AliceAI-Foundation-80B-A3B-Base（0.78）摘要里就写着「combines Kimi Delta Attention with full attention」，但打标签时每篇是独立判断的，这层联系用不上。打标签的输入只有 `id, title, cat, cats, comment, abstract`（`ingest.py split`），没有作者；精读后的 `affiliation` 里有 MemTensor、中科大、港科大和 kexue.fm，入库时都看不到。
  - 摘要里方法名是没展开的 LaTeX 宏 `\model{}`。我推测这对分数影响不大，但它让 summary_zh 写不出方法名，只能写成「提出缓解……的方法」。
  - 精读的结论也支持「不该给到 star_candidate」：RULER 的 6.80 分主要反映 GDN-2 退化得厉害，混合架构的 128K 上它低于 β-Guard，所有对比只有一组种子，「训练稳定」只靠定理和一次跑完的训练。读者看重的是诊断方法和「loss 正常不代表状态正常」这个结论，这些在 0.55–0.65 的位置进入入选就够了。
- **对比（同批次排在它前面的）**：
  - 2611.34821 LoopTitan（C，0.60）：「45 pages. Phase 1 technical report」，comment 里有代码和模型链接；结论是「parameter revisit itself buys almost nothing」，命中「findings that change common beliefs」和开源两项。
  - 2611.33896 Looped Models are Fast Multi-Token Predictors（C，0.55）：「Across seven models, five benchmarks … up to 7.5x acceleration」。多模型、多基准，比 Stable GDN-2 的单一规模高 0.05。
  - 2611.34923 Mixture-of-Loops Transformer（C，0.50，同分）：「400B-token pretraining … outperforms OLMo3 across 700M/1.5B dense and 3B MoE models」，有代码。证据其实比 Stable GDN-2 强，但打了同样的 0.50（旧版规则下的扎堆），它能进前 15 完全靠 HF 早一天上榜。
- **建议**：
  1. 不改分数也能解决这一篇：它被漏掉的直接原因是热度时间差（见汇总的原因 6），`hot.py` 已经补上了。
  2. 如果要在评分表里给「诊断」留位置，可以在 C 方向加一句：「把一个已有的具名架构的训练失败（发散、NaN、状态爆炸）追到具体机制，并在 ≥1B 规模上验证了修法：可给 0.58–0.65」。不建议给到 0.70 以上，精读显示这类论文的修法本身常常证据不足。
     - 误伤检查：在 2026-11-23 到 2026-11-30 五个论文池的 LLM 相关论文里，用「training failure / training instability / loss spike / unstable training / training divergence / state growth」检索，只有本篇命中。2026-11-25 里含「collapse」的 3 篇（2611.33692 知识编辑的模型崩溃、2611.32918 微调后回答变短、2611.33823 解码顺序退化成从左到右）都不是架构训练失败，不命中。这条规则在本批次只放进 1 篇，0.60 会排在 LoopTitan 之后、第 7 名左右。

### 2611.33314 Building a Unified Inline Code Editing Model for GitHub Copilot（批次 2026-11-25）——入选但够不着 `star_candidate`：评分表没有「线上产品」这一维

- **标签**：A（技术报告与模型发布），score 0.65，`star_candidate` false。cats 为 cs.SE（主）、cs.CL、cs.LG；comment「67 pages, 31 figures, 21 tables」；没有代码；`affiliation` 为「GitHub Copilot」。summary_zh 是「介绍 GitHub Copilot 中预测开发者下一处编辑的统一行内编辑模型的构建过程」，没有提线上 A/B 和任何数字。
- **排名**：相关 79 篇中第 4，0.65 与 2611.34579（SFT 遗忘）并列第 3–4；`star_candidate` 的线是 0.75，差 0.10。本批只有 2 篇 ≥0.75，都是 A 方向的基座模型技术报告（AliceAI 80B-A3B、Beam 501B），也只有它们是 `star_candidate`。已发布那一期里它是入选第 5（前面多了一篇靠热度上来的 Mixture-of-Loops）。主会话当时选了 3 篇 ⭐：两篇提名之外还选了同为 0.65、未提名的 2611.34579，没有选它。
- **热度**：四次热度快照里都没有它，HF、HN 都没有。它的重要性完全来自读者：boost 的想法是「GitHub Copilot 具体是怎么做的」。
- **诊断**：
  - 逐项对评分表的权重：
    - 「scale and rigour (real models at meaningful size, multiple seeds/benchmarks, strong baselines)」：摘要不写基座和参数量（精读确认「论文没给基座和参数量」），没有公开基准，对照组是自己的上一代系统（「relative to the three-model baseline」）。按「evidence that is not stated … counts as absent」，这一项算没有。
    - 「released weights/data/code」：没有。
    - 「technical reports from major labs」：是一份 67 页的报告，但打标签的输入里没有作者（作者列表里的「Microsoft CodeAI Team」「Microsoft VS Code Team」看不到），只能从「GitHub Copilot」推断出处。
    - 「clear, reusable recipes」：命中，摘要写了 anchored diff patch 的输出格式、「model pseudolabeling and edit history playback」、「binary LLM-graded reward」「grader boosting」。
    - 「findings that change common beliefs」：不命中。
  - 摘要里最硬的证据是线上随机实验：「In controlled online A/B experiments in GitHub Copilot, Phase 1 significantly reduces time to display by 6.77% and output tokens by 58.93%」「reduce dismissed suggestions per user by 10.06%」。LLM 的评分表里没有「生产部署 / 线上 A/B」这一项（AI Infra 的评分表有「production deployment」）。所以这篇只拿到一个权重项，落在旧版「solid papers ≈0.5–0.7」的上部。
  - 按现在的分档表也到不了 0.75：0.70–0.84 一档要「shown on several current models at real size with strong baselines and released code or weights」，它一条都不满足；0.85 档的「A flagship model's technical report from a major lab」指的是基座模型，一个产品内的专用编辑模型不算。所以这是规则的正确执行，问题在规则缺一个维度。
  - 我推测 cs.SE 主分类和「代码编辑产品」的题材也让 agent 把它往「应用」方向看（scope 的 FALSE 写着「papers that merely *use* an LLM as a tool for a domain application」），依据是 summary_zh 只写「构建过程」，把训练配方和线上结果都略掉了。这和 2608.09867 的 cs.CR 是同一种现象。
  - 精读后的判断：⭐ 理由里「完整技术报告」「可直接借鉴的标签合成和 grader boosting」都成立；保留意见是 10.06% 的 p 值 0.045、Bonferroni 校正后不显著，裁判模型同时用于过滤、奖励和评测。读者要的「具体是怎么做的」正好是这篇最强的部分。
- **对比（同批次排在它前面或同分的）**：
  - 2611.34529 AliceAI-Foundation-80B-A3B-Base（A，0.78，`star_candidate`）：「80 billion total parameters … trained from scratch at Yandex and released under the Apache 2.0 license」「17.5 trillion tokens」。规模、开源、大厂技术报告三项都写在摘要里。
  - 2611.26358 Beam Model Technical Report（A，0.78，`star_candidate`，HF 补充）：「501.3B total parameters」「10.5K GB300 GPUs, generating over 100M rollouts」。同样是规模拉满。
  - 2611.34579 Tune for Retention, Not Just Gain（E，0.65，同分）：「SFT retains prior capabilities far better than previously suggested」，命中「findings that change common beliefs」，摘要里没写模型规模。它和 Copilot 各命中一个权重项，得分一样；主会话选了它做 ⭐，我推测是因为它的结论正好是 ⭐ 标准里的「a finding that changes common beliefs」，而 Copilot 的长处（线上产品经验）在 ⭐ 标准里同样没有对应的一条。
- **建议**：在 LLM scope 的权重里加「deployment in a named, widely used product with randomized online A/B results」，并在 0.70–0.84 一档的 Typical paper 加一句：「一个具名的大规模产品里部署的模型的工程报告，有随机线上 A/B 的数字，并写清数据、训练和评测的做法：可给 0.72–0.80」。这样它能到 `star_candidate` 的线。
  - 误伤检查（2026-11-23 到 2026-11-30 五个论文池，所有带 LLM 标签的论文）：摘要含「A/B / online experiment / online test」的只有 3 篇。本篇命中。2611.34341 客服 agent 的 claim-level 奖励（0.45）有「randomized A/B test against the existing procedural bot」，但没有具名产品，`affiliation` 为空，按「具名、大规模产品」不命中；如果去掉「具名」这个条件，它会被放进来。2611.36888 DSArena（0.55）是「online platform for evaluating LLMs」，不是线上实验，不命中。所以这条规则在五个批次里只放进 1 篇。
  - 「具名」这个条件依赖摘要写出产品或公司。打标签的输入不含作者，Copilot 这篇是靠标题里的「GitHub Copilot」才认出来的。可以考虑把论文池里已有的 `authors`（前 6 位）加进 `split` 的输入，让「technical reports from major labs」有据可依；风险是 agent 按名气打分，要在 classify.md 里写明作者只用来判断出处，不单独加分。

## AI Infra（`ai-infra`）

### 2601.19092 TIRx: A Unified Tile Primitive ML Compiler Across Heterogeneous Backends（批次 2026-01-27）——进了前 15，但评分表没有给编译器类论文通往 0.75 的路

- **标签**：D（算子与编译），score 0.66，`star_candidate` false。cats 为 cs.DC（主）、cs.AI、cs.LG、cs.PL；comment 为「Accepted to ASPLOS 2027」；`code` 为空，`affiliation` 为空。只有 ai-infra 一个标签。
- **论文池里的是新版本**：读者点名的 v1 标题是「Axe: A Simple Unified Layout Abstraction…」，池子里的标题、摘要、comment 都是现在的 TIRx 版本。`ingest.py fetch` 按 `submittedDate`（v1 的提交时间）找批次，但 arXiv API 返回的是最新版本的元数据。所以这次复盘看到的是回顾入库时 Sonnet 看到的内容，不是 2026-01-27 当晚日常入库会看到的内容。我推测 v1 的分数不会更高，依据是「Accepted to ASPLOS 2027」这条 comment 在 2026 年 1 月还不可能存在，而会议录用是评分时少数能看到的「严谨」信号之一。v1 的摘要我没有核对（不联网）。
- **排名**：相关 25 篇（ai-infra 标签 30 篇，5 篇低于 0.45）中第 4，和 2601.19026（E，0.66）同分，编号更大排在前面。它也是 D 方向的最高分，方向配额本来就保证它入选。切线：纯按分数第 15 名是 0.50（0.50 有 5 篇，第 14–18 名）；按 `select.py` 的配额（A、D、E、B、H、I 六个方向各取一篇，I 方向最高只有 0.45）算，实际入选的最低分是 0.45，按分数补位的最后一篇是 0.50。它离切线有 0.16，**不存在进不进前 15 的问题**，问题在于它没有 `star_candidate`，`select.py` 不会把它列进 `star hints`。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号；历史批次没有热度快照，排序只按分数。
- **本批 ai-infra 各方向最高分**：A 0.72（2601.19362 ODC）、D 0.66（本篇）、E 0.66、B 0.62、H 0.50、I 0.45。整批没有一篇 `star_candidate`，0.70 以上只有 1 篇。参照：2026-01-08 的 ai-infra 相关 19 篇，最高 0.68（XGrammar-2），同样没有 `star_candidate`。两个批次 44 篇相关论文，0.70 以上 1 篇、0.75 以上 0 篇。
- **诊断**：
  - 摘要里能核对的证据很少。性能只有一句「Our evaluation shows vendor-level performance across the latest GPUs and AI accelerators」，代码量只有「native-code case studies show substantial reductions in low-level implementation code」。没有一个数字，没有写哪款 GPU、哪款加速器，没有写对比的是哪个厂商库（cuBLAS、CUTLASS、FlashAttention 都没出现），没有代码链接。scope 写明「Score from what the abstract and comment actually state; evidence that is not stated (scale, baselines, release) counts as absent」，所以权重项里的「measured on real hardware at meaningful scale (which GPUs, how many, which models)」「fair baselines」「open-source system」按规则都算缺失。在这个前提下，0.66 已经是 0.55–0.69 一档（「A complete system or kernel with real-hardware numbers and fair baselines」）的上沿，打分本身没有执行错。
  - 评分表 0.70–0.84 一档的 Typical paper 是「Real multi-GPU or cluster results on current models, beating vLLM / SGLang / Megatron-class baselines, with code released or a production deployment」，写的是训练和推理服务系统。编译器 / 抽象类论文的价值在别处：一套抽象覆盖多种硬件后端（「across heterogeneous backends」「GPUs and AI accelerators」），性能**追平**厂商手写库而不是超过某个系统，以及少写多少底层代码（「automating recurring address calculation, operand preparation, and instruction-loop generation」）。这三项在权重项和评分表里都没有对应的一档。「beating … baselines」对编译器不合适：编译器的目标通常就是达到厂商库的水平，「vendor-level」在评分表眼里是「没有超过基线」。
  - 0.85 一档另一种写法「a measurement that overturns a common belief」也用不上，这篇不是测量论文。
  - 重要性来自摘要之外。打标签的 agent 只拿到 `id、title、cat、cats、comment、abstract`（`ingest.py split`），看不到作者。我推测（依据是我自己的背景知识，不是池子里的数据）作者是 Apache TVM / TensorIR / MLC-LLM 那条研究线的人，TIRx 是 TensorIR 的后续；摘要里没有提到 TVM，也没有写机构，agent 无从知道它会被大量下游项目使用。
  - 我推测 cs.PL 和「abstraction」这类措辞让 agent 把它看成一篇编程语言设计论文，而不是性能论文，依据是 summary_zh「以显式执行范围、张量布局和 tile 原语分派，在多款 GPU 和 AI 加速器上达到厂商库水平」照搬了机制和「厂商库水平」，没有可写的数字。
- **对比（同批次排在它前面或同分的）**：
  - 2601.19362 Revisiting Parameter Server in LLM Post-Training（A，0.72，第 1）：「achieving up to a 36\% speedup over standard FSDP」「open-sourced at https://github.com/sail-sg/odc」，comment「Accepted in ICLR'26」。点名了 scope 列出的主流基线一类（FSDP）、有数字、有代码，三项都能对上，是本批唯一过 0.70 的。但它同样没有写 GPU 型号和规模，所以也没到 0.75。
  - 2601.17111 Least-Loaded Expert Parallelism（A，0.68，HF 补充论文）：「up to 5x speedup and 4x reduction in peak memory usage compared to standard EP」「~1.9x faster for gpt-oss-120b」。点名了当前模型和量化的加速，没有代码、comment 只有「Preprint」，仍比 TIRx 高 0.02。
  - 2601.19026 Is Finer Better?（E，0.66，同分）：「we report the emergence of a surprising behavior」，命中「findings that change common beliefs」，ICLR 2026，没有加速数据。和 TIRx 同分，说明一篇没有任何数字的编译器论文和一篇只有精度分析的量化格式论文在评分表里是同一个位置。
  - 2601.19213 M2XFP（E，0.64，ASPLOS 2026）：「up to 1.91× speedup and 1.75× energy savings over state-of-the-art accelerators」，有代码。同为 ASPLOS 论文，有数字、有代码，却比 TIRx 低 0.02。我推测 agent 给 TIRx 的那一点额外分数来自「compiler across heterogeneous backends」的覆盖面，而不是来自评分表里的某一项。
- **建议**：
  1. 在 0.70–0.84 一档的 Typical paper 里给 D 方向加一种写法：「An ML compiler, kernel DSL or layout / tiling abstraction that matches or beats vendor libraries (cuBLAS / CUTLASS / FlashAttention class) on two or more current hardware backends, with code released or accepted at a systems venue」，可到 0.70–0.80；并说明对编译器而言「追平厂商库」算作 fair baseline，生成代码量的减少算作「something reusable」。
     - 误伤检查（2026-01-27，ai-infra 标签 30 篇）：摘要含 compiler / vendor / cuBLAS / CUTLASS / Triton / TVM / MLIR / backend / accelerators / abstraction 的只有 2 篇。本篇命中；2601.19213 M2XFP 只有「accelerators」，它是量化格式加硬件单元，对比的是「state-of-the-art accelerators」而不是厂商库，不命中。整批（519 篇，不限标签）里提到 compil / vendor / kernel 的其余论文都是量子电路、同态加密、Rust 重构、核方法等，没有 ai-infra 标签，不受影响。这个条件在本批次只放进 1 篇。
     - 误伤检查（2026-01-08，ai-infra 标签）：2601.04426 XGrammar-2（B，0.68）有「just-in-time compilation」「6x faster compilation than prior structured generation engines」，但它是结构化生成引擎，对比的不是厂商库，不命中；2601.05296 MoEBlaze（A，0.66）有「co-designed kernels」，对比的是「existing MoE frameworks」，不命中；2601.04327 ParaCodex（D，0.47）是写并行代码的 agent，不命中。本批次放进 0 篇。
     - 局限：TIRx 的摘要没有点名硬件和厂商库。如果条件写成「点名的厂商库、点名的硬件」，这一篇反而救不回来；如果接受「vendor-level … across GPUs and AI accelerators」这种没有数字的说法，又和「evidence that is not stated counts as absent」冲突，可能被宣传性摘要利用。我倾向于接受「明确声称追平厂商库 + 两类以上硬件 + 系统会议录用或开源」，三个条件里后两个可以核对。
  2. 即使不改规则，这一篇在日常运行里也会以第 4 名出现在那一期里，⭐ 由主会话读全文后决定；`star hints` 只是参考。所以它的损失比 2608.09867、BDH-CQ 小，修规则的优先级可以排在它们后面。
  3. 回顾入库拿到的是最新版本的元数据（新标题、录用信息），这会让回顾刊的分数系统性地偏高于当天的日常入库。复盘时应把这一点算进去；要比较「当天会怎么打」，需要 v1 的摘要。

### 2601.22076 Where Do the Joules Go? Diagnosing Inference Energy Consumption（批次 2026-01-29）——打分正确

- **标签**：I，score 0.78，`star_candidate` true，star_why「46模型1858配置H100/B200能耗实测，榜单开源」。cats 为 cs.LG、cs.DC；comment 给出公开的 ML.ENERGY Leaderboard 链接；`affiliation` 为空。
- **排名**：相关 30 篇中第 1，第 2 名 0.72（FP8-RL），切线 0.50。是 AI Infra 已分析的三个回顾批次里第一篇 ≥0.75 的论文。
- **为什么打对了**：摘要把规模、真实硬件和数字都写了：「46 models, 7 tasks, and 1,858 different configurations on NVIDIA H100 and B200 GPUs」「LLM task type can lead to 25× energy differences」「GPU utilization differences can result in 3–5× energy differences」，comment 里有公开的榜单。这正是评分表要的「rigorous evidence at real scale plus something reusable」。

### 2601.22813 Quartet II: Accurate LLM Pre-Training in NVFP4 by Improved Unbiased Gradient Estimation（批次 2026-01-30）——低于切线：它所在的那一批 64 篇被一个 agent 全部打成 0.50，再在 12 篇同分里因为池子顺序排到第 19

- **标签**：ai-infra E（量化与高效推理），score 0.50，`star_candidate` false；另有 llm B（预训练与数据）0.50。cats 只有 cs.LG；comment 为空；`code` 为 `https://github.com/IST-DASLab/Quartet-II`（摘要里写了）；`affiliation` 为空。summary_zh 是「改进NVFP4下无偏梯度估计，缩小Blackwell GPU上全量化预训练与FP16的精度差距」，没提 4.2 倍加速和开源 kernel。
- **论文池里的版本**：comment 为空，标题和 v1 一样（`data/retro_plan.json` 记的标题相同），摘要里没有版本或录用信息。
- **排名**：
  - ai-infra 相关 36 篇（标签 37 篇，1 篇低于 0.45）中第 19。0.50 有 12 篇并列（第 11–22 名），本篇在 12 篇里排第 9；高于 0.50 的有 10 篇。第 15 名（切线）0.50，所以它和切线同分，差的是同分里的顺序。
  - 按 `select.py` 的配额：前 7 个名额给 B、C、I、D、A、G、E 各自最高的一篇，E 的名额给了同为 0.50、池子里排在前面的 2601.22716 LoRDS；剩下 8 个名额按分数补到第 15 名，本篇第 19，**不进前 15**，进「其他相关」。
  - llm：相关 158 篇中第 114，0.50 有 38 篇并列，本篇排第 35；切线 0.60，差 0.10。
- **本批 ai-infra 各方向最高分**：B 0.68（2601.22705 CONCUR）、C 0.62、I 0.62、A 0.58、D 0.58、G 0.55、E 0.50、F 0.50、H 0.46。没有 `star_candidate`，0.70 以上 0 篇。E 方向 12 篇相关，最高只有 0.50。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号。
- **诊断**：
  - **这一篇所在的 b7 只有一个分数。** 池子的顺序就是 `split` 的输入顺序，本篇在第 506 位，属于 b7（第 448–511 位）。b7 一共打了 17 个标签（llm 11 个、ai-infra 4 个、diffusion 2 个），**17 个全是 0.50**，没有一个 `star_candidate`。同批其余 9 个 agent 每批都有 9–16 个不同的分数，大多数用了两位小数；b7 一个两位小数都没有。我检查了 `origin/main` 上全部 12 个论文池、140 个子批次，标签 ≥8 个的子批次里，只有这一个不同分数少于 4 个。我推测 b7 的 agent 没有逐篇按评分表打分，而是给所有相关论文填了同一个默认值；依据是全批同分、不用两位小数、没有任何 `star_candidate`，这和 scope 的「Use the whole range and two decimals」直接矛盾。`ingest.py build` 只检查缺结果、未知主题和方向代码，不检查分数分布，所以这个问题没有在入库时被发现。这是汇总里没有的新原因。
  - **按评分表，它应该在 0.55–0.69 一档。** 摘要有真实硬件上的加速数字和代码：「We provide kernels for execution on NVIDIA Blackwell GPUs with up to 4.2x speedup over BF16」「Our code is available at https://github.com/IST-DASLab/Quartet-II」，有端到端训练「up to 1.9B parameters on 38B tokens」，有对 SOTA 的量化对比「more than 2x lower quantization error than SR」。这正是 0.55–0.69 一档的「A complete system or kernel with real-hardware numbers and fair baselines, improving a known technique on a few models」。0.45–0.54 一档对量化论文的描述是「a quantization / pruning paper that reports accuracy but no measured speed-up」，本篇不是这种情况。
  - **它到不了 0.75，这一点是对的。** 0.70–0.84 一档要「Real multi-GPU or cluster results on current models, beating vLLM / SGLang / Megatron-class baselines」。摘要没写用了几张卡，4.2 倍是 kernel 对 BF16 的倍数，没有端到端训练吞吐，也没有和 Transformer Engine 之类主流低精度训练实现比；1.9B 对「pre-training of massive models」来说规模偏小。所以 `star_candidate` false 是规则的正确执行。⭐ 的硬规则（量化论文必须有真实硬件上的加速）它是满足的，能不能 ⭐ 要主会话读全文判断。
  - **正常打分会落在哪里**：同类论文在其他批次的分数是 2601.07475 ARCQuant（01-12，NVFP4 PTQ，「up to 3x speedup over FP16」，RTX 5090 / RTX PRO 6000，有代码，ACL 2026）0.58；2601.19213 M2XFP（01-27，有加速和代码，ASPLOS）0.64；2611.35314 ZenAttention（11-27，4-bit attention，有代码）0.66。我推测 b7 正常打分时本篇在 0.55–0.62。但同批 b3 的 agent 给 2601.22716 LoRDS（有 Triton kernel、「1.5x inference speedup on NVIDIA RTX 4090」）也只打了 0.50，所以 0.50 并非完全不可能；这是推测，我没有重跑打标签。
  - **只要高于 0.50 就进前 15**：高于 0.50 的只有 10 篇。0.52 或 0.55 排第 11，0.58 排第 8。b7 里另外 3 篇 ai-infra 论文（TriSpec、Matterhorn、Float8@2bits）重打后也可能升到 0.50 以上，但 10 + 4 = 14，本篇仍在前 15。
  - **同分顺序**：12 篇 0.50 里排在本篇前面的 8 篇，6 篇带 cs.AI、cs.CR+cs.AI 或 cs.DC，2 篇（2601.23180 TriSpec、2601.22876 Matterhorn）和本篇一样只有 cs.LG、提交时间更晚。`fetch` 按 6 个分类一组查询 arXiv（第一组是 cs.AI、cs.AR、cs.CL、cs.CV、cs.DB、cs.DC），每组内按 `submittedDate` 降序，再按查询顺序去重拼起来。所以池子的顺序是「带第一组分类的论文在前，组内按提交时间从晚到早」，不是严格的 arXiv 编号降序（本池 arXiv 部分有 93 处相邻倒序）。本篇只有 cs.LG，落在第二组，同分时天然排在所有带 cs.AI / cs.DC 的论文后面。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Panferov、Schultheis、Tabesh、Alistarh，打标签时看不到；摘要里的 GitHub 组织名 IST-DASLab 是唯一的出处线索，`affiliation` 也没有据此填写。我推测（依据是我自己的背景知识）这是 IST Austria 的 Alistarh 组在 FP4 训练上的后续工作，标题里的「II」说明有前作，NVFP4 预训练是当时低精度训练的热门方向；这些在打标签时都看不到。
  - llm 的 B 0.50 同样来自 b7。按 llm 评分表，「up to 1.9B parameters」命中 0.45–0.54 一档的「small models only」，正常打分我估计在 0.50–0.56，离切线 0.60 还远，llm 这边的结果不受 b7 影响。
- **对比（同批次排在它前面的）**：
  - 2601.22705 CONCUR（B，0.68，第 1）：「improves batch inference throughput by up to 4.09x on Qwen3-32B and 1.9x on DeepSeek-V3」「compatible with existing LLM serving systems」。点名了当前的大模型、有数字，没有代码。
  - 2601.22362 Understanding Efficiency（I，0.62）：H100 上的量化、批处理和服务配置能耗测量，结论是「lower-precision formats only yield energy gains in compute-bound regimes」「reduce per-request energy by up to 100 times」。没有代码，单一 GPU 型号，比本篇高 0.12。它的加速 / 节能数字并不比本篇的 4.2 倍更硬，我推测差别主要来自打分的 agent 不同（它在 b8，本篇在 b7）。
  - 2601.22442 AsyncMesh（A，0.58，A 方向最高）：同为训练侧，「up to 1B parameters」「matches the performance of the fully synchronous baseline」，没有硬件型号、没有加速倍数、没有代码，规模比本篇还小，高 0.08。
  - 2601.22716 LoRDS（E，0.50，同分，拿到 E 的方向名额）：PTQ + QAT + PEFT，「1.5x inference speedup on NVIDIA RTX 4090」，没有代码。它只因在池子里排在第 227 位（带 cs.AI）而排在本篇前面。
- **#82 新规则**：不变。ai-infra 新增的是编译器 / kernel 抽象一档（「an ML compiler, kernel DSL or layout / tiling abstraction that claims to match or beat vendor libraries … on two or more kinds of current hardware」），本篇是量化训练方法加 kernel，只有 Blackwell 一类硬件，对比的是 BF16，不命中；llm 的三条新增也不适用。classify.md 新增的跨主题一句对它没有影响（它已经有 ai-infra 和 llm 两个标签）。
- **建议**：
  1. `ingest.py build` 增加分数分布检查：某个 `out/b<i>.json` 打了 ≥8 个标签而不同分数 ≤2 个，或者出现最多的一个分数占 ≥60%，打 WARNING 并要求补跑这一批（入库流程第 5 步已经写了「有 WARNING 时检查一下」）。
     - 误伤检查（`origin/main` 上 12 个论文池，140 个有标签的子批次，按 64 篇一批重新切分）：两个条件任一命中的只有 2026-01-30 的 b7（17 个标签、1 个分数、占 100%）。v1 规则下的 11-23 至 11-25 分数是 0.05 的倍数，不同分数最少的是 11-25 的一个子批次（10 个标签、4 个分数），也不命中。这条检查在已有数据里只报 1 次，就是这一次。
     - 补跑 b7 之后，这一期的 AI Infra 应当重新出刊或用 `--must` 处理；回顾刊本来就对本篇用 `--must`，所以这一期不受影响。
  2. 同分打破平局（汇总的 P1）在这一批的效果取决于怎么给信号排序：如果「有代码」和「comment 里有会议」各算一个信号、同信号数时仍按池子顺序，0.50 的 12 篇里带信号的有 6 篇（Float8@2bits 两个，KBVQ-MoE、D²Quant、2601.22487、TriSpec、本篇各一个），本篇在其中排第 6，升到第 16，仍差 1 名；如果「有代码」排在「有会议」前面，本篇进前 15。另外，本池 llm 相关 158 篇里有 40 篇 comment 带录用信息，其中不少是 2026 年 1 月还不存在的「NeurIPS 2026」「ICML 2026」，回顾批次里用会议打破平局会用到当天没有的信息。P1 要定下来的话，我倾向于只用「有代码 / 数据链接」。
  3. 不改评分表。按现行规则本篇就在 0.55–0.69，只要分数被正常打出来就能进前 15；⭐ 由主会话决定。

### 2602.06036 DFlash: Block Diffusion for Flash Speculative Decoding（批次 2026-02-05）——本批第 1 名，0.72 是规则的正确执行：摘要有加速倍数和代码，但没写硬件和模型，对比的 EAGLE-3 不在评分表列出的主流实现里

- **标签**：B（推理服务），score 0.72，`star_candidate` false。cats 只有 cs.CL；comment「Accepted at ICML 2026. Camera-ready version. Code: https://github.com/z-lab/dflash」；`code` 为同一个 GitHub 链接；`affiliation` 为空。只有 ai-infra 一个标签，没有 llm 标签（llm scope 写的是「pure systems/serving work with no model-side contribution (that is AI Infra)」，本池和其他池子里的投机解码论文基本都只打了 ai-infra，处理是一致的）。summary_zh 是「DFlash 用块扩散模型做并行起草，替代自回归草稿模型以提升投机解码的实际加速」，没写「6 倍」「比 EAGLE-3 高 2.5 倍」这两个数字。
- **论文池里的是新版本**：comment 自己写着「Camera-ready version」和 ICML 2026 录用。我推测 2026-02-05 当天日常入库看到的 v1 没有这条录用信息，依据是 ICML 2026 的录用结果在 2 月还没有公布；v1 的摘要和代码链接我没有核对（不联网）。所以当天的分数只会等于或低于 0.72。
- **排名**：ai-infra 相关 43 篇（标签 44 篇，1 篇低于 0.45）中**第 1**，没有同分；第 2 名是 0.64 的 2602.05885 Dr. Kernel，差 0.08。B 方向最高分，方向配额本来就保证它入选。切线：纯按分数第 15 名是 0.55；按 `select.py` 的配额（B、D、A、E、I、H、F 七个方向各取一篇，H、F 最高只有 0.50），实际入选的最低分是 0.50。**不存在进不进前 15 的问题**，问题只在没有 `star_candidate`，`star hints` 为空。
- **本批 ai-infra 各方向最高分**：B 0.72（本篇）、D 0.64（Dr. Kernel）、A 0.62（RL-VLA³）、E 0.62（Quant VideoGen，HF 补充）、I 0.55、H 0.50、F 0.50。0.70 以上只有本篇，0.75 以上 0 篇。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号。
- **诊断**：
  - 摘要有数字、有对照、有代码，所以进了 0.70–0.84 一档：「DFlash achieves over 6x lossless acceleration across a range of models and tasks, delivering up to 2.5x higher speedup than the state-of-the-art speculative decoding method EAGLE-3」，comment 里有代码链接和 ICML 录用。在按现行规则入库的 12 个论文池里，摘要提到投机解码（speculative / draft）的 ai-infra 论文中，0.72 是最高分，其次是 0.66（11-27 的 SpecZip、11-30 的 AdaTree）。agent 已经把它当成这一类里最好的论文。
  - 离 0.75 差的是评分表的头两个权重项。「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：摘要没写 GPU 型号、卡数，模型只写成「a range of models」，按「evidence that is not stated … counts as absent」算没有。「fair baselines (compared against strong mainstream implementations such as vLLM, SGLang, TensorRT-LLM, Megatron, DeepSpeed, FlashAttention …)」：EAGLE-3 是投机解码算法里最强的已发表方法，但不在这份名单里，摘要也没写跑在哪个推理框架上。0.70–0.84 一档的 Typical paper 是「Real multi-GPU or cluster results on current models, beating vLLM / SGLang / Megatron-class baselines, with code released or a production deployment」，本篇满足「code released」，不满足前两项。0.72 落在这一档的下沿，是**规则的正确执行**，属于汇总的原因 1。
  - 评分表不看效果的大小。「比最强的同类方法快 2.5 倍」在投机解码里是很大的差距（同类论文对 EAGLE-3 的提升见下方对比，最多 30%），但评分表的各档按证据是否齐全来分，不按提升幅度，这一点在打分时用不上。这接近原因 4（某些价值维度不在评分表里）：AI Infra 的表是按训练和推理服务**系统**写的，投机解码这类在模型侧改算法、以单卡端到端加速衡量的论文，只能用「系统」的标准去套。
  - 按现行规则入库的 12 个论文池里，0.75 以上的 ai-infra 论文都写了具体硬件和主流基线：2603.05451 FlashAttention-4（0.88，「1.3$\times$ speedup over cuDNN 9.13 and 2.7$\times$ over Triton on B200 GPUs」）、2603.05232 SlideSparse（0.78，「Integrated into vLLM」「A100, H100, B200, RTX 4090 …」）、2608.08482 FlashBoot（0.77，「built on SGLang」「NVL72」「DeepSeek-V4-Pro」）、2601.22076 Joules（0.78，「H100 and B200」「46 models」）。12 个池子里 ai-infra 0.75 以上一共只有这 4 篇，全部点名了 GPU 型号。
  - 重要性来自摘要之外（原因 5），而且在后来的论文池里能看到。`authors` 是 Jian Chen、Yesheng Liang、Zhijian Liu，打标签时看不到。11 月的 5 个论文池里有 8 篇论文的摘要点名 DFlash：2611.31638 Wavefront（「Parallel block drafters such as DFlash and P-EAGLE」）、2611.35534 SpecZip（「DFlash drafters trained on this cache」）、2611.37561 DMTP、2611.34776 DFly2、2611.28349 Grammar-as-a-Drafter、2611.31112、2611.32269 Pando、2611.26358 Beam Model Technical Report。这是发表后被当作基线和起点的直接证据，但入库时不存在。
  - 打标签这一批（b0，池子第 0–63 位）有 13 个不同分数，ai-infra 的 9 个标签从 0.46 到 0.72，分布正常。
- **对比（同批次排在它后面的同方向论文，和别的批次的同类论文）**：
  - 2602.05774 Variational Speculative Decoding（B，0.60）：「achieves up to a 9.6% speedup over EAGLE-3 and 7.9% over ViSpec」，没有代码。对同一个基线，提升只有本篇的零头，低 0.12。
  - 2602.05145 TIDE（B，0.62，SC'26）：「serving-engine-native framework」「up to 1.66$\times$ throughput」「on heterogeneous GPU clusters」。更像评分表要的服务系统，也写了集群，但没点名框架和 GPU，加速倍数小，低 0.10。
  - 2602.06019 Multi-Token Prediction via Self-Distillation（B，0.62）：「decode more than $3\times$ faster at $<5\%$ drop in accuracy on GSM8K」，单一任务、有精度损失、没有代码。
  - 2601.19278 DART（01-27，B，0.62）：思路相近（「Diffusion-Inspired」，一次前向并行预测多个位置），「2.03x--3.44x wall-clock time speedup」「surpassing EAGLE3 by 30% on average」，有代码，没有录用信息。同样没写硬件和模型，加速幅度小于本篇，低 0.10。这说明 agent 确实按幅度和录用信息给本篇多加了分，只是没有越过 0.75。
- **#82 新规则**：不变。ai-infra v6 新增的是编译器 / kernel 抽象一档（「an ML compiler, kernel DSL or layout / tiling abstraction that claims to match or beat vendor libraries … on two or more kinds of current hardware」）和权重项里对应的一句，本篇是投机解码，不命中。classify.md 新增的跨主题一句：本篇的实验是测目标 LLM 的解码加速，研究对象是推理加速而不是 LLM 的能力；我推测按新规则仍然只打 ai-infra，即使多打一个 llm 标签，也不影响 ai-infra 这一期的分数和排名。
- **P7（分数分布检查）**：本池 675 篇按 64 篇一批重新切成 11 个子批次，每批 10–69 个标签、8–14 个不同分数，出现最多的一个分数最多占 23%（b9，69 个标签里 16 个 0.55）。**没有命中**。
- **建议**：
  1. （可选，S7）在 ai-infra 0.70–0.84 一档给推理算法补一种写法：「An inference algorithm (e.g. speculative decoding) that is lossless and beats the strongest published method of its kind by 2× or more end-to-end on several current models, with code released」，可到 0.72–0.80。
     - 误伤检查（全部 15 个论文池，ai-infra 标签、摘要提到 EAGLE / Medusa 的 11 篇）：只有本篇写了对 EAGLE-3 的 2 倍以上提升。其余 10 篇里写了对 EAGLE-3 的幅度的，最多是 DART 的 30%、Pando 的 27%、VSD 的 9.6%、2603.03333 的 1.09 倍；2601.07353 TALON 写的是「consistently outperforms state-of-the-art EAGLE-3, achieving up to 5.16x end-to-end speedup over auto-regressive decoding」，5.16 倍是相对自回归解码，对 EAGLE-3 没写幅度，不命中；SpecZip、Wavefront 等只是提到 EAGLE。这个条件在 15 个池子里只放进 1 篇。
     - 局限：「strongest published method」由作者自己声称，agent 无法核对；本篇也没写硬件和模型，接受它和「evidence that is not stated counts as absent」有冲突，和 S4 的问题一样。另外本篇的 ICML 录用在 v1 里不存在，日常运行里条件中的「code released」也要看 v1 有没有代码链接。
  2. 不做 S7 损失也不大：本篇在日常运行里以第 1 名出现在那一期，⭐ 由主会话读全文决定；`star hints` 为空只是少一个提名。S7 的优先级应低于 S1–S4。
  3. summary_zh 没写「6 倍」和「比 EAGLE-3 高 2.5 倍」，是继 2608.09867、2611.34813、Hot Mess 之后第 4 次看到 summary_zh 漏掉论文最强的一点，支持 P8。

### 2602.18568 RPU -- A Reasoning Processing Unit（批次 2026-02-23）——低于切线：摘要写明是仿真结果，评分表把「Simulator-only」放在 0.20–0.44，F（硬件与体系结构）方向在 19 个池子里最高只有 0.60；HPCA 录用基本没起作用

- **标签**：F（硬件与体系结构），score 0.47，`star_candidate` false。cats 为 cs.AR（主）、cs.AI；comment「To Appear in HPCA, 2026」；`code` 为空；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「提出 chiplet 推理架构，仿真中 Llama3-405B 延迟较 H100 最多降 45.3 倍。」，写了仿真和关键数字。
- **论文池里的版本**：comment 有 HPCA 录用。我推测 v1 当天就有这条 comment，依据是 HPCA 2026 在 2026 年 1 月底到 2 月初召开（我的背景知识，不联网没有核对），录用结果更早，都在这个批次之前。所以这不是回顾入库才带进来的信号。
- **排名**：
  - ai-infra 相关 34 篇（标签 44 篇）中第 23，没有同分。纯按分数第 15 名（切线）0.50，**0.50 有 5 篇并列（第 14–18 名）**。本批 ai-infra 有 12 个不同分数，最高只有 0.62，没有 `star_candidate`。
  - 按 `select.py` 的配额，D、B、I、H、E、F、A 七个方向各取一篇。F 的名额给了 0.50、池子第 29 位的 2602.20083 CQ-CiM；A 的名额给了 0.45 的 2603.06619，所以实际入选的最低分是 0.45。
  - 按 `select.py` 重算：本篇 0.50 时排在 CQ-CiM 后面（池子第 578 位），仍不进；**0.51 就进**，成为 F 的最高分，拿走 F 的配额名额。离前 15 只差 0.04。
- **本批 ai-infra 各方向最高分**：D 0.62（K-Search）、B 0.60（vLLM Semantic Router、KnapSpec）、I 0.58、H 0.55、E 0.55、F 0.50（CQ-CiM 等 4 篇）、A 0.45。
- **热度**：`src` 只有 `arxiv`；历史批次没有热度快照。
- **诊断**：
  - 仿真不是推测，摘要自己写了：「Simulation results show that RPU performs up to 45.3x lower latency and 18.6x higher throughput over an H100 system at ISO-TDP on Llama3-405B.」评分表 0.20–0.44 一档的 Typical paper 是「Simulator-only or toy-scale results, position papers, surveys without new measurements」。照字面，本篇应在 0.44 以下。agent 给了 0.47，比这一档高一点，我推测是把 H100 基线、Llama3-405B 和 HPCA 算了一点分，放在了这一档和 0.45–0.54 一档的边界上。
  - **按「Simulator-only」处理不合理，至少不该和 toy-scale 放在同一档**。scope 的范围明确包括「hardware and architecture for AI: accelerators, memory hierarchy, interconnect, in-/near-memory compute, energy」，而还没流片的加速器设计只能用仿真评估，这是 HPCA、ISCA、MICRO 这类会议的标准做法。本篇的仿真对照的是点名的当前 GPU（H100）、在相同功耗（ISO-TDP）下、跑的是 405B 的当前模型，评估对象的规模是真实的。评分表的权重项（「which GPUs, how many, which models」「compared against strong mainstream implementations such as vLLM …」「production deployment」「open-source system」）全部是为软件系统写的，没有一项能给体系结构论文加分，唯一对得上的是「Simulator-only」这一行。
  - 另一方面，把它压在 0.70 以下是合理的。读者是 AI Infra 工程师，仿真出来的芯片不能直接用；「45.3x」这类数字取决于仿真的假设，本篇的 HBM-CO 是一种设想中的存储（「trades capacity for lower energy and cost」）。scope 的 ⭐ 一节要求「real-hardware measurement at meaningful scale」，本篇按 ⭐ 标准也很难过，回顾刊靠 `--must`。
  - **F 方向整体被压在 0.60 以下，而且分数和摘要证据关系不大**。按现行规则入库的 19 个池子（2026-11-23 至 11-25 三个 v1 池子除外）里 ai-infra F 方向 72 个标签，最高 0.60（2607.23402，在真实 GPU 上做的 warp divergence 测量），0.55 以上 8 个，众数是 0.50（20 个），没有一篇到 0.70。同批的对照见下：没有任何实验的论文拿 0.50，本篇有 H100 对照和 405B 模型拿 0.47。我推测「Simulator-only」这一行只在摘要写出「simulation」时才被触发：2603.04797 Helios（03-05，F，0.58）没写模型和 GPU 型号（「Compared with existing GPU/NMP designs」），也没写评估方法，分数反而高 0.11。不过从整体看，摘要里出现仿真类字眼的 16 个 F 标签中位数 0.465，其余 56 个 0.48，差别不大，所以主要问题是整个方向没有通往高分的档，不是「simulation」一词被系统地扣分。这和原因 10（分析类方向的分数和摘要证据关系不大）是同一种现象，出现在 AI Infra 的硬件方向上。
  - **HPCA 录用基本没起作用**。F 方向 72 个标签里，comment 写了会议或期刊录用的 25 个中位数 0.50、最高 0.58，没写的 47 个中位数 0.46、最高 0.60。HPCA 这种体系结构顶会和 DAC、ISCAS、DATE、FPT 没有被区分开，本篇 0.47 还低于有录用信息的中位数。如果有作用，我推测也只是把它从 0.44 以下抬到了 0.47。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Matthew Adiletta、Gu-Yeon Wei、David Brooks，打标签时看不到。
- **对比（同批次排在它前面的 F 方向论文）**：
  - 2602.20083 CQ-CiM（F，0.50，拿到 F 的配额名额）：comment「Accepted by DAC'26」，摘要没有一个数字、没有基线，只有「To the best of our knowledge, this is the first work to shape data for comprehensive CiM usage on RAG」。证据比本篇少，分数高 0.03，靠池子位置拿走了方向名额。
  - 2603.08732 Fair and Square（F，0.50）：没有 comment，摘要没有实验，只有「A varietiy of architectures implementing these ideas in hardware are described」和「an n bits squaring circuit requires about half the gate count of an nxn multiplier」的门数估算。按评分表应当在 0.44 以下（「without new measurements」），实际 0.50。
  - 2602.19031 SKYLIGHT（F，0.50）：同样是建模评估（「Using SimPhony for system-level modeling」），对照点名了「an NVIDIA RTX PRO 6000 Blackwell GPU」，模型是 ResNet-50。和本篇几乎同类，分数高 0.03。我推测差别在措辞：它写的是「system-level modeling」，本篇写的是「Simulation results」，后者直接对上了评分表的「Simulator-only」。只有这一对论文，不能确定。
- **#82 新规则**：不变。ai-infra v6 新增的是编译器 / kernel 抽象一档和权重项里对应的一句，本篇是芯片体系结构，不命中。classify.md 新增的跨主题一句也不适用。未采纳的 S7（推理算法）不适用。
- **P7（分数分布检查）**：本池 805 篇按 64 篇一批切成 13 个子批次，不同分数最少 9 个，出现最多的一个分数最多占 31%（b5，36 个标签里 11 个 0.50）。本篇所在的 b9（池子第 576–639 位）有 18 个标签、10 个不同分数。**没有命中**。
- **建议**：
  - **S8（新，可选）**：`prompts/scope/ai-infra.md` 给 F 方向写明仿真的位置，例如在评分表下加一句：「For accelerator / chip architecture papers, cycle-level or RTL simulation is the field's standard evidence, not "simulator-only": a design simulated against a named current GPU or accelerator under a matched constraint (iso-TDP, area or cost), on current models at real size (LLMs ≥7B), with numbers, scores 0.55–0.65. Keep "Simulator-only" for software systems that could have been run on real hardware.」上限 0.65 不碰 `star_candidate`，⭐ 一节不改。
    - 能救回：本篇从 0.47 到 0.55 以上，成为 F 方向最高分，按配额进前 15（按 `select.py` 重算，0.55 时排第 10）。
    - 误伤检查（按现行规则入库的 19 个池子，ai-infra 标签）：摘要同时有仿真类字眼（simulation、design space exploration 等）、点名的当前 GPU（H100、A100、B200、RTX、MI300 等）和当前 LLM 或参数规模的有 3 篇。限定在 F 方向后是 2 篇：本篇和 2611.35524 Upright DRAM on Logic（11-27，0.50，「For three models of 8 to 70 billion parameters」「host step time calibrated to H100 runs」）。后者是 7 页的设计空间探索，抬到 0.55 算边缘，但 11-27 的 ai-infra 只有 9 篇相关、全部入选，它的名次从第 7 不变，没有实际影响。第 3 篇 2608.09225（B，0.62，KV cache 时序侧信道）不是 F 方向，不受影响。SKYLIGHT 的模型是 ResNet-50，不命中。
    - 冲突：它放宽了「Simulator-only」这一行，需要 agent 区分「本来就只能仿真的芯片设计」和「可以上真机却只做了仿真的软件系统」；条件写得窄（点名 GPU、匹配约束、当前 LLM 规模、有数字）是为了让这个区分不依赖 agent 的判断。
  - 不建议用会议级别加分。HPCA 在 v1 当天就有，用它加分对日常和回顾批次是一致的，但 F 方向有录用信息的 25 个标签里大部分是 DAC、ISCAS、DATE 这类会议，要分级就得在 scope 里列会议名单，这属于原因 5 的出处信号，和 P1、P4 一起考虑。
  - 不考虑 S8 时，本篇在日常运行里只能靠热点保送和读者 boost，回顾刊用 `--must`。

### 2602.21548 DualPath: Breaking the Storage Bandwidth Bottleneck in Agentic LLM Inference（批次 2026-02-25）——打分正确

- **标签**：B（推理服务），score 0.78，`star_candidate` true，star_why「解耦推理中KV-Cache存储I/O的瓶颈与双路径加载」。cats 只有 cs.DC，comment 为空，`affiliation` 为空。
- **排名**：相关 22 篇中第 1，第 2 名 0.62，切线 0.48。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要写了生产负载和量化结果：「Our evaluation on three models with production agentic workloads」「improves offline inference throughput by up to 1.87×」「improve online serving throughput by an average factor of 1.96× without violating SLO」，对上评分表的「production deployment」和「real-hardware numbers」。没有点名 GPU 型号，也没有和 vLLM / SGLang 比（对照是「our in-house inference system」），仍到了 0.78，所以 DFlash 一节「≥0.75 的 ai-infra 论文都点名了 GPU」不是硬条件，「生产负载」可以顶替。出处（DeepSeek，我推测，依据是 in-house 推理系统和 PD 分离架构的描述）打标签时看不到。

### 2602.24286 CUDA Agent: Large-Scale Agentic RL for High-Performance CUDA Kernel Generation（批次 2026-02-27）——ai-infra 第 2 名、D 方向第一，0.66 是规则的正确执行：摘要没写 GPU、没写开源，「faster rate」是胜率不是加速倍数；LLM 侧按单一领域、单一榜单给了 0.55

- **标签**：ai-infra D（算子与编译），score 0.66，`star_candidate` false；llm F（强化学习与推理），score 0.55，`star_candidate` false。cats 为 cs.LG（主）、cs.AI；comment 为空，`code` 为空，摘要里没有代码链接；`affiliation` 为空。comment 里没有录用信息。summary_zh 是「用大规模 agentic RL 训练模型生成 CUDA 算子，目标超过 torch.compile。」，只写了目标，没写结果。
- **排名（ai-infra）**：ai-infra 标签 29 篇，相关 26 篇，本篇第 2，0.66 只有它一篇。切线（按分数第 15 名）0.50（0.50 有 3 篇，第 15–17 名）。D 方向的配额就是本篇。本批 ai-infra 各方向最高分：I 0.72（2603.10031 AMD Instinct 评测）、D 0.66（本篇）、B 0.62、A 0.58、G 0.57、H 0.55、C 0.52、E 0.50。整批 0 篇 `star_candidate`，0.70 以上 1 篇，不同分数 13 个。
- **排名（llm）**：llm 标签 56 篇，相关 53 篇，本篇第 13。0.55 有 7 篇并列（第 12–18 名），本篇是其中第 2 篇；按配额，E 方向的名额给了第 16 名的 RewardUQ，按分数补位到第 14 名为止，本篇在前 15 里。切线 0.55。本批 llm 最高 0.66（SWE-rebench V2），0 篇 `star_candidate`。
- **热度**：`src` 只有 `arxiv`；四份热度快照里都没有它。
- **诊断（ai-infra）**：
  - 摘要的结果只有一句：「CUDA Agent achieves state-of-the-art results on KernelBench, delivering 100\%, 100\%, and 92\% faster rate over torch.compile on KernelBench Level-1, Level-2, and Level-3 splits, outperforming the strongest proprietary models such as Claude Opus 4.5 and Gemini 3 Pro by about 40\% on the hardest Level-3 setting」。「faster rate」是生成的算子快过 torch.compile 的题目占比，不是加速倍数；摘要没写几何平均加速、没写在哪款 GPU 上测、没写模型规模，也没有代码。
  - 逐项对权重：「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：没写 GPU，按没有算。「fair baselines (… vLLM, SGLang, TensorRT-LLM, Megatron, DeepSpeed, FlashAttention …)」：对比的是 torch.compile 和两个前沿闭源模型。torch.compile 是 PyTorch 自带的编译器，算强基线，但不在 scope 列出的名单里，我推测 agent 只算了一半。「production deployment」「open-source system」：都没有。「findings that change common beliefs」：摘要开头的「LLMs remain uncompetitive with compiler-based systems such as torch.compile」被它推翻了，但写成的是自己的结果，不是测量出来的通行看法被推翻。
  - 0.70–0.84 一档的 Typical paper 是「Real multi-GPU or cluster results on current models, beating vLLM / SGLang / Megatron-class baselines, with code released or a production deployment」，写的是训练和推理服务系统，用 LLM 写算子的论文对不上；0.55–0.69 一档「A complete system or kernel with real-hardware numbers and fair baselines」能对上。0.66 在这一档的上沿，是**规则的正确执行**。
  - 同类论文的分数都在这个位置。全部 24 个池子里，用 LLM 生成或优化算子的 ai-infra 论文有 11 篇：AscendKernelGen 2601.07160（0.60）、AscendCraft 2601.22760（0.58）、Dr. Kernel 2602.05885（0.64）、Fine-Tuning GPT-5 for GPU Kernel Generation 2602.11000（0.66）、KernelBlaster 2602.14293（0.64）、DICE 2602.11715（0.46）、K-Search 2602.19128（0.62）、本篇（0.66）、MobileKernelBench 2603.11935（0.56）、2607.23089（0.60）、KernelShift 2611.29590（0.50，11-23 和 11-25 两个池子各一份）。最高 0.66，只有本篇和 GPT-5 那篇。Dr. Kernel 开源了环境、训练代码、模型和数据（「All resources … are included in https://www.github.com/hkust-nlp/KernelGYM」），也只有 0.64。
- **诊断（llm）**：
  - 0.55 对应 0.45–0.54 一档的「One model family or one benchmark」再往上一点：只有 KernelBench 一个榜单，没写模型规模，没有代码。我推测 agent 还把它看成领域应用（scope 的 FALSE 写着「papers that merely *use* an LLM as a tool for a domain application」），依据是同类论文在 llm 的分数都不高：Dr. Kernel 0.55、GPT-5 那篇 0.45、DICE 0.52，其余 7 篇没有打 llm 标签。
  - 对 LLM 读者，这篇的内容是一个大规模 agentic RL 的配方：「a scalable data synthesis pipeline, a skill-augmented CUDA development environment with automated verification and profiling to provide reliable reward signals, and reinforcement learning algorithmic techniques enabling stable training」，结果在最难的一档上超过 Claude Opus 4.5 和 Gemini 3 Pro 约 40%。这对上权重项「clear, reusable recipes」，但「large-scale」没有任何数字支撑。
- **这是原因 7 的另一种情况**：原因 7 说的是跨主题论文只打了一个标签。这篇两个标签都打了，但每个主题只按自己的维度计分：AI Infra 要硬件、主流系统基线和开源，LLM 要模型规模、多个榜单和开源。论文的价值在两者的结合（RL 训练出来的模型在一个可验证、难度高的系统任务上超过编译器和前沿模型），哪一边的评分表都没有对应的项。两边缺的又是同一类证据：规模、加速倍数、代码。
- 我推测作者来自大机构的 RL 团队，依据是我自己的背景知识（不是池子里的数据）：池子里的 `authors` 有 Qiying Yu，他是 DAPO 的作者之一。打标签的输入没有作者；即使按 P4 把作者加进输入，看到的也只是姓名，没有单位，能不能据此判断出处取决于 agent 认不认识这些名字。
- **对比（同批次排在它前面的）**：
  - 2603.10031 Architecture-Aware LLM Inference Optimization on AMD Instinct GPUs（ai-infra I，0.72，第 1）：「four models spanning 235B to 1 trillion parameters」「on an 8-GPU cluster with 2TB aggregate HBM3e using vLLM v0.14.1」「15,944 and 15,343 tok/s」，comment「40 pages … Technical report」。GPU 型号、模型、主流框架和数字都写了，但它只是一份评测，没有新系统。它比本篇高 0.06，说明评分表对「写清了硬件和数字的测量」给分高于「没写硬件的新方法」。
  - 2603.13281 ICaRus（ai-infra B，0.62，第 3）：「up to 11.1x lower P95 latency and 3.8x higher throughput in multi agent workflow with 8 different models」。有加速倍数，没写硬件、没有主流框架基线、没有代码，比本篇低 0.04。
  - 2602.24110 Recycling Failures（llm F，0.62，F 方向第一）：同方向的 RLVR 算法论文，「increases diversity score by 13.5%」「average accuracy of 46.6% on math reasoning」，没有模型规模和代码。一个常规的 RLVR 改进比本篇在 llm 高 0.07，我推测是因为它属于数学推理这个核心话题，而本篇被看成 CUDA 这个应用领域。
- **新规则（PR #82）下**：ai-infra 的 S4 在 0.70–0.84 一档加了「an ML compiler, kernel DSL or layout / tiling abstraction that claims to match or beat vendor libraries … on two or more kinds of current hardware, with code released or accepted at a systems venue」。本篇是用 RL 训练的写算子模型，不是编译器或抽象；没写硬件；没有代码也没有会议，不命中。权重项新加的「For compilers and kernel abstractions, matching vendor libraries counts as a fair baseline」说的是编译器自身，本篇的基线 torch.compile 是编译器而不是厂商库，我推测分数不变。11 篇同类论文里也没有命中 S4 的：AscendKernelGen 提到「vendor」、有代码，但只有昇腾一类硬件。llm 的 S1–S3 不适用，S5 不影响（两个标签已经都有）。P7：本池 8 个子批次没有命中（≥8 个标签的子批次里单个分数占比最高 0.24，在 b0；b7 只有 5 个标签，不检查）。本篇在 b0（池子第 6 篇），b0 的 7 个 ai-infra 标签里它最高。
- **建议**：
  1. 不改打分规则。缺的是 GPU、加速倍数和代码，「没写的算没有」对这类论文是合理的：同类的 11 篇里，摘要写了几何平均加速和基线的 GPT-5 那篇（「geometric mean speedup of 2.12x」）也只有 0.66，单开一档会把整类论文一起抬上去，而只看摘要分不出哪一篇的结果更可靠。
  2. summary_zh 只写了「目标超过 torch.compile」，没写胜率和超过前沿模型 40% 的结果。这是 P8 记录的现象（summary_zh 漏写结论或数字）的又一例。
  3. 这篇在日常运行里会以 ai-infra 第 2 名出现在那一期里，⭐ 由主会话读全文后决定；回顾刊用 `--must`。

### 2603.12201 IndexCache: Accelerating Sparse Attention via Cross-Layer Index Reuse（批次 2026-03-12）——本批第 2 名，0.68 是规则的正确执行：摘要有真实模型和加速倍数，但没写硬件、没和主流框架比、没有代码

- **标签**：B（推理服务），score 0.68，`star_candidate` false。cats 为 cs.CL（主）、cs.LG；comment 为空；`code` 为空，摘要里也没有代码链接；`affiliation` 为空。只有 ai-infra 一个标签，没有 llm 标签。summary_zh 是「让 DeepSeek 稀疏注意力的多数层复用相邻层的 top-k 索引，减少 75% 的 indexer 计算（30B DSA 模型）」，没写「prefill 1.82 倍、decode 1.48 倍」这两个端到端加速数字。
- **论文池里的版本**：comment 为空，摘要里没有录用或版本信息，看不出和 v1 有没有差别（不联网，没有核对）。
- **排名**：
  - ai-infra 相关 28 篇（标签 30 篇）中第 2。0.68 有 2 篇并列（第 2–3 名：本篇、2603.11504 LongFlow），本篇在池子第 35 位、LongFlow 在第 277 位，所以本篇拿走了 B 的方向名额。纯按分数第 15 名（切线）0.55，0.55 有 2 篇。
  - 按 `select.py` 的配额（C、B、E、D、I、G、A 七个方向各取一篇），本篇靠方向配额入选；就算 LongFlow 排在前面，本篇也会在补位阶段以第 3 名进入。本篇降到 0.55 仍在前 15，降到 0.52 才会掉出去。**不存在进不进前 15 的问题**，问题只在没有 `star_candidate`：本批 ai-infra 没有一篇 ≥0.75，`star hints` 为空。
- **本批 ai-infra 各方向最高分**：C 0.70（2603.11438 NCCLbpf）、B 0.68（本篇、LongFlow）、E 0.66（2603.11486 Quantized Inference for OneRec-V2）、D 0.64（2603.09229 Flash-KMeans，HF 补充）、I 0.58、G 0.57、A 0.55（OpenClaw-RL，HF 补充）、H 0.52。0.70 以上只有 NCCLbpf 一篇，0.75 以上 0 篇。
- **热度**：`src` 只有 `arxiv`，没有 HF / HN 信号；历史批次没有热度快照，排序只按分数。
- **诊断**：
  - 摘要有真实模型和加速倍数：「Experimental results on a 30B DSA model show that IndexCache can remove 75% of indexer computations with negligible quality degradation, achieving up to 1.82$\times$ prefill speedup and 1.48$\times$ decode speedup compared to standard DSA」，以及「further confirmed by our preliminary experiments on the production-scale GLM-5 model」。对应 0.55–0.69 一档的「A complete system or kernel with real-hardware numbers and fair baselines, improving a known technique on a few models」。
  - 离 0.70–0.84 一档差的是评分表的头两个权重项和「code released or a production deployment」。「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：模型写了（30B DSA、GLM-5），GPU 型号和卡数没写。「fair baselines (compared against strong mainstream implementations such as vLLM, SGLang, TensorRT-LLM …)」：对照是「standard DSA」，也就是同一个注意力算法不做复用，摘要没写跑在哪个推理框架上。GLM-5 上的实验是「preliminary experiments」，不是部署；没有代码。按「evidence that is not stated (scale, baselines, release) counts as absent」，这几项都算没有。0.68 是 0.55–0.69 一档的上沿，是**规则的正确执行**，属于汇总的原因 1。
  - 和 DFlash 一节的结论对照。那一节写的是「12 个池子里 ai-infra 0.75 以上一共只有这 4 篇，全部点名了 GPU 型号」。加上 2026-02-16、02-17、03-12 三个池子后，按现行规则入库的池子是 15 个，ai-infra 相关 437 篇，≥0.75 的是 5 篇：FlashAttention-4（0.88）、SlideSparse（0.78）、Joules（0.78）、FlashBoot（0.77），以及 02-16 的 2602.13692 ThunderAgent（0.78）。ThunderAgent 的摘要**没有点名 GPU**，它写的是「an LLM inference engine (e.g., vLLM) and a tool orchestrator (e.g., Kubernetes)」「1.5-3.6x throughput improvements in serving … compared to state-of-the-art inference systems」，并给出了 GitHub 链接。所以准确的说法是：5 篇 ≥0.75 都至少点名了 GPU 型号或主流框架之一（4 篇点名 GPU），而且都有对照的数字。本篇两样都没有，也没有代码，停在 0.68 和这个规律一致。
  - 同一个规律在 0.68–0.72 之间也看得到：本批唯一 0.70 的 NCCLbpf 写了「Evaluations on 8x NVIDIA B300 GPUs」和对照「NCCL's default」，没有代码；15 个池子里 0.68 的 ai-infra 论文 11 篇，其中 8 篇（包括本篇）既没写 GPU 型号也没点名主流框架。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Yushi Bai、Qian Dong、Ting Jiang、Xin Lv、Zhengxiao Du、Aohan Zeng，打标签时看不到。我推测（依据是作者名单、摘要里的「production-scale GLM-5」，以及第二天 02-17 池子里的 2602.15763 GLM-5 技术报告，llm A 0.90）这是 GLM 团队对自家生产模型注意力的优化；「DSA 是 production-grade solution」「在 GLM-5 上做了实验」这两句是摘要里离「production deployment」最近的地方，但都没写部署。
  - 本篇没有 llm 标签。llm scope 的范围里有「architectures: attention variants」，本篇的 training-aware 版本要用蒸馏损失重新训练 indexer，改的是模型的注意力结构；同批的 2603.02188 Multi-Head Low-Rank Attention 同时打了 ai-infra B 0.62 和 llm C 0.62。我推测 agent 把本篇当成纯推理加速，依据是 summary_zh 只写了「减少 indexer 计算」。这接近原因 7（跨主题只打了一个标签），但影响不大：本批 llm 的切线是 0.62，C 方向最高 0.76，本篇在 llm 里大概也在切线附近。
  - 打标签这一批（b0，池子第 0–63 位）有 17 个不同分数，ai-infra 的 6 个标签从 0.46 到 0.68，分布正常。
- **对比（同批次排在它前面或同分的）**：
  - 2603.11438 NCCLbpf（C，0.70，第 1）：「Evaluations on 8x NVIDIA B300 GPUs connected via NVLink」「80-130 ns overhead per tuner decision」「improves AllReduce throughput by up to 27% over NCCL's default」。点名了 GPU 型号和卡数，对照是主流库 NCCL，没有代码。提升幅度（27%）比本篇小，却高 0.02，差别正好在评分表要的「which GPUs, how many」和主流基线上。
  - 2603.11504 LongFlow（B，0.68，同分）：「a custom kernel that fuses FlashAttention, importance estimation, and token eviction」「up to an 11.8 times throughput improvement with 80% KV cache compression」。没写模型、GPU 和对照框架，加速数字更大。两篇各缺一部分证据，同分是合理的。
  - 2603.12118 Cornserve（B，0.66）：comment「CAIS 2026 Demo track | Open source at https://github.com/cornserve-ai/cornserve」，「Built on Kubernetes」「up to 3.81$\times$ higher throughput and 5.79$\times$ lower tail latency」。有代码、有框架，但没写模型和硬件，比本篇低 0.02。
- **#82 新规则**：不变。ai-infra v6 新增的是编译器 / kernel 抽象一档（「an ML compiler, kernel DSL or layout / tiling abstraction that claims to match or beat vendor libraries … on two or more kinds of current hardware」）和权重项里对应的一句，本篇是注意力算法上的复用，不是编译器或 kernel 抽象，也没声称追平厂商库。classify.md 新增的跨主题一句（「A paper whose main experiments evaluate a topic's models … also belongs to that topic」）针对的是用别的主题的模型做评测对象的论文；本篇的研究对象就是 LLM 的注意力，我推测按新规则仍然只打 ai-infra，即使多一个 llm 标签，也不影响 ai-infra 这一期的分数和排名。未采纳的 S7（推理算法对最强同类方法 2 倍以上）也不命中：本篇对照的是不复用的 DSA 本身，加速 1.48–1.82 倍。
- **P7（分数分布检查）**：本池 573 篇按 64 篇一批重新切成 9 个子批次，每批 15–58 个标签、11–18 个不同分数，出现最多的一个分数最多占 31%（b4，35 个标签里 11 个 0.50）。**没有命中**。
- **建议**：不改打分规则。
  - 本篇离 0.75 差的是 GPU、主流框架和代码三项，三项摘要里都没有；放宽任何一项都会和「没写的算没有」冲突，而且 15 个池子里 0.68 的 ai-infra 论文有 8 篇处在同样的位置，放宽会一起抬上去。
  - 本篇在日常运行里会以第 2 名出现在那一期正文，⭐ 由主会话读全文决定。损失和 DFlash 同类：少了一个 ⭐ 提名。回顾刊用 `--must`，不受影响。
  - summary_zh 没写 1.82 倍和 1.48 倍，是第 5 次看到 summary_zh 漏掉论文最强的一点，支持 P8。

### 2604.04921 TriAttention: Efficient Long Reasoning with Trigonometric KV Compression（批次 2026-04-06）——进了前 15（第 7），0.58 是规则的正确执行：摘要有代码和倍数，但没写模型、GPU 型号和主流框架，只有一个榜单；本批 ai-infra 没有 `star_candidate`

- **标签**：ai-infra B（推理服务），score 0.58，`star_candidate` false；llm D（长上下文），score 0.50。cats 为 cs.CL（主）、cs.CV；comment「Code is available at https://github.com/WeianMao/triattention」；`affiliation` 为空。summary_zh「利用 RoPE 之前 Q/K 向量的集中性估计 key 重要性，压缩长推理的 KV Cache」，没写 2.5 倍吞吐、10.7 倍显存和「与 Full Attention 精度持平」。
- **论文池里的版本**：comment 只有代码链接，没有录用信息。
- **排名（ai-infra）**：
  - ai-infra 标签 55 篇，相关 38 篇，11 个不同分数。本篇第 7。0.58 有 2 篇并列（本篇在池子第 11 位，2604.03446 在第 564 位），本篇排在前面。纯按分数第 15 名（切线）0.52，0.52 有 7 篇并列（第 11–17 名）；方向配额给了 H 0.48 和 A 0.45，实际入选最低分 0.45。
  - B 方向的配额名额给了 0.62 的 2604.04451 Chorus，本篇在补位阶段进入。按 `select.py` 重算：降到 0.52 仍在前 15。**不存在进不进前 15 的问题**，问题只在没有 `star_candidate`：本批 ai-infra 最高 0.66，0.70 以上 0 篇，`star hints` 为空。
- **本批 ai-infra 各方向最高分**：G 0.66（2604.04745 Execution-Idle）、B 0.62（Chorus、GENSERVE、AEGIS 三篇并列）、D 0.62、E 0.60、F 0.55、H 0.48、A 0.45。
- **排名（llm）**：llm 标签 174 篇、相关 138 篇中第 77；0.50 有 32 篇并列，本篇排第一个。切线 0.60。D 方向只有 2 篇，最高是 0.60 的 2605.20201 ProxyCoT（池子第 40 位）。按 `select.py` 重算，本篇的 llm 分数到 0.60 就会拿走 D 的方向名额（池子第 11 位在前）。
- **热度**：`src` 只有 `arxiv`；历史批次没有热度快照。
- **诊断**：
  - 摘要有评分表认可的几样证据：代码（comment 和 `code`），具体倍数「On AIME25 with 32K-token generation, TriAttention matches Full Attention reasoning accuracy while achieving 2.5x higher throughput or 10.7x KV memory reduction」，和对同类方法的比较「whereas leading baselines achieve only about half the accuracy at the same efficiency」。
  - 缺的是评分表头两个权重项。「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：没写模型名和规模，GPU 只写了「a single consumer GPU」，没有型号。「fair baselines (compared against strong mainstream implementations such as vLLM, SGLang …)」：对照是没点名的「leading baselines」和 Full Attention 本身，没写跑在哪个推理框架上。榜单只有 AIME25 一个。0.45–0.54 一档写的是「Single-GPU or single-model evaluation」，0.55–0.69 一档是「A complete system or kernel with real-hardware numbers and fair baselines」，0.58 在两档之间偏下，是**规则的正确执行**，属于汇总的原因 1。
  - 摘要最后一句「TriAttention enables OpenClaw deployment on a single consumer GPU」是摘要里离「deployment」最近的地方。我推测 agent 没有把它当成部署证据：OpenClaw 是 2026 年流行的 agent 产品，但 scope 的「production deployment」指的是服务方的生产系统，这句话说的是能在消费级显卡上跑起来，按条文也不该计分。
  - 摘要里有一个机制层面的发现：「in the pre-RoPE space … Q and K vectors are highly concentrated around fixed non-zero centers and remain stable across positions」，并由此解释注意力偏好特定距离。这在 llm 那边对应「findings that change common beliefs」，但 llm 侧按「One model family or one benchmark」给了 0.50，和 CUDA Agent 一样，两个主题各按自己的维度计分（原因 12 末尾提到的跨主题情况）。
  - 重要性来自摘要之外（原因 5）。`authors` 打标签时看不到；我推测本篇的分量来自开源实现被广泛使用和它对 RoPE 前空间的观察，依据只有读者的点名，池子里没有热度数据。
- **对比**：
  - 2604.04451 Chorus（B，0.62，本批 B 方向第一）：「Chorus achieves up to 45\% speedup on industrial 4-step distilled models, where prior intra-request caching approaches are ineffective」。只有一个百分比，没有代码，没写模型和 GPU，比本篇高 0.04。两篇缺的证据差不多，0.04 的差距在同档的噪声范围内。
  - 2604.03950 Diagonal-Tiled Mixed-Precision Attention（D，0.62）：「Extensive empirical evaluations on NVIDIA B200 GPUs」「We release our code」，没有具体数字。点名了 GPU 型号、有代码，比本篇高 0.04，差别正是「which GPUs」这一项。
  - 跨批次的同类：2601.07891 KVzap（2026-01-12，B，0.70）：「On Qwen3-8B, Llama-3.1-8B-Instruct, and Qwen3-32B」「achieves $2$--$4\times$ KV cache compression with negligible accuracy loss」「state-of-the-art performance on the KVpress leaderboard」，代码在 NVIDIA/kvpress。同为 KV 压缩、同有代码，多出来的是三个点名的当前模型和一个公开榜单，高 0.12，仍不到 0.75。
- **#82 新规则**：不变。ai-infra v6 新增的编译器 / kernel 抽象一档不适用（本篇是 KV 选择算法）。未采纳的 S7（「lossless, ≥2× end-to-end vs the strongest same-class method, several current models, code」）也不命中：2.5 倍是相对 Full Attention，不是相对最强同类方法；摘要没写模型。classify.md 新增的跨主题一句不改变本篇的标签。
- **P7（分数分布检查）**：本池 815 篇切成 13 个子批次，每批 9–46 个标签，出现最多的一个分数最多占 22%。本篇所在的 b0 有 46 个标签、15 个不同分数，最多的占 15%。**没有命中**。
- **建议**：不改打分规则。
  - 考察过一条：「KV 压缩类方法有代码、给出倍数、声称精度无损」可以加分。误伤检查（26 个现行规则池子的 ai-infra B、E 方向）：同时满足这三条的有 6 篇，KVzap 0.70、2611.35314 ZenAttention 0.66、2603.10899 LookaheadKV 0.60、2602.14209 MAGE 0.58、本篇 0.58、2603.00188 ST-Lite 0.57。只看摘要分不出本篇和 LookaheadKV、MAGE、ST-Lite，抬一篇就要一起抬四篇，不建议。
  - 本篇在日常运行里以第 7 名出现在那一期正文，⭐ 由主会话读全文决定，热起来后热点保送会补 ⭐。回顾刊用 `--must`，不受影响。
  - summary_zh 没写 2.5 倍、10.7 倍和精度持平，支持 P8。

### 2604.05091 MegaTrain: Full Precision Training of 100B+ Parameter Large Language Models on a Single GPU（批次 2026-04-07）——打分正确

- **标签**：A（训练系统），score 0.76，`star_candidate` true，star_why「单卡训120B，吞吐1.84倍于ZeRO-3卸载」。cats 为 cs.CL（主）、cs.DC、cs.OS；comment 为空，没有代码链接，`affiliation` 为空。
- **排名**：ai-infra 标签 34 篇、相关 20 篇中第 1；第 2 名 0.66（2604.06036 CodecSight），切线 0.50。本批唯一的 `star_candidate`。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要把评分表的头两个权重项都写成了可核对的话：硬件「On a single H200 GPU with 1.5TB host memory」「on a single GH200」，规模「trains models up to 120B parameters」「7B model training with 512k token context」，主流基线和数字「1.84$\times$ the training throughput of DeepSpeed ZeRO-3 with CPU offloading when training 14B models」（DeepSpeed 在权重项点名的主流实现里）。没有代码、没有生产部署，仍到 0.76，和汇总里「≥0.75 的 ai-infra 论文都点名了 GPU 型号或主流框架」一致，本篇两样都有。
- **值得记的一点**：0.45–0.54 一档的 Typical paper 写的是「Single-GPU or single-model evaluation」，本篇恰好是单卡。agent 把「单卡」当成了贡献本身（单卡训 120B），没有当成证据单薄，这是对的。说明评分表这一句没有被机械套用。
- **#82 新规则、P7**：新规则都不适用，分数不变。本池 572 篇切成 9 个子批次，出现最多的一个分数最多占 31%（b4）；本篇所在的 b6 有 36 个标签、16 个不同分数。没有命中。

### 2604.06664 Foundry: Template-Based CUDA Graph Context Materialization for Fast LLM Serving Cold Start（批次 2026-04-08）——进了前 15（第 4），0.61 是规则的正确执行：有 235B 模型和「10 分钟降到 3.9 秒」，但没写 GPU、没点名推理框架、没有代码；同为冷启动的 FlashBoot 写了这几样，到 0.77

- **标签**：B（推理服务），score 0.61，`star_candidate` false。cats 为 cs.DC（主）、cs.LG；comment 为空；`code` 为空，摘要里也没有代码链接；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「用模板物化 CUDA Graph 执行上下文，省去冷启动时耗时数十秒到数分钟的图捕获。」，没写「Qwen3-235B-A22B 从 10 分钟降到 3.9 秒」。
- **论文池里的版本**：comment 为空，没有录用信息。
- **排名**：
  - ai-infra 标签 35 篇，相关 30 篇，12 个不同分数。本篇第 4，0.61 只有本篇一篇。切线 0.50。
  - 方向配额给了 A、B、I、F、D、H、E，B 的名额给了 0.68 的 2604.07173 InfiniLoRA，本篇在补位阶段进入。按 `select.py` 重算，方向打成 B、D 或 A，降到 0.51 都还在前 15。**不存在进不进前 15 的问题**，问题只在没有 `star_candidate`：本批 ai-infra 最高 0.70，0.75 以上 0 篇，`star hints` 为空。
- **本批 ai-infra 各方向最高分**：A 0.70（2604.06956 NestPipe）、B 0.68（InfiniLoRA）、I 0.52、F 0.52、D 0.52、H 0.50、E 0.50（HF 补充）、G 0.45。
- **热度**：`src` 只有 `arxiv`；历史批次没有热度快照。
- **诊断**：
  - 摘要的证据比同批大多数论文具体：「Across dense and MoE models up to 235B parameters, Foundry reduces cold-start latency by up to 99%, cutting the initialization time of Qwen3-235B-A22B from 10 minutes to 3.9 seconds while preserving the throughput gains of CUDA graphs」，还有多卡部署「a single-GPU offline capture to generate templates for multi-GPU deployments」。模型和规模写了，数字写了。
  - 缺的是 GPU 型号、主流基线和发布。对照只写成「Existing approaches either rely on brittle kernel-specific patching or heavyweight process-level checkpoint/restore」，没点名，也没给对它们的数字；10 分钟是 CUDA graph 捕获本身的耗时，摘要没说是哪个推理框架的启动流程。我推测这 10 分钟就是 vLLM / SGLang 一类引擎默认启动时的图捕获，这样的话它实际上就是和主流实现比，但摘要没写，按「evidence that is not stated (scale, baselines, release) counts as absent」不能算。没有代码，没有生产部署。0.70–0.84 一档要「beating vLLM / SGLang / Megatron-class baselines, with code released or a production deployment」，一项都没对上；0.61 在 0.55–0.69 一档的中间，是**规则的正确执行**，属于汇总的原因 1。
  - 26 个现行规则池子里 ai-infra 相关 751 篇，≥0.75 的 12 篇都至少有下面一样：点名 GPU 型号或主流框架（9 篇），写了生产负载（DualPath、Valve），或写了「scaling efficiently to tens of thousands of GPUs」（veScale-FSDP）。本篇一样都没有，停在 0.61 和这个规律一致。
  - 冷启动是 scope 范围里的问题（「autoscaling」属于推理服务），评分表的权重项按吞吐类系统写，但「faster, cheaper, more reliably」都算，冷启动论文没有吃亏，见下面 FlashBoot 的对比。
- **对比**：
  - 2604.06956 NestPipe（A，0.70，本批第 1）：「Experiments on production GPU and NPU clusters with 1,536 workers demonstrate that NestPipe achieves up to 3.06x speedup and 94.07% scaling efficiency」。生产集群、卡数、数字都写了，没有代码，0.70。
  - 2604.07173 InfiniLoRA（B，0.68）：comment「SIGOPS ATC 2026 camera-ready version」（4 月 8 日当天还没有这条录用信息，是回顾入库拿到新版本的又一例），「an average $3.05\times$ increase in serviceable request rate under strict latency SLOs」。没写模型、GPU、框架，靠倍数和录用信息高本篇 0.07。
  - 2604.06370 ForkKV（B，0.62）：「up to 3.0x the throughput of state-of-the-art multi-LoRA serving systems」，没点名系统、模型和 GPU，没有代码，和本篇只差 0.01。
  - 跨批次的同类：2608.08482 FlashBoot（2026-08-10，B，0.77，`star_candidate`）同样解决冷启动：「a … weight-loading subsystem built on SGLang」「In experiments on NVL72 with DeepSeek-V4-Pro and DeepSeek-V4-Flash」「accelerates single-node weight loading by up to 50x (from 20.1 s to 0.4 s)」「Our code will be made publicly available」。话题、数字量级和本篇相当，多出来的正是点名的硬件（GB300 NVL72）、主流框架（SGLang）、当前旗舰模型和代码，高 0.16。
- **#82 新规则**：不变。ai-infra v6 新增的编译器 / kernel 抽象一档不适用（本篇是服务运行时）。未采纳的 S7 针对推理算法，也不适用。
- **P7（分数分布检查）**：本池 540 篇切成 9 个子批次，每批 10–43 个标签，出现最多的一个分数最多占 29%（b1）。本篇所在的 b4 有 23 个标签、17 个不同分数，最多的占 13%。**没有命中**。
- **建议**：不改打分规则。本篇离 0.75 差的是 GPU、主流框架、代码三项，FlashBoot 说明写出来就能到；放宽会和「没写的算没有」冲突，也会把 ForkKV、Chorus 这类同样没点名基线的论文一起抬上去。日常运行里本篇以第 4 名出现在正文，⭐ 由主会话决定。summary_zh 没写「10 分钟降到 3.9 秒」，支持 P8。

### 2604.13327 Event Tensor: A Unified Abstraction for Compiling Dynamic Megakernel（批次 2026-04-15）——进了前 15（第 2，D 方向第一），0.66 是规则的正确执行：摘要没有一个数字，没写 GPU、没点名对照；和 TIRx 出自同一组作者、拿同一个分，但 #82 的 S4 救不了它

- **标签**：D（算子与编译），score 0.66，`star_candidate` false。cats 为 cs.DC（主）、cs.LG、cs.PL；comment 为「16 pages. 18 figures. accepted in MLSys 2026. References corrected」；`code` 为空；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「提出 Event Tensor 抽象与编译器，为动态形状和数据相关计算生成持久化 megakernel，降低 LLM 推理延迟和预热开销。」
- **论文池里的版本**：「References corrected」说明这不是 v1。我推测 v1 就已经写了 MLSys 2026 录用，依据是 MLSys 的录用通知一般在会前几个月发出，4 月 15 日投稿时会议已经临近；这一点我没有核对（不联网）。所以和 TIRx 的 ASPLOS 2027 不同，这条录用信息当天大概率也能看到。
- **排名**：标签 29 篇、相关 23 篇、11 个不同分数。本篇第 2，0.66 只有本篇一篇。切线 0.50（0.50 有 6 篇，第 10–15 名）。它也是 D 方向的最高分，方向配额本来就保证入选。**不存在进不进前 15 的问题**，问题只在没有 `star_candidate`：本批只有第 1 名 2605.23918（0.78）是提名。
- **本批 ai-infra 各方向最高分**：G 0.78（2605.23918 Model Parking Tax）、D 0.66（本篇）、A 0.62、B 0.62、H 0.52、E 0.50、F 0.50。
- **热度**：`src` 只有 `arxiv`。
- **诊断**：
  - 摘要里的结果只有一句：「Evaluations show that ETC achieves state-of-the-art LLM serving latency while significantly reducing system warmup overhead」。没有数字，没写 GPU，没写和哪个系统比（vLLM、SGLang、Mirage 一类 megakernel 系统都没出现），没有代码。按「evidence that is not stated (scale, baselines, release) counts as absent」，权重项的硬件、规模、基线、开源都算缺失。6 个池子 ai-infra 相关 204 篇里，摘要声称 state-of-the-art 的 39 篇，本篇是少数一个数字都没有的。0.66 在 0.55–0.69 一档的上沿，属于汇总的原因 1；我推测那几分来自 MLSys 录用和「unified compiler abstraction」的覆盖面。
  - **和 TIRx 对照**。池子里存的作者（打标签时看不到）显示两篇的前几位作者基本相同：TIRx 是 Bohan Hou、Hongyi Jin、Guanjie Wang、…、Jinqi Chen，本篇是 Hongyi Jin、Bohan Hou、Guanjie Wang、Ruihang Lai、Jinqi Chen、Zihao Ye。两篇都是 D 方向 0.66，都有系统会议录用，都没有数字、没有代码、没写机构。这说明评分表对这一组作者的编译器工作给出的分数是稳定的，也说明原因 5（出处看不到）对两篇的作用一样。
  - 但两篇的结果写法不同，所以 #82 的 S4 只覆盖 TIRx。S4 的条件是「claims to match or beat vendor libraries (cuBLAS / CUTLASS / FlashAttention class) on two or more kinds of current hardware, with code released or accepted at a systems venue」。TIRx 写的是「vendor-level performance across the latest GPUs and AI accelerators」，三条都满足；本篇是 megakernel 编译器，对照对象是整个推理服务的延迟，摘要只提到「Modern GPU workloads」，没有厂商库、只有一类硬件，只满足「accepted at a systems venue」一条。新加的权重句「matching vendor libraries counts as a fair baseline, and less hand-written low-level code counts as something reusable」也用不上。按 S4，本篇分数不变。
  - 本篇的结果是推理服务的端到端延迟，按评分表应当和 B 方向一样，要点名 vLLM / SGLang 类基线才能过 0.70。它缺的就是这一项，和汇总里 Foundry 的情况相同。
- **对比**：
  - 2605.23918 The Model Parking Tax（G，0.78，第 1，`star_candidate`）：「18 days of production telemetry (335,267 idle samples, 14 H100 GPUs)」「controlled experiments on four architectures (H100, A100, L40S, B200)」「A single driver flag … recovers roughly 95-100% of this overhead」。生产遥测、四种 GPU、数字和「idle power depends not on the resident model but on whether a CUDA context exists」这一推翻常见做法的结论都有，命中 0.70 以上和「findings that change common beliefs」。
  - 2604.13226 KV Packet（B，0.62）：comment「Accepted at NeurIPS 2026 … camera-ready」（4 月 15 日当天还没有，是回顾入库拿到新版本的又一例），有代码，点名了「Llama-3.1 and Qwen-3」和对照「CacheBlend, EPIC, and SAM-KV」，但没有数字、没写 GPU。证据比本篇具体，低 0.04。
  - 2604.13847 SparseBalance（A，0.62）：「up to a 1.33× end-to-end speedup」，没写 GPU、模型和基线，没有代码。
  - 跨批次：TIRx（2026-01-27，D，0.66，第 4）见上。
- **#82 新规则**：S4 不适用（见诊断），分数不变。
  - 误伤检查（S4 在本批和另外 5 个 4 月批次）：6 个池子 ai-infra 标签里摘要提到 compiler、vendor、cuBLAS、CUTLASS、Triton、MLIR、megakernel 等的有 29 篇，按 S4 的三个条件逐篇看，**0 篇命中**：TCL（04-14，0.55）跨 CPU 和 GPU，但对照是 Tenset-MLP，没有代码和录用；Forge-UGC（04-14，0.55）只有 Intel NPU 一类硬件；CODO（04-14，0.50）有 ISCA 2026 和代码，但只在 FPGA 上、对照是「SOTA frameworks」；AsyncSparse（04-20，0.56）超过 cuBLAS / cuSPARSE，但只有一类 GPU、没有代码和录用；AutoSP（04-30，0.72）跨 NVIDIA 和 AMD，对照是手写基线、没有代码和录用；CUDA Tile 评测（04-27，0.66）是评测不是新抽象；CuLifter（04-30，MICRO 2026）是二进制提升工具，不声称追平厂商库。
- **P7**：本池 477 篇切成 8 个子批次，出现最多的一个分数最多占 26%（b3）；本篇所在的 b4 有 21 个标签、12 个不同分数，最多的占 19%。没有命中。
- **建议**：不再加规则。把 S4 放宽成「编译器 / 抽象 + 系统会议录用 + 声称 state-of-the-art」就能覆盖本篇，限定 D 方向时 6 个池子只放进本篇，但那等于接受一句没有数字、没有对照的话，和「没写的算没有」的冲突比 S4 更大。本篇在日常运行里是第 2 名，⭐ 由主会话读全文后决定，损失和 TIRx 一样小。

### 2604.17172 UCCL-Zip: Lossless Compression Supercharged GPU Communication（批次 2026-04-20）——本批第 1（单独 0.68），整批 63 篇相关论文没有一篇到 0.70：本篇有具名的 NCCL、vLLM 和两个数字，缺 GPU、规模和代码；标题改过，回顾拿到的是新版本

- **标签**：C（通信与网络），score 0.68，`star_candidate` false。cats 为 cs.DC（主）、cs.AI；comment 为空；`code` 为空，摘要里也没有代码链接；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「把无损压缩集成进 GPU 点对点与集合通信原语，不改接口也不引入数值误差。」，没写 47.5%、10% 两个数字。
- **论文池里的版本**：读者点名的 v1 标题是「CCCL: In-GPU Compression-Coupled Collective…」，池子里是现在的 UCCL-Zip，摘要里的「Uzip-P2P」「Uzip-NCCL」也是新名字，所以摘要很可能也改过。v1 的摘要我没有核对（不联网）。新标题多了「UCCL」这个项目名，我推测（依据是我自己的背景知识）UCCL 是一个开源的 GPU 通信库，新标题把本篇挂到了它下面；但摘要没写开源，star_why 和 summary_zh 也都没提，按规则开源这一项仍算缺失，看不出新标题抬了分。comment 为空，没有录用信息。所以和 TIRx 不同，新版本大概没有让分数偏高，仍按「回顾批次的分数是日常运行的上限」看。
- **排名**：ai-infra 标签 83 篇、相关 63 篇、15 个不同分数。本篇第 1，0.68 只有本篇一篇（交给我的说明里写的「并列第 1」不对：第 2 名是两篇 0.66）。切线 0.56。C 方向最高分，入选没有问题；问题在于整批没有 `star_candidate`，`star hints` 为空。
- **本批 ai-infra 各方向最高分**：C 0.68（本篇）、B 0.66（2604.16682 KAIROS）、D 0.66（2511.15915 AccelOpt，HF 补充）、F 0.63（2604.17862 M100）、E 0.60、H 0.58、A 0.58、Z 0.55、G 0.50、I 0.50。
- **热度**：`src` 只有 `arxiv`。
- **为什么本批最高只有 0.68**：
  - 本批是 1,097 篇的大批次，切成 18 个子批次，每个子批次的 ai-infra 标签只有 1–10 个，各子批次的最高分在 0.46–0.68 之间。最高分出在本篇所在的 b9。
  - 汇总原因 1 的规律在这一批同样成立：现行规则下 ≥0.75 的 ai-infra 论文都点名了 GPU 型号或主流框架，或写了生产负载。本批相关 63 篇里同时点名了 GPU 型号和主流框架的只有 SLO-Guard（A100、vLLM、有代码，0.58）和 Sarus Suite（H200、Megatron，0.50），它们的贡献本身小（服务参数调优、HPC 容器）。点名了 GPU 的 DuQuant++（Blackwell，0.58）、EcoShift（A100 / H100，0.45）也不高，说明点名 GPU 是必要条件、不是充分条件。整批没有一篇把「当前 GPU + 主流基线 + 大幅数字 + 代码」写全，所以没有 0.70 以上的论文，是这一批的摘要本身没有给出顶档要的证据，不是打分压低了。
  - 本篇在这一批里证据最全：点名了 NCCL（「integrates compression into NCCL's persistent kernel model」），在 vLLM 上测了端到端（「reduces vLLM end-to-end inference latency by up to 10%」），在 RL 权重同步上有「up to 47.5%」。缺的是 GPU 型号和卡数、模型规模、代码。10% 的端到端收益也只是「gains of the expected size」。0.68 是 0.55–0.69 一档的上沿，规则执行正确。
- **对比**：
  - 2604.16682 KAIROS（B，0.66）：「an average of 27% (up to 39.8%) power reduction while meeting the performance targets」，没写 GPU、模型和基线，没有代码，比本篇低 0.02。
  - 2511.15915 AccelOpt（D，0.66，HF 补充）：在 Trainium 1 / 2 上「from 49% to 61%」峰值吞吐占比，有代码。硬件和代码都有，但对照是自建的 NKIBench 和「Claude Sonnet 4」，不是主流实现。
  - 2604.17862 M100（F，0.63）：comment「Accepted to appear at ISCA 2026 Industry Track」，摘要写了理想汽车的芯片，「outperforms GPGPU architectures in AD applications」，没有数字。F 方向在原因 11 里最高只有 0.60，本篇靠工业界量产芯片到 0.63。
  - 跨批次：2604.05091 MegaTrain（04-07，0.76）写了「a single H200 GPU」「1.84× the training throughput of DeepSpeed ZeRO-3」；FlashBoot（08-10，0.77）写了 NVL72、SGLang、DeepSeek-V4 和代码。本篇如果摘要写了 GPU 型号和集群规模、并说明开源，按同样的规律可以到 0.75。
- **#82 新规则**：不变。S4 针对编译器，本篇是通信库，不适用。
- **P7**：本池 1,097 篇切成 18 个子批次，出现最多的一个分数最多占 40%（b5，43 个标签），没到 60%；本篇所在的 b9 有 35 个标签、11 个不同分数，最多的占 23%。没有命中。
- **建议**：不改打分规则。本篇差的是 GPU、规模、代码三项，和 Foundry 一样。整批没有 `star_candidate` 时 ⭐ 由主会话从 shown 里决定，本篇是第 1 名，会被读到。summary_zh 没写两个数字，支持 P8。

### 2604.19241 UniEP: Unified Expert-Parallel MoE MegaKernel for LLM Training（批次 2026-04-21）——进了前 15（第 3，A 方向第一），0.66 是规则的正确执行：写了 Hopper 集群，但加速只有 1.03–1.38 倍，对照没点名，没写模型和代码

- **标签**：A（训练系统），score 0.66，`star_candidate` false。cats 只有 cs.DC；comment 为空，没有录用信息；`code` 为空；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「把 MoE 通信与计算融合进 MegaKernel 并保证数值一致，在 Hopper 集群上比现有工作快 1.03 到 1.38 倍。」
- **排名**：ai-infra 标签 29 篇、相关 19 篇、11 个不同分数。本篇第 3，0.66 只有本篇一篇；前两名是两篇 0.68。切线 0.46（方向配额把 D 方向唯一的 0.46 Flash-SemiCRF 放了进来，按分数补位的最后一篇是 0.47）。A 方向最高分，入选没有问题；问题只在没有 `star_candidate`，本批 0 篇。
- **本批 ai-infra 各方向最高分**：B 0.68（2604.19503 ReaLB）、E 0.68（2604.19157 SAW-INT4）、A 0.66（本篇）、I 0.55、H 0.50、F 0.50、D 0.46。
- **热度**：`src` 只有 `arxiv`。
- **诊断**：
  - 摘要写了硬件「We evaluate UniEP on GPU clusters equipped with NVIDIA Hopper GPUs」，结果是「1.03$\times$-1.38$\times$ speedups over state-of-the-art work」。对照没有点名（DeepEP、Megatron 的 EP 实现、Comet 之类都没出现），卡数、模型、MoE 配置都没写，没有代码。Megatron-LM 在摘要里出现过一次，但是作为「adoption within production-grade frameworks like Megatron-LM remains conservative」的背景，不是对照。下限 1.03 倍说明有的配置几乎没有收益。按评分表，这是「A complete system or kernel with real-hardware numbers and fair baselines, improving a known technique」，0.55–0.69 一档，0.66 在上沿，属于原因 1。
  - 本篇的另一项贡献是「a deterministic token ordering mechanism that guarantees numerical consistency with sequential execution」，即激进的通信计算重叠下仍和顺序执行逐位一致。这对生产训练有用，但评分表的权重项里没有「数值正确性」这一维，只能算进「something reusable」。我推测 agent 给的分数里已经算了这一点，依据是 summary_zh 专门写了「保证数值一致」。
  - 出处看不到（原因 5）。池子里存的作者是 Size Zheng、Xuegui Zheng、Li-wen Chang、Jidong Zhai，我推测（依据是我自己的背景知识）这是做 MoE 通信重叠的工业界团队和清华的合作，摘要和 comment 都没写机构。
- **对比**：
  - 2604.19503 ReaLB（B，0.68，第 1）：「1.79$\times$ MoE compute speedup while limiting average accuracy degradation to within 1%」，用到「FP4 Tensor Cores」，没写 GPU 型号、模型和基线。比本篇少了具名硬件，但倍数更大，高 0.02。
  - 2604.19157 SAW-INT4（E，0.68，第 2）：结论是「a simple design--token-wise INT4 quantization with block-diagonal Hadamard rotation--consistently achieves the best accuracy-efficiency trade-off」，并且「zero measurable end-to-end overhead」，有「findings that change common beliefs」的味道，没写模型和 GPU。
  - 2604.19654 FEPLB（A，0.60）：「On GLM-5's MoE layers (128 experts, no auxiliary loss, up to 16 H100 GPUs)」「reduces the token straggler by 51-70%」，点名了 DeepEP 和 FasterMoE。具名的 GPU、卡数、模型、基线比本篇全，分数却低 0.06。我推测原因是 comment「6 pages」让它像短文，结果是 straggler 指标不是端到端加速；两篇在不同的子批次（b0、b2），由不同的 agent 打分，这 0.06 的差也有分数在 0.60–0.68 之间不稳定的成分（原因 2）。
- **#82 新规则**：不变。本篇是训练系统，S4 的编译器一档不适用（它的「MegaKernel」「unified abstraction」是 EP 的实现方式，没有追平厂商库、跨硬件的说法）。
- **P7**：本池 519 篇切成 9 个子批次，出现最多的一个分数占比最高的是 b8（4 个标签里 50%），标签不到 8 个，不检查；其余子批次最多 34%（b3）。本篇所在的 b2 有 38 个标签、14 个不同分数，最多的占 18%。没有命中。
- **建议**：不改打分规则。1.03–1.38 倍、没有具名基线，本来就在 0.70 以下；写了 H100 卡数、模型和基线的 FEPLB 反而低 0.06，说明这一档里的排序有随机成分，但两篇都在前 15，不影响入选。日常运行里本篇是第 3 名，⭐ 由主会话决定。

### 2604.27085 Efficient Training on Multiple Consumer GPUs with RoundPipe（批次 2026-04-30）——打分正确

- **标签**：A（训练系统），score 0.75，`star_candidate` true，star_why「消费级 GPU 近零气泡流水线，开源且加速 2 倍」。cats 为 cs.DC（主）、cs.AI、cs.LG；comment 为 GitHub 和项目主页链接，没有录用信息；`code` 为 https://github.com/ITcarrot/RoundPipe。
- **排名**：ai-infra 标签 30 篇、相关 21 篇中第 1，第 2 名 0.73（2604.26779，NeMo-RL 里做投机解码），第 3 名 0.72（AutoSP），切线 0.50。本批唯一的 `star_candidate`。
- **热度**：`src` 只有 `arxiv`。
- **为什么打对了**：摘要把评分表要的几样都写成了可核对的话：硬件和卡数「Evaluations on an 8$\times$ RTX 4090 server」，模型规模「when fine-tuning 1.7B to 32B models」，当前旗舰模型「enables LoRA fine-tuning of the Qwen3-235B model with 31K sequence length on a single server」，数字「1.48--2.16$\times$ speedups」，发布「RoundPipe has been open-sourced as a Python library」加 comment 里的仓库。和汇总里「≥0.75 的 ai-infra 论文都点名了 GPU 型号或主流框架」一致。
- **值得记的一点**：对照只写成「state-of-the-art baselines」，没有点名；单台服务器也谈不上「cluster results」。所以 0.75 正好落在提名线上，再少一项就拿不到提名。和 MegaTrain（单卡，0.76）一样，agent 把「消费级 GPU / 单机」当成贡献本身，没有按「Single-GPU or single-model evaluation」压分，这是对的。
- **#82 新规则、P7**：新规则都不适用，分数不变。本池 535 篇切成 9 个子批次，出现最多的一个分数最多占 21%（b6）；本篇所在的 b5 有 34 个标签、18 个不同分数，最多的占 18%。没有命中。

### 2605.03375 Tutti: Making SSD-Backed KV Cache Practical for Long-Context LLM Serving（批次 2026-05-05）——第 2（0.73），按规则打分正确：点名了 vLLM 和 LMCache、有数字，但没写 GPU、模型和代码

- **标签**：B（推理服务），score 0.73，`star_candidate` false。cats 只有 cs.OS；comment 为空；没有代码链接，`affiliation` 为空。summary_zh「构建GPU中心的KV cache对象存储，使SSD后备的前缀缓存在vLLM上TTFT降低78.3%」。
- **规则版本**：新规则（ai-infra v6）。
- **排名**：相关 22 篇中第 2，0.73 只有它一篇；切线（第 15 名）0.47，入选没有悬念。第 1 是 VDCores（D，0.76），本批唯一的 `star_candidate`。B 方向 4 篇，本篇最高，第二高 0.55。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它，排序只按分。
- **诊断**：
  - 对照评分表的权重项：
    - 「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：摘要没有 GPU 型号、卡数和模型名，只有「GPU Direct Storage (GDS)」「NVMe SSDs」。算没有。
    - 「fair baselines (compared against strong mainstream implementations such as vLLM, SGLang …)」：命中。「integrated it to vLLM」，对照是「the state-of-the-art GDS-enabled, SSD-backed LMCache」。
    - 「production deployment」「open-source system」：都没有。
    - 数字：「reduces TTFT by 78.3% under strict SLO constraints and improves the achievable request rate by 2x. The serving cost is reduced by 27%」。
  - 0.70–0.84 一档的 Typical paper 是「Real multi-GPU or cluster results on current models, beating vLLM / SGLang / Megatron-class baselines, with code released or a production deployment」。本篇只满足「beating … baselines」一项，0.73 落在这一档下部，是**规则的正确执行**。这是原因 1 在 AI Infra 的形式。
  - 本篇修正了原因 1 里的一句话。汇总写的是「≥0.75 的都至少点名了 GPU 型号或主流框架」；本篇点名了主流框架（vLLM、LMCache）、有大幅数字，仍停在 0.73。按关键词粗筛 37 个现行规则池子里 ai-infra ≥0.75 的 19 篇，在「点名 GPU / 点名主流框架或厂商库 / 有代码」三项里占两项以上的 14 篇；只占一项的 2 篇（Joules、Model Parking Tax，都是测量类、都点名了 GPU）；三项都没有的 3 篇，靠生产负载（DualPath、Valve）或大模型规模（2605.02960 ZeRO-Prefill「On Qwen3-235B-A22B across four hardware/precision configurations」）。本篇只占「框架」一项，不是测量类，也没有规模。
  - 同一话题在旧批次有对照：DualPath（2026-02-25，0.78）也是 KV cache 存储带宽，靠的是生产负载。
- **对比（同批次）**：
  - 2605.03190 VDCores（D，0.76，`star_candidate`）：「Across four LLM inference workloads on GH200, H100, and RTX 6000 Pro GPUs … improves decoding throughput by 24% on average」「reducing kernel programming and specialization effort by 90%」「We have open sourced VDCores」。点名三款 GPU、有代码，提升幅度比 Tutti 小得多，但两项证据齐全，高 0.03。它的「少写 90% 的底层代码」正是 #82 给编译器类加的那句「less hand-written low-level code counts as something reusable」。
  - 2607.02521 Tile-Level Activation Overlap（D，0.62）：「Qwen-2.5 models (0.5B-72B) on NVIDIA H100」「up to 2.47x speedup over PyTorch」。有 GPU 和模型，但对照是 PyTorch，没有代码，低 0.11。
- **建议**：不改规则。本篇稳定进前 3，缺的 GPU 型号和代码都是摘要没写的证据。和 Foundry / FlashBoot 一样，摘要把 GPU 和代码写全的论文才过 0.75。

### 2605.13779 MinT: Managed Infrastructure for Training and Serving Millions of LLMs（批次 2026-05-13）——打分正确

- **标签**：A（训练系统），score 0.76，`star_candidate` true，star_why「1T 级 LoRA RL 与百万适配器服务系统」。没有 llm 标签（RL 训练系统按 scope 归 AI Infra A，正确）。cats 为 cs.LG（主）、cs.AI、cs.DC；comment「30 pages, technical report」，没有录用信息；`code` 为空，`affiliation` 为空。summary_zh「LoRA 后训练与在线服务的托管系统，基础模型常驻，在超过 1T 参数模型上验证训练与服务，百万级适配器目录。」，漏写了摘要里全部加速数字（18.3 倍、2.85 倍、1.77 倍、8.5–8.7 倍），是 P8 的又一例。
- **排名**：标签 49 篇、相关 38 篇、11 个不同分数。本篇第 1，和 2605.13734 KVServe（B，0.76，SIGCOMM、集成进 vLLM、JCT 提速 9 倍）同分，按池子顺序排在前面；两篇都是 `star_candidate`。第 3 名只有 0.62。
- **诊断**：AI Infra 原因 1 里统计过，≥0.75 的论文大多在「GPU 型号 / 主流框架或厂商库 / 代码」里占两项以上。本篇三项都没有：没写 GPU，对照是自己的做法（「Instead of materializing each policy as a merged full checkpoint」、串行 GRPO），没写代码。它和 ZeRO-Prefill 一样靠规模过线：「training and serving validated beyond 1T total parameters」「10^6-scale addressable catalogs」「thousand-adapter active waves at cluster scale」，再加 4 组实测数字（「reduces the measured step by 18.3x on a 4B dense model and 2.85x on a 30B MoE」等）。评分表的「Real multi-GPU or cluster results on current models」它满足；「managed infrastructure … behind a service interface」我推测被当成了生产系统的信号。0.76 合乎评分表。
- **旁证**：2608.09819 Macaron-V1（2026-08-10，llm A 0.72）的摘要写着「The supporting infrastructure includes the post-training platform MinT」，说明 MinT 后来确实用在了一份模型报告里。这条信息 05-13 时看不到，没有参与打分。
- **#82 新规则**：S4 只管编译器 / 内核抽象，不适用；v7 的「or deployed in production」是之后才合并的，也不适用。
- **P7**：本篇在 b0（38 个标签、24 个不同分数，最多的一个值占 13%），没有命中。
- **建议**：不改。

### 2605.17613 VeriCache: Turning Lossy KV Cache into Lossless LLM Inference（批次 2026-05-18）——进了前 15（第 4，B 方向第一），0.72 是规则的正确执行：摘要没写 GPU、模型、主流框架和代码，正文里有的这几样都没进摘要；它所在的 b7 原本被整批打成 0.50，没有 P7 补跑它会落到第 30

- **标签**：B（推理服务），score 0.72，`star_candidate` false。cats 为 cs.AR（主）、cs.LG；comment 为空；`code` 为空，`affiliation` 为空。没有 llm 标签（研究对象是推理系统，正确）。summary_zh「用压缩 KV 起草、完整 KV 验证，输出与全量 KV 完全一致，吞吐最高达 4 倍。」，写了结论和数字。
- **规则版本**：ai-infra v6（#161 写明）。S4 只管编译器 / 内核抽象，不适用。
- **排名**：标签 86 篇、相关 62 篇、19 个不同分数。0.72 有两篇：2605.18683 EPIC（C）和本篇，按池子顺序 EPIC 在前，本篇第 4。前两名是 LongLive-2.0（A，0.74）和 OSCAR（E，0.74）。本批 ai-infra ≥0.70 的 6 篇，没有一篇 ≥0.75，也没有 `star_candidate`。B 方向 14 篇，本篇最高。按分数的第 14 名是 Charon（0.61），第 15 个名额是 F 方向的保底，给了 0.52 的 LLMForge；已发布的这一期和这个模拟一致。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照和 `data/boosts.jsonl` 里都没有它。
- **诊断**：
  - 对照评分表的权重项：
    - 「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：摘要没有 GPU 型号、卡数和模型名。算没有。
    - 「fair baselines (compared against strong mainstream implementations such as vLLM, SGLang …)」：对照只有「full-KV inference」，也就是不压缩的自己；「composes with traditional speculative decoding」说的是能叠加，不是对比。算没有。
    - 「production deployment」「open-source system」：都没有。
    - 数字：「VeriCache achieves up to 4X higher throughput than full-KV inference while producing identical outputs」。
  - 在原因 1 统计的「GPU 型号 / 主流框架或厂商库 / 代码」三项里，本篇一项都不占。原因 1 里只占一项的 Tutti 是 0.73，三项都没有、又没有生产负载或大模型规模的论文没有一篇过 0.75。0.72 已经在这一档的下部偏上。我推测抬分的是两句定性的主张，「the first inference framework that ensures the same output as full-KV-cache decoding」和「their outputs increasingly diverge … which leads to catastrophic failures in code generation and tool calling」，后者被当成了「findings that change common beliefs」。依据是同批同话题、证据同样少的 KVDrive（B，0.60，「up to 1.74x higher throughput compared to state-of-the-art works」，对照没点名、没写 GPU 和代码）低了 0.12。
  - 正文里有的证据摘要都没写。已发布的 ⭐ 精读写着：「端到端实验建在 vLLM 和 LMCache 上，24B、32B 模型各用一张 RTX PRO 6000，Llama-70B 用两张 H100 NVL」，对照里有 EAGLE-3 和 SparseSpec。这几样如果写进摘要，就占了 GPU 和框架两项，按原因 1 的统计大概率过 0.75。这是原因 1 的又一例：摘要笼统的好论文在入库时分不出来。
  - 精读也说明 0.72 不算低：「摘要里的『最高 4 倍』来自 VeriCache 叠加 EAGLE 的结果，VeriCache 单独在主实验里最高 2.73 倍」「规模上最多两张 GPU，部分质量评测只有 20 到 50 个样本，论文也没给代码地址」。本篇的 ⭐ 来自 `--must`。
  - 出处：精读的 `affiliation` 是「芝加哥大学、Tensormesh、三星半导体、微软研究院」，打标签时看不到。我推测（依据是我自己的背景知识）作者组就是做 LMCache 的那一组，读者看重它可能和这一点有关；这是原因 5 的情形。
- **S7 的误伤检查**：S7（可选）的条件是「无损、对最强同类方法 2 倍以上端到端提升、多个当前模型、有代码」。本篇满足「无损」，4 倍是对不压缩的自己，不是对最强同类方法；没写模型，没有代码。S7 救不了它，也不会因为它变得更宽。
- **P7**：本篇在池子的第 454 位，属于 b7（第 448–511 位）。b7 和 b5 是这次 P7 命中的两个子批次（见本节末尾的「P7 的命中频率」），本篇现在的 0.72 是补跑那个 agent 打的分。本批的 HF / HN 补充论文全部排在 1,233 篇 arXiv 论文之后，`build` 的去重只删补充论文，所以 b5、b7 的边界和当时一致。按 #161 的说明把 b5 的分数改回 0.0、b7 改回 0.50 重新模拟（假设补跑前后打上标签的论文相同）：相关论文从 62 篇降到 57 篇（b5 的 Guard 0.70 等 5 篇掉到 `min_score` 以下），本篇 0.50，在 8 篇 0.50 里排第 30，切线仍是 0.52，进不了前 15。这是 P7 上线后第一次在点名论文上起作用，情形和 Quartet II（2026-01-30 b7 整批 0.50，排第 19）相同。
- **对比（同批次）**：
  - 2605.17757 OSCAR（E，0.74）：「integrating into modern serving engines such as SGLang and vLLM」「On Qwen3-4B-Thinking-2507 and Qwen3-8B … Qwen3-32B and GLM-4.7 (358B parameters)」「boosts multi-request throughput by up to 7.8×」。点名了框架和多个模型、有数字，没写 GPU、没有代码，0.74。
  - 2605.18739 LongLive-2.0（A，0.74）：comment「Code, model, and demos are available at https://github.com/NVlabs/LongLive」，「For inference on Blackwell GPUs」「up to 2.15x speedup in training, and 1.84x in inference」。有代码，GPU 只写到架构名，0.74。本批两篇各占两项左右的论文都停在 0.74，没有一篇过线。
  - 2605.18071 KVDrive（B，0.60）：同为 KV cache 多级卸载，证据和本篇同样少，见上。
- **建议**：不改规则。本篇在日常运行中会入选，⭐ 由主会话读全文决定；缺的 GPU、框架和代码都是摘要没写的证据。P7 这次保住了它的分数。

### 2605.22781 DeltaBox: Millisecond-Scale Sandbox Checkpoint and Rollback for Stateful AI Agents（批次 2026-05-21）——进了前 15（第 2，H 方向第一），0.68 是规则的正确执行：有代码和 ATC 录用，但对照没点名、只有一个任务；AI Infra 的 H 方向里，沙箱和操作系统一侧的论文在 60 个池子里最高都是 0.68

- **标签**：H（Agent 基础设施），score 0.68，`star_candidate` false。cats 为 cs.OS（主）、cs.AI；comment「16 pages, 9 figures, 3 tables. Accepted to SIGOPS ATC 2026」；`code` 为 https://github.com/delta-box；`affiliation` 为空。没有 llm 标签（研究对象是沙箱系统，正确）。summary_zh「只复制相邻检查点间的状态差异，把智能体沙箱 checkpoint/restore 延迟降到毫秒级。」，漏了 10.83 ms、1.86 ms 两个数字和开源，是 P8 的又一例。
- **标题改过**：`data/retro_plan.json` 记的标题是「DeltaBox: Scaling Stateful AI Agents with Millisecond-Level Sandbox Checkpoint/Rollback」，论文池里（也就是打标签时看到的）是现在的标题。我推测 retro_plan 记的是早一版的标题，ATC 录用的 comment 也可能是后来加的；不联网核对不了。按文首的说明，回顾批次的分数当作日常运行的上限。
- **规则版本**：ai-infra v6（#162 写明）。S4 不适用。
- **排名**：标签 41 篇、相关 34 篇、14 个不同分数。0.68 有两篇：本篇和 HF 补充论文 2605.19660 OScaR（E），本篇是本批 arXiv 论文、排在补充论文前面，第 2。第 1 是 2605.22014 LiveR（A，0.72）。本批 ai-infra 没有 ≥0.75 的论文，也没有 `star_candidate`。H 方向 6 篇，本篇最高，第二高 SpecHop 0.57。切线（第 15 名）0.55。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 对照评分表的权重项：
    - 「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：沙箱的检查点和回滚是 CPU 和操作系统一侧的工作，摘要只有「On SWE-bench」，没有规模和模型。
    - 「fair baselines」：摘要写的是「Existing mechanisms duplicate the entire state, causing hundreds of milliseconds to seconds of latency per C/R」，没有点名任何一个系统。评分表举的主流实现（vLLM、SGLang、TensorRT-LLM、Megatron、DeepSpeed、FlashAttention）全是 GPU 训练和推理框架，沙箱的对照（E2B、Firecracker、CRIU）不在其中，摘要也没写。
    - 「open-source system」：命中，「DeltaBox is open-sourced at https://github.com/delta-box」。
    - 数字：「hides its checkpoint work (10.83 ms) under inference and rolls back in a mean 1.86 ms」。
  - 0.70–0.84 一档的 Typical paper「Real multi-GPU or cluster results on current models, beating vLLM / SGLang / Megatron-class baselines, with code released or a production deployment」，本篇只有代码一项；0.55–0.69 一档的「A complete system or kernel with real-hardware numbers and fair baselines」它基本满足，0.68 在这一档的顶部，是**规则的正确执行**。
  - SIGOPS ATC 录用没有加分，和「录用信息没有被系统地用来加分」一致。
  - 60 个池子里 ai-infra 的 H 方向标签 340 个、相关 215 个，≥0.70 只有 2 篇，都在 GPU 推理一侧、都和 vLLM 比：2602.13692 ThunderAgent（0.78，「compared to state-of-the-art inference systems」、摘要前文点名 vLLM、开源）和 2605.00528 SAGA（0.72，「On a 64-GPU cluster … over vLLM v0.15.1」）。沙箱和操作系统一侧的 H 方向论文最高是 0.68：本篇、2611.35212 Ambar（11-27）、2602.09345 AgentCgroup（02-10），其次是 2611.22171 Readie（0.64）、2605.17320 TClone（0.62）。这一侧的论文摘要都没点名对照系统（Ambar 写的是「Compared to conventional frameworks」），所以停在 0.68 首先是摘要证据的问题；评分表的主流对照全是 GPU 框架，是次要原因。情形和原因 11（F 方向没有通往高分的档）相近，但没有 F 方向那样明确的分档压制。
  - 精读的保留意见也说明 0.68 合理：「E2B 恢复时间的 61% 花在等重启后的智能体响应，DeltaBox 正是靠不重启虚拟机省掉这一步，所以 230 倍里有一部分是拿隔离强度换的」「RL 部分的 GPU 占用率 … 是把分别测得的时间代入公式算出来的，没有跑真实的 RL 训练。全部实验在一台服务器上、只用 SWE-bench 一类任务」。本篇的 ⭐ 来自 `--must`。
- **对比**：
  - 2605.17320 TClone（05-18，H，0.62）：同一个问题，给计算机使用 agent 的工作区做分叉和回滚。点名了对照「reduces total task latency by 1.9x and 1.5x over KVM and CRIU」，没有代码、没有录用。本篇有代码、有录用、有毫秒级数字，高 0.06。
  - 2605.22014 LiveR（同批，A，0.72）：「We implement LiveR atop Megatron-LM and PyTorch and evaluate it end-to-end on a multi-node GPU cluster」「accelerates reconfiguration by 14×-23× over checkpoint/restart baselines」。点名了主流框架和集群规模，没有代码，比本篇高 0.04。
- **建议**：不改。可以考虑在 H 方向把 E2B、Firecracker、gVisor、CRIU 这类沙箱写进「mainstream implementations」，但本篇的摘要一个都没点名，这条改动救不回本篇，暂不建议。

### 2606.30560 TraceLab: Characterizing Coding Agent Workloads for LLM Serving（批次 2026-06-29）——第 2（0.70），按规则打分正确：真实使用数据和开源数据集够进 0.70–0.84 档，但摘要没有一个分析结论的数字，也没有硬件、对照和「推翻常见看法」的说法

- **标签**：I（评测与性能分析），score 0.70，`star_candidate` false。没有 llm 标签：研究对象是服务系统的负载，llm scope 的 FALSE 写着「pure systems/serving work with no model-side contribution (that is AI Infra)」，不打是对的。cats 为 cs.LG（主）、cs.AI、cs.PF；comment 为空；`code` 为 https://github.com/uw-syfi/TraceLab.git；`affiliation` 为空（摘要里的项目网址是 tracelab.cs.washington.edu，classify.md 只要求填「stated in the abstract or comment」的机构，网址不算写明，留空合乎规则）。summary_zh「发布约4300个Claude Code与Codex会话的真实轨迹，分析编码Agent的长循环与服务负载特征。」
- **规则版本**：ai-infra v6 或 v7（见第三批一节）；S4 与本篇无关，两个版本的分数一样。
- **排名**：标签 61 篇、相关 42 篇、15 个不同分数，第 2（单独 0.70）。第 1 是 2606.30634 One-Step Gradient Delay is Not a Barrier for Large-Scale Asynchronous Pipeline Parallel LLM Pretraining（A，0.76，本批唯一的 `star_candidate`，star_why「推翻异步流水线必不稳定的看法，验证到 10B」）；第 3–5 名都是 0.68。I 方向相关 3 篇，另外两篇都是 0.50。切线 0.55，入选没有悬念。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 对照评分表的权重项：
    - 「measured on real hardware at meaningful scale (which GPUs, how many, which models)」：本篇是负载轨迹，不在硬件上测性能。规模是数据规模：「roughly 4,300 coding-agent sessions, containing about 350,000 LLM steps and 430,000 tool calls」。模型没有点名，只写了「multiple agents and model families」和两个产品名「Claude Code and Codex」。
    - 「fair baselines」：刻画类论文，不适用。
    - 「production deployment」：没有。数据来自「our own day-to-day use」，是一个组自己的使用记录，不是服务商的线上负载。
    - 「open-source system」：命中。「We release the dataset, trace collection pipeline, and analysis code」。
    - 「findings that change common beliefs」：结论是「long autonomous loops, long contexts with short outputs, diverse and heavily-tailed tool calls, and high but imperfect prefix cache hit rates」，四条都没有数字（例如命中率是多少），也没有说哪条和通行看法相反；后面的「concrete opportunities」是建议，没有实现和测量。
  - 0.70–0.84 档要「rigorous evidence at real scale plus something reusable or surprising」。本篇有「reusable」（数据集和采集工具）和真实使用的数据规模，没有「surprising」，0.70 落在这一档的底部，是**规则的正确执行**。
  - 和 I 方向 ≥0.75 的测量论文比，差在硬件、数字和反常识的结论：
    - 2601.22076 Where Do the Joules Go?（2026-01-29，I 0.78）：「46 models, 7 tasks, and 1,858 different configurations on NVIDIA H100 and B200 GPUs」「LLM task type can lead to 25× energy differences」，有公开的榜单。
    - 2605.23918 The Model Parking Tax（2026-04-15，G 0.78）：「18 days of production telemetry (335,267 idle samples, 14 H100 GPUs)」，四种 GPU，「idle power depends not on the resident model but on whether a CUDA context exists」。生产遥测、数字和反常识结论都有。
    - 原因 1 统计的 ai-infra ≥0.75 里，只占一项证据的 2 篇正是这两篇测量论文，它们都点名了 GPU。本篇没有 GPU 可点名，四条发现也没有数字。
  - 和同类的刻画论文比，本篇已经是最高的：
    - 2605.26297 Agentic AI Workload Characteristics（2026-05-26，I 0.64，comment「IISWC 2026」）：「across reasoning and non-reasoning Gemma and Qwen configurations on five agentic benchmarks」，负载来自基准，不是真实使用；没有发布。
    - 2606.06448 Agent Memory: Characterization and System Implications（2026-06-04，I 0.62）：十个记忆系统、两个基准，没有数字和发布。
    - 2606.16824 CacheWise（2026-06-15，B 0.63）：同样收集了「real-world coding assistant traces」，在此之上做了 vLLM 里的 KV cache 管理，「reduces KVCache evictions by up to 2-2.6x」。没写轨迹规模，没写发布数据集，系统部分的提升也只到 0.55–0.69 档。
    - 本篇比这三篇高 0.06–0.08，差别在真实使用的轨迹、写明的规模和发布。评分表对「真实负载 + 开源数据集」是给了分的。
  - 0.70 和 0.75 之间的距离在打分波动的量级上。同一篇论文在两个池子各打一次的情况（见第三批一节）：SPEED-Bench（I 方向基准，摘要和 comment 一字不差）在 02-10 打 0.74、在 04-14 打 0.66；One-Step Gradient Delay 在 06-29 打 0.76、在 06-30 打 0.74。我推测本篇重打一次落在 0.68–0.74 的可能性大，过 0.75 要摘要多写一项证据，例如四条发现里的具体数字（前缀缓存命中率、工具调用占的时间比例），依据是同档测量论文过 0.75 时都写了数字。
- **摘要之外的价值**：编码 agent 是 2026 年最主要的 agent 负载之一，公开的真实轨迹少，这类数据集的价值在被后续工作采用（原因 12 的评测基准、数据集情况）。采集方（华盛顿大学的组，从网址可以认出）和后来的采用情况，打标签时都看不到。
- **⭐ 标准**：前提「core AI-infra problem」满足（服务系统的负载刻画）；三条里「open-source system」满足，「real-hardware measurement … with fair, mainstream baselines」不满足，「a finding that changes common beliefs」从摘要看不出。所以即使分数到了 0.75，日常运行里主会话按标准也未必给 ⭐；回顾刊用 `--must` 点名，本篇是 06-29 期唯一的 ⭐（已发布的 `site/data/ai-infra/2026-06-29.json`，0.76 的 One-Step Gradient Delay 没有给 ⭐）。
- **#82 新规则**：S4 只管编译器和内核抽象，不适用；v7 的「or deployed in production」也不适用。分数不变。
- **P7**：本篇在池子第 25 篇，属于 b0（40 个标签、18 个不同分数，最多的 0.55 占 12%），没有命中。
- **建议**：不改规则。可以考虑的是一条很窄的规则：「a workload trace or measurement dataset collected from real use at stated scale and released, whose findings are quantified」进 0.72–0.78。我不建议现在加：按关键词粗筛 60 个池子里写了 trace / workload 的 ai-infra 论文，符合「真实使用 + 写明规模 + 发布」的只有本篇一篇，本篇又缺「findings are quantified」这一条，规则加上也救不到它；和 Tutti、Foundry 一样，缺的是摘要没写出的证据。

### 2607.14952 LongStraw: Long-Context RL Beyond 2M Tokens under a Fixed GPU Budget（批次 2026-07-16）——本批第 2（0.71），按看到的摘要打分正确：摘要没有一个结果数字、没写 GPU 和对照系统，AI Infra 的三项证据只占代码一项；摘要在 arXiv 上被截断，结果部分没进入打标签的输入

- **标签**：ai-infra A（训练系统），score 0.71，`star_candidate` false。没有 llm 标签（RL 训练系统归 AI Infra A，合乎 llm.md 的「RL training *systems* → AI Infra A」）。cats 为 cs.LG（主）、cs.DC；comment「44 pages, 10 figures, 11 tables. Code: https://github.com/MindLab-Research/longstraw」；`code` 有；`affiliation` 为空。summary_zh「通过常驻状态虚拟化、回复重放与分布式梯度执行，让GRPO在固定GPU预算下训练超过2M token的长提示。」，和摘要一致（摘要本身没有数字）。
- **规则版本**：ai-infra v7（#201，2026-12-01 09:16 UTC 合并，在 #160 的 08:42 之后约 34 分钟，不存在 v6、v7 的疑问）。S4 不适用（不是编译器或内核抽象）。
- **排名**：ai-infra 标签 25 篇、相关 20 篇、13 个不同分数。本篇第 2（单独 0.71）；第 1 是 2607.14541 Atrex-Bench（D，0.74）。本批 ai-infra 没有一篇 ≥0.75，`star_candidate` 0 篇，出刊时 `star hints` 为空，按 CLAUDE.md 出刊第 4 步，这一期通常最多 1 篇 ⭐。切线（第 15 名）0.50。A 方向 2 篇，第二高只有 0.52。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - **摘要被截断**。池子里的摘要 1,857 个字符，以「The two paths share one transaction contract while specializing the retained state, replay operator, and collective communication to the architecture...」结尾。arXiv 摘要上限 1,920 个字符，我推测作者把更长的摘要截到了上限以内、用省略号收尾，结果部分没有放进 arXiv 的摘要字段。打标签的 agent 只能看到问题、设计和两种模型上的实现，看不到一个实验结果。74 个池子 43,144 篇论文里以「...」结尾的摘要只有 18 篇，本篇是点名论文里第一次遇到。
  - 看到的部分对照原因 1 的 AI Infra 证据项（GPU 型号 / 主流框架或厂商库 / 代码）：代码有；GPU 只写了「under a Fixed GPU Budget」和并行度「CP8」「CP32」「EP32」，没写型号和卡数；没有点名任何对照系统（veRL、Megatron、DeepSpeed 都没有），也没有「beating」一类的比较。三项只占一项。原因 1 的统计里只占一项的论文停在 0.68–0.73（Tutti 0.73、DeltaBox 0.68），本篇 0.71 在这个范围里。
  - 规模是本篇最强的证据：两个具名的当前模型「Qwen3.6-27B combines 48 recurrent GDN layers with 16 full-attention layers」「GLM-5.2 combines a 78-layer MLA/DSA attention stack with a 256-expert, top-8 MoE tail」，标题写了 2M token。原因 1 里靠大模型规模过 0.75 的例外（ZeRO-Prefill、MinT）都在摘要写了数字。对照 0.70–0.84 档的「Real multi-GPU or cluster results on current models, beating vLLM / SGLang / Megatron-class baselines, with code released」，本篇有「current models」「code released」，「results」和「beating … baselines」没有，0.71 落在这一档的底部，是**按输入的规则正确执行**。
  - 我推测如果摘要的结果部分没有被截掉，本篇会到 0.75 上下，依据是同一个代码组织（MindLab）的 2605.13779 MinT（05-13，A，0.76）：同样没写 GPU、主流对照和代码，靠「validated beyond 1T total parameters」和「reduces the measured step by 18.3x … 2.85x」到了 0.76。但截掉的部分写了什么，不读 PDF 无法确认。
  - 出处：代码地址写着 MindLab-Research，`affiliation` 没填。和 MinT 出自同一组，打标签时认不出（原因 5）。
- **对比**：
  - 2607.14541 Are LLM-Generated GPU Kernels Production-Ready?（D，0.74，第 1）：comment 写了两个开源地址（alibaba/atrex-bench、alibaba/atrex-kernel-agent），「sampled directly from full-cluster production inference traces」，「Evaluating six frontier coding agents … reaches only ~10% of the hardware roofline」。生产负载、开源、有数字，没写 GPU 型号，0.74。
  - 2606.01143 PrefixFlow（06-01，A，0.72，ATC 2026）：同样是 RL 后训练里一个 prompt 扇出 N 条轨迹、复用前缀计算的训练系统，摘要写了对照和端到端加速，没有代码，0.72。和本篇只差 0.01。
  - 2604.15379 Fleet（07-16 的 HN 补充，D，0.64）：写了「AMD Instinct MI350 with Qwen3-8B」和「1.3-1.5x lower decode latency than vLLM」，GPU 和主流框架两项都占，没有代码，只有一种硬件、batch 1–8，0.64。说明占两项也不保证过 0.70，原因 1 的「14 篇在三项里占两项以上」是 ≥0.75 的必要条件的近似，不是充分条件。
- **建议**：
  - 打分规则不改。agent 按看到的摘要给分没有错，问题在输入。
  - 摘要截断（可选，优先级低）：`ingest.py fetch` 可以把摘要以「...」结尾、长度接近 1,920 的论文标出来，打标签时在输入里注明「abstract truncated by the authors; missing evidence is not evidence of absence」。误伤检查：74 个池子只有 18 篇，其中有相关标签、会被这句话影响的更少；但这句话和「evidence that is not stated counts as absent」冲突，agent 可能把截断的摘要往上抬，而截断部分写了什么谁也不知道。频率太低，我倾向只在复盘里记录，不改流程。
  - 本篇在日常运行中是第 2、必然入选；`star hints` 为空的这一期，⭐ 由主会话读全文决定，摘要截断不影响读全文。

### 2608.01526 An Internet for the KV Cache: Rethinking Classical Infrastructure Boundaries in the LLM Inference Age（批次 2026-08-03）——0.40 低于 `min_score`，按规则打分正确：这是一篇设想论文，摘要没有实验、没有一个数字，评分表把「position papers」明确放在 0.20–0.44；要进前 15 需要 0.63，没有不误伤的规则能做到

- **标签**：B（推理服务），score 0.40，`star_candidate` false。cats 只有 cs.NI；comment 为空；没有代码链接，`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「提出把计算与 KV Cache 存储跨云和数据中心解耦、像内容分发系统一样管理 KV Cache 的设想。」，和摘要一致，没有漏写。
- **规则版本**：#205（09:21:45 UTC）在 #160 之后 39 分钟入库，llm v5、ai-infra v7、search-rec v7。
- **论文池里的版本**：comment 为空，没有会议信息，回顾入库没有带进额外的信号。
- **排名**：
  - ai-infra 标签 108 篇、相关 82 篇，本篇 0.40 不算相关，进不了 `shown` 也进不了「其他相关」，只在「未收录」里。本池有 26 个 ai-infra 标签低于 0.45。
  - 本批 ai-infra 有 17 个不同分数，纯按分数第 15 名 0.60。按 `select.py` 的配额，B、D、C、H、A、I、F 七个方向各取一篇，F 的名额给了 0.50 的 2608.02099 DeGS，所以实际入选的最低分是 0.50。
  - 按 `select.py` 重算：本篇 0.45 时排第 83（最后），0.60 时排第 15 名之外，0.62 时在 3 篇同分里排最后、仍不进（本篇只有 cs.NI，池子第 1021 位，排在同分的 cs.DC、cs.AI 论文后面），**0.63 才进**，排第 11。B 方向有 25 篇相关、最高 0.78（Twig），配额帮不了它。
- **本批 ai-infra 各方向最高分**：B 0.78（Twig）、D 0.76（LongCat Sparse Attention）、C / H 0.68、A 0.66、I 0.58、E / F 0.50、G 0.48。
- **热度**：`src` 只有 `arxiv`；热度快照从 11-26 开始，没有它。
- **诊断**：
  - 对照原因 1 的 AI Infra 证据项：
    - GPU 型号：没有。
    - 主流框架或厂商库：没有。摘要只有「model-side advances that shrink the KV Cache and system-side advances that reduce compute, storage, and transfer costs」，没有点名 vLLM、LMCache 或任何系统。
    - 代码：没有。
    - 三项都不占，也没有任何实验和数字。
  - 摘要自己说明了论文的性质：「We argue that future inference infrastructure should allow decoupling of compute and KV Cache storage across cloud and datacenters」「We propose a vision for an Internet for the KV Cache」。评分表 0.20–0.44 一档的 Typical paper 是「Simulator-only or toy-scale results, position papers, surveys without new measurements」，本篇正好是「position papers」。0.40 是**规则的正确执行**。
  - 设想论文整体都在这一档。77 个现行规则池子（不含 v1 的 11-23 至 11-25）里，摘要写了「we argue」「a vision」「position paper」「research agenda」一类说法、又没有一个实验数字的 ai-infra 论文 47 篇，中位数 0.42，最高 0.52，21 篇 ≥0.45。最高的几篇（POP、Stochastic KV Routing，0.52）其实有方法和实验，只是摘要没写数字；纯粹的设想论文都在 0.30–0.42：2605.01280「Position: LLM Serving Needs Mathematical Optimization」（B，0.38）、2605.03090「The Case for AI Data Center/Power Grid Co-Design」（G，0.42）、2606.02314「The Case for DNS」（H，0.30）。本篇 0.40 和它们一致。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Siddhant Ray、Nick Feamster、Junchen Jiang。我推测读者点名它，是因为作者组是 CacheGen、LMCache 这条 KV cache 复用研究线的来源（我的背景知识，不联网没有核对），这篇是那条线对「KV cache 作为网络内容」的总结性设想；这些打标签时都看不到。摘要也没有把这层关系写出来（没有提 LMCache 或作者已有的系统）。
- **对比（同批次）**：
  - 2611.34955 What Is Reconfiguration Delay, Really?（C，0.40）：同样只有 cs.NI、同样以「We argue」开头、以「research agenda」收尾，但有测量（「Our measurements show that optical switching itself accounts for only a small fraction of the end-to-end latency」），没有数字。同分。
  - 2608.02341 Broadcast Rate Limits in Wi-Fi（C，0.55）：也以「we argue that broadcast is no longer a control-plane relic」收尾，但前面有「a consistent 1.4x speedup over NCCL and TCP on a wired 8-node cluster」和 NS-3 仿真数字。有点名的对照（NCCL）和数字，高 0.15。说明 agent 区分的是「有没有实验证据」，不是「有没有主张」。
- **#82 新规则**：不变。S4 和 v7 的「or deployed in production」是编译器一档，不适用；classify.md 的 S5 不适用。未采纳的 S7（推理算法）、S8（F 方向的仿真）、S10（旗舰报告）都不适用。
- **P7（分数分布检查）**：本篇在池子第 1021 位，所在的 b15（第 960–1023 位）有 18 个标签、13 个不同分数，出现最多的 0.40 占 4 个。**没有命中**。
- **建议**：不改规则。
  - 要进前 15，本篇要从 0.40 升到 0.63，跨过整个 0.45–0.54 档。能做到这一点的规则只能是「某些设想论文进 0.55–0.69 档」，而从摘要分不出哪篇设想会被采纳：47 篇设想类论文里本篇的摘要证据不比其他篇强。放宽会让「position paper」这一行失效。
  - P4（把作者加进打标签的输入）能让 agent 认出作者组，但评分表仍把设想论文放在 0.44 以下，单靠出处抬不到 0.63。
  - 这一类和原因 12（框架 / 基准的价值在被采用）一样，入库时救不回来，回顾刊靠 `--must`，日常靠读者 boost 和热点保送。

### 2608.01707 On Topology's Role in ML Training Performance（批次 2026-08-03）——低于切线（第 71，7 篇 0.46 里排最后），按规则打分正确：纯解析推导、没有实验和数字，三项证据都不占；同类的拓扑比较论文写出数字后到 0.64，C 方向的配额被 0.68 的 HCCL 占了，本篇要 0.63 才进

- **标签**：C（通信与网络），score 0.46，`star_candidate` false。cats 只有 cs.NI；comment 为空；没有代码链接，`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「解析推导 Clos 与环面拓扑下集合通信的可达性能，发现 Clos 多数情况下完成时间更短且更有弹性。」，写了结论，和摘要一致。
- **规则版本**：同上一篇，ai-infra v7。
- **论文池里的版本**：comment 为空，没有会议信息。
- **排名**：
  - ai-infra 相关 82 篇中第 71。0.46 有 7 篇并列，本篇在池子第 997 位（只有 cs.NI），排在 7 篇的最后。
  - C 方向相关 5 篇：HCCL 0.68、Broadcast Rate Limits in Wi-Fi 0.55、NUNA 0.53、TopoCompress 0.50、本篇 0.46。C 的配额名额给了 HCCL。
  - 按 `select.py` 重算：0.55 时排第 23，0.60 时排第 15 名之外（同分排在后面），0.62 时仍不进，**0.63 才进**，排第 11。
- **热度**：`src` 只有 `arxiv`；热度快照里没有它。
- **诊断**：
  - 对照原因 1 的 AI Infra 证据项：
    - GPU 型号：没有，摘要只说「large-scale networks of compute accelerators」。
    - 主流框架或厂商库：没有，没有点名 NCCL 或任何集合通信实现，也没有点名 TPU 或具体的集群。
    - 代码：没有。
    - 三项都不占。
  - 摘要说明证据是解析推导：「we derive analytical results the elucidate how the choice of topology shapes achievable performance for the small set of collective communication operations」，没有测量、仿真和一个数字。评分表的权重项（「measured on real hardware at meaningful scale」「fair baselines」「production deployment」「open-source system」）没有一项能给解析结果加分；0.20–0.44 一档的「surveys without new measurements」最接近。agent 给了 0.46，比这一档高一点，我推测是把「Clos 在多数情况下更好」算作了一点「findings that change common beliefs」，放在两档的边界上，和 RPU（0.47）的情况相同。
  - 结论本身有分量，但摘要没有把它写成推翻通行看法。「one topology does not dominate in all cases, but that the Clos achieves better collective completion time in most cases and provides benefits in resilience and flexibility」关系到 Clos 和 torus 两种在用的训练网络（torus 是 TPU 一类集群的选择），可以读成对 torus 路线的质疑；但摘要用的是「does not dominate」「in most cases」这种保留的说法，没有点名哪一方的通行看法被推翻，也没有给出差多少。评分表 0.85 档的「a measurement that overturns a common belief」要求的是测量。
  - 这是原因 3 在 AI Infra 的形式：形式化 / 解析结果不算证据。原因 11 说的是 F 方向的仿真没有通往高分的档，本篇说明网络一侧的解析论文也一样。
  - 同类论文的分数取决于摘要有没有数字。77 个现行规则池子里摘要讲训练 / 推理网络拓扑（torus、Clos、fat-tree、dragonfly、HyperX 等）的 C 方向论文 10 篇，0.42–0.64：
    - 2605.00254 Rethinking Network Topologies for Cost-Effective Mixture-of-Experts LLM Serving（05-01，C，0.64）：最接近的对照。也是比较四种拓扑（「scale-up, scale-out, 3D torus, and 3D full-mesh」），也是分析，但写了数字和反常识的结论：「improving cost-effectiveness by 20.6-56.2%」「current scale-up link bandwidths are over-provisioned: reducing the link bandwidth improves throughput per cost by up to 27%」。高 0.18。
    - 2605.26960 Extreme-Scale Interconnection Networks（05-26，C，0.52）：仿真器评估，「a 50% speedup against a Fat-Tree for an All2All collective comprising 100k endpoints」。
    - 2602.17254 Trivance（02-19，C，0.50）：AllReduce 算法，SST 仿真，「improves state-of-the-art approaches by 5-30%」。
    - 没有数字的 3 篇：2604.23519 Multi-Plane HyperX 0.52、2602.17449 ACOS 0.50、2608.08425 PSP 0.44。本篇 0.46 落在这一组里。
  - 重要性来自摘要之外（原因 5）。论文池的 `authors` 是 Sarah McClure、Tegan Wilson、Brad Karp、Michael Mitzenmacher、Sylvia Ratnasamy、Scott Shenker，打标签时看不到。我推测读者看重的是这组网络研究者对「训练集群该用 Clos 还是 torus」给出的系统性答案；摘要没有写出任何能让 agent 认出这一点的信息。
- **对比（同批次 C 方向）**：
  - 2608.00358 HCCL（C，0.68，拿到 C 的配额名额）：Meta MTIA 300 的集合通信库，「up to 940 GB/s on intra-rack collectives while introducing less than 0.5% degradation to concurrent compute throughput」，comment 写了 SC '26，`affiliation` 为 Meta。有生产硬件、数字和会议，没有开源、没有主流对照，0.68 落在 0.55–0.69 档的顶部。
  - 2608.00867 NUNA（C，0.53）：多 die GPU 的集合通信路由与放置，「up to 1.8x faster collectives over the locality-unaware baseline」「7% mean (28% max) time per output token speedup」。有数字，对照是自建的 locality-unaware 基线，0.53 合乎「self-built … baselines」。
  - 本篇比两者少的是数字，不是话题。
- **#82 新规则**：不变。S4 / v7 是编译器一档，不适用；S5 不适用。
- **S8（可选，未采纳）**：不适用。S8 只覆盖 F 方向，条件是「a design simulated against a named current GPU or accelerator under a matched constraint …, on current models at real size (LLMs ≥7B), with numbers」。本篇是 C 方向、解析推导，没有点名 GPU、没有模型、没有数字，四个条件一个都不满足。就算把 S8 推广到 C 方向，它也不命中；S8 的区间 0.55–0.65 即使命中，要到 0.63 以上才能进前 15。
- **P7（分数分布检查）**：本篇在池子第 997 位，和上一篇同在 b15（18 个标签、13 个不同分数）。**没有命中**。
- **建议**：不改规则。
  - 要让本篇进前 15，需要一条「解析 / 理论的网络论文进 0.62–0.69」的规则。这类论文在 77 个池子里没有一篇写出数字以外的强证据，规则只能按「结论关系到在用的训练网络设计」来写，这要 agent 判断结论的分量，和原因 10 的分析类方向一样不稳定。本篇的摘要连差多少都没写，即使有这条规则也难以命中。
  - 和上一篇一样，回顾刊靠 `--must`，日常靠读者 boost 和热点保送。

### 2609.26333 Disaggregated Quantization: Specializing LLM Prefill and Decode（批次 2026-09-22）——进了前 15（第 8，E 方向第一），0.64 是规则的正确执行：有 llama.cpp 上实测的 1.78 倍首 token 加速和点名的 Qwen 3、Gemma 3、vLLM，但没写硬件型号、没有代码，加速的对照是 weight-only 基线；摘要已满足量化类 ⭐ 的硬规则，离 `star_candidate` 差 0.11

- **标签**：E（量化与高效推理），score 0.64，`star_candidate` false。cats 只有 cs.LG；comment 为空；`code` 为空；`affiliation` 为空。只有 ai-infra 一个标签，没有 llm 标签。summary_zh「为 prefill 和 decode 两个阶段分别选用计算格式与权重，在 llama.cpp 上 8K 提示的首 token 延迟加速 1.78 倍。」，写了关键数字，没写 MMLU-Pro / MMMU-Pro 的 32.5、35.3 分和 2.8T 的验证规模。
- **排名**：ai-infra 标签 50 篇、相关 41 篇、16 个不同分数，本篇第 8；前 3 名是三篇 0.72（DHSched、跨 GPU 架构的确定性 GEMM、Dynamo 快速恢复），切线 0.58。E 方向第二高的是 0.63 的 2/3 专家剪枝，所以本篇拿 E 的方向名额，不依赖同分顺序。本批 ai-infra 没有 `star_candidate`。已发布的这期把它排第 1（`--must`）、给了 ⭐，另一篇 ⭐ 是 Dynamo 快速恢复。
- **热度**：`src` 只有 `arxiv`。
- **诊断**：
  - **原因 1 的 AI Infra 证据项**：GPU 型号：没有，只写了「on a single device」；主流框架：点名了 llama.cpp 和 vLLM，但 vLLM 一句只评测精度（「We evaluate accuracy under disaggregated serving in vLLM」），加速数字的对照是同一框架里的「weight-only baseline」，不是另一个系统；代码：没有，「With released Qwen3.8-27B GGUF decoders」指的是公开发布的模型文件，不是本文发布的代码。三项只占半项到一项。原因 1 的统计是占两项以上的才常过 0.75，只占一项的 Tutti 0.73、LongStraw 0.71，一项都不占、只有模型和数字的 Foundry 0.61，本篇 0.64 落在两者之间。
  - 评分表的位置：「On Qwen 3 and Gemma 3」「up to 2.8T parameters」是规模（但 2.8T 只做了 PTQ 的精度验证），「1.78x time-to-first-token speedup … at 8K prompt length in llama.cpp」是实测数字，对上 0.55–0.69 一档的「A complete system or kernel with real-hardware numbers and fair baselines, improving a known technique on a few models」。到 0.70 以上要「Real multi-GPU or cluster results … beating vLLM / SGLang … with code released」，本篇是单设备、没有代码。
  - **⭐ 标准里量化类的硬规则**：「quantization / pruning / sparsity / low-precision papers can be ⭐ only if they report real speedups (latency, throughput or memory) measured on real hardware」。摘要有 llama.cpp 上测出的首 token 加速，满足这条的最低要求，只是硬件型号要读全文确认。硬规则只是 ⭐ 的门槛，不加分；入库打分看的是 0.70 档的证据，本篇缺的是硬件、规模和代码，不是加速数据。所以 0.64 和「量化论文没有加速就不能 ⭐」这条规则不冲突。
  - 我推测本篇的价值主要在思路：prefill 和 decode 分开量化，并把额外的 prefill 权重放在 SSD 上流式加载，配合已经普及的 prefill / decode 分离部署。这一点在摘要里写清楚了，但评分表没有给「新的问题划分」加分的项，0.70–0.84 档的「something reusable or surprising」需要配合「rigorous evidence at real scale」。
- **对比**：
  - 2610.23796 FuTransformer（10-16，E，0.66）：同一个思路（FP8 prefill、INT4 decode），写了「On one H100」、对照 PyTorch 和 CODA、Llama-3.1-8B 每步 2.8 ms 对 8.1 ms，多了 GPU 型号和多组 kernel 数字，高 0.02。
  - 2605.20315 Mix-Quant（05-21，E，0.60，HF 补充）：「apply high-throughput NVFP4 quantization to the prefilling phase while preserving BF16 precision for decoding」，只有「up to a 3x speedup during prefilling」，没写模型和硬件，低 0.04。
  - 94 个池子里摘要同时讲 prefill、decode 和量化的 E 方向论文 13 篇，0.47–0.66，本篇第二。E 方向相关 788 篇，中位数 0.48，≥0.70 只有 11 篇，过 0.75 的 7 篇大多写了 GPU 或框架对照（SlideSparse、ZipServ 对 cuBLAS 和 vLLM）。本篇在 E 方向已经是前 4%。
- **#82 新规则**：不涉及（S4 是编译器一档）。
- **P7**：本池 601 篇切成 10 个子批次，单个分数占比最高 29%（b7，28 个标签、11 个不同分数，0.50）。本篇所在的 b6 有 13 个标签、11 个不同分数，最多的占 15%。没有命中。
- **建议**：不改。本篇按 0.64 稳在前 15，`star_candidate` 要 0.75，需要摘要写出硬件和更强的对照，这正是原因 1 的规则本身。

### 2609.36954 Purlin: Separating Orchestration from the Datapath of Collectives（批次 2026-09-29）——进了前 15（第 12，C 方向第一，靠方向名额稳进），0.62 在规则之内但偏低：写了 A100、H200、B200 三代 GPU、接入 SGLang 和多组数字，对照只写「baselines」，没有点名 NCCL，没有代码和会议；点名了 NCCL 的同类论文到 0.76

- **标签**：C（通信与网络），score 0.62，`star_candidate` false。cats 为 cs.DC（主）、cs.AI；comment 为空；`code` 为空；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「提出把集合通信的语义、编排与数据通路解耦的scale-up通信框架，便于适配新硬件机制。」，没写 GPU、没写一个数字，也没写 SGLang（P8）。
- **排名**：ai-infra 标签 96 篇、相关 86 篇、21 个不同分数。本篇和 DScale、LongSpark、SSD 稀疏 KV 存储（Janus）、Trident、PReCache 同为 0.62（相关里第 10–15 名），按池子顺序排第 3，总名次第 12。入库线程报告的是第 11，差一位来自同分顺序，不影响结论。按 `select.py` 重算：方向配额给了 A、B、E、D、C、I 等方向，C 方向最高的就是本篇，所以它靠方向名额入选，同分顺序变化也不会把它挤出。本批 ai-infra 第 1 是 HF 补充的 QwenGyre（A，0.78，`star_candidate`），切线 0.62。
- **热度**：`src` 只有 `arxiv`。
- **诊断**：
  - **原因 1 的证据项**：GPU 型号占了，而且是三代（「We evaluate Purlin on A100, H200, and B200 GPUs」）；主流框架算半项：「Integrated into SGLang, Purlin improves offline LLM serving throughput and interactivity by 1.13x on average and up to 1.37x over baselines」，SGLang 是集成平台，对照仍写成「baselines」；代码没有。集合通信论文的公平对照是 NCCL / RCCL 一类厂商库，摘要通篇没有点名，「latency speedups of up to 5.14x and bandwidth improvements of up to 4.50x over baselines」的对照是谁看不出来。按评分表的「fair baselines (compared against strong mainstream implementations …)」，这一项不算满足。
  - 数字本身偏小：端到端是「1.13x on average」「1.26x on average」，大的数字（5.14x、2.85x、4.50x）都是「up to」，2.85x 出现在过载时。0.55–0.69 一档的「improving a known technique on a few models」和这个量级一致。
  - 我认为 0.62 偏低 0.04–0.06。同样是 GPU 加一项框架、没有代码的论文，原因 1 记的是 Fleet（AMD MI350 和 vLLM，0.64）；本篇多了三代硬件、七种集合通信、在线和离线推理加扩散生成三类应用，评估面比 Fleet 宽。但它没有到能进 0.70 档的程度：对照没点名、没有代码，这两条是 0.70 档写明的条件。
- **对比**（94 个池子里摘要讲 collective 的 C 方向论文 33 篇）：
  - 2610.07516 NCCL M2N（10-06，C，0.76，`star_candidate`）：「up to 256 GB200 GPUs in an NVL72 cluster with NDR InfiniBand」「DeepSeek-V3 NeMo-RL experiment … from 5.78 s to 2.77 s」，GPU、规模、具名模型、具名框架、具名对照（legacy all-gather plus broadcast）都有。
  - 2607.16100 Every Microsecond Matters（07-17，C，0.76，`star_candidate`）：「Building on NCCL's device-side API … implement new symmetric collectives in NCCL」「within 7% of the absolute SoL lower bound」，没写 GPU 型号、端到端没有数字。证据不比本篇多，高 0.14；我推测差别是 NCCL 让出处和采用路径都可认（成果进了 NCCL），和原因 5 的出处信号一致。
  - 2604.17172 UCCL-Zip（04-20，C，0.68）：点名了 NCCL 和 vLLM、有两个数字，没写 GPU。和本篇相比，多了具名对照，少了 GPU，高 0.06。
  - 33 篇里摘要点名 NCCL / RCCL / NVSHMEM 一类库的 8 篇中位数 0.65，没点名的 25 篇中位数 0.57；≥0.70 的 4 篇里 3 篇点名了 NCCL（另一篇是 SIGCOMM 的 EPIC）。本篇在没点名的一组里属于上半部分。
- **#82 新规则**：S4 不命中，但是边缘情况。Purlin 的核心是一种布局抽象（「we specify collectives as a transformation from an input to an output layout」），覆盖三代 GPU，接近 S4 的「layout / tiling abstraction … on two or more kinds of current hardware」；缺的是「claims to match or beat vendor libraries」（对照没点名）和「with code released, accepted at a systems venue, or deployed in production」（三样都没有）。S4 写的是计算一侧的厂商库（cuBLAS / CUTLASS / FlashAttention class），通信一侧的 NCCL 是不是同类，S4 没有写；即使算同类，本篇也缺两条。
- **P7**：本池 1,287 篇切成 21 个子批次，单个分数占比最高 32%（b7，40 个标签、15 个不同分数，0.50）。本篇就在 b7，离 60% 的阈值还远。没有命中。
- **建议**：不改分数规则。本篇的问题和 Tutti、Foundry 一样，是摘要没有点名对照和代码；点名 NCCL 的论文中位数高 0.08，这是评分表的「fair baselines」在起作用，不是误差。summary_zh 漏写了 GPU 和全部数字，计入 P8。

### 2609.39131 Characterizing High Bandwidth Flash for LLM Serving（批次 2026-09-30）——低于切线（第 29），按规则打分正确：摘要写明是 trace 驱动的仿真和建模的能耗，没写模型、GPU 和对照系统；它是 F 方向最高分，但 7 个方向名额已被占满，要 0.56 才进前 15；S8 不命中，放宽 S8 也救不回；池子里是 v3 的摘要和 comment

- **标签**：F（硬件与体系结构），score 0.50，`star_candidate` false。cats 为 cs.LG（主）、cs.AR、cs.DC；comment「7 pages, 2 figures, 7 tables. v3: updated results and revised text. Accepted to the RAISE-Arch workshop at MICRO 2026」；`code` 为空；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「评估HBM-HBF-主机分层存储与缓存感知调度对Agent式LLM服务吞吐与能耗的影响」，没写仿真，也没写一个数字（P8）。
- **论文池里的版本**：回顾入库拿到的是 v3（comment 自己写了「v3: updated results and revised text」）。对复盘的影响有三点：
  1. 日常运行在 09-30 入库时看到的是 v1，没有这条 comment，也就没有 MICRO 研讨会的录用信息。录用信息对本篇没有起作用（0.50 正是 94 个池子里带仿真字眼的 F 方向论文的中位数），所以这一点不改变结论；回顾的分数仍可当作日常运行的上限。
  2. 摘要里的数字（「reduce completion time by 21.1-86.9%」「Modeled energy savings reach 62.4%」「from 0.99 to 13.63 years」）是 v3 更新过的结果，v1 的数字可能不同。不联网，我没有核对 v1 的摘要。
  3. 我推测 v1 同样是仿真研究，依据是标题和方法一句（「use trace-driven simulations to analyze their effects」）在 v3 里仍是全文的主线，comment 只说更新了结果和修改了文字；HBF 目前没有可买到的硬件，这类研究只能用仿真。如果 v1 的摘要证据更少，日常运行的分数只会更低。
- **排名**：ai-infra 标签 67 篇、相关 57 篇、19 个不同分数，本篇第 29（0.50 有 10 篇，它在同分里排第 1）。按 `select.py` 重算：方向配额给了 B、I、A、E、H、D、C 七个方向（C 的名额是 0.55 的 PCIe 消费级 GPU 专家并行通信），F 方向的本篇（0.50）和 STELLA（0.45）排第八，没有名额；按分补的最后一篇是 0.56，另有 3 篇 0.56 被折叠。**本篇 0.55 时仍排第 19、不进；0.56 时进（排第 15，并从 C 手里拿走第七个方向名额）**，差 0.06。本批 ai-infra 第 1 是 SparseEngine（B，0.72），没有 `star_candidate`。
- **热度**：`src` 只有 `arxiv`。
- **诊断**：
  - 仿真是摘要自己写的：「use trace-driven simulations to analyze their effects on performance, energy consumption, and HBF write lifetime」，能耗也是「Modeled energy savings」。评分表 0.20–0.44 一档的 Typical paper 是「Simulator-only or toy-scale results」。按字面本篇应在 0.44 以下，agent 给了 0.50，和 RPU（0.47）一样放在边界之上，没有被字面执行压下去。
  - 原因 11 说 F 方向没有通往高分的档。本篇连 S8 的条件都不满足：摘要没有点名一个模型（只有「agentic workloads」「Across the evaluated workloads」）、没有点名 GPU，对照是自己构造的「HBM-only systems」。这三样 RPU 都写了（H100、ISO-TDP、Llama3-405B）。
  - 它是一篇刻画（characterization）论文，scope 的范围里有「benchmarks, measurement and performance characterisation of AI systems」，但原因 1 已经记过，测量 / 刻画类过 0.75 要摘要写出数字和硬件（Joules、Model Parking Tax），而且那些是真实硬件上的测量。本篇的「characterizing」是仿真出来的，评分表对仿真刻画没有单独的位置。
  - 结论 0.50 合乎规则。和 RPU 不同，本篇对照的不是当前产品，缺的证据更多，我不认为它被打低了。
- **对比**（94 个池子里讲 HBF 的 ai-infra 论文 7 篇，分数 0.40–0.62）：
  - 2607.04031 TileLens（07-06，F，0.62，HPCA 2027）：「We evaluate TileLens on a cycle-level GPU simulator using Qwen-3 30B and Llama-3.1 70B」，点名了两个 ≥7B 的当前模型和 HPCA，有数字，没点名 GPU 型号。比本篇高 0.12，多的是具名模型和体系结构顶会，正是 S8 条件的一部分。
  - 2611.22746 LaFlash（11-17，F，0.56）：「7.04× higher throughput and 10.96× higher energy efficiency over SLC-HBF」，对照是别的 HBF 配置，没写模型和仿真二字，高 0.06。
  - 2609.25782 Hot-Cold Tiering of HBM and High Bandwidth Flash for Agentic LLM Serving（09-22，F，0.54，相关 41 篇中第 18，被折叠）：一周前同一题目的论文，「On agentic workloads with Qwen3-Coder-30B-A3B … 14 ms TBT … 24× more concurrent sessions per GPU」「cuts read power by 7.6 kW per 8-GPU node」，点名了模型、有数字，没写仿真二字，没点名 GPU。高 0.04，也没进刊。
  - 2603.01175 HAVEN（03-02，F，0.55）、2610.08378 Lachesis（10-06，B，0.52）、2610.23503 HBFSim（10-16，F，0.40，模拟器本身）。
  - 7 篇里没有一篇进 0.70 档，最高的 TileLens 是 S8 想覆盖的那一类。本篇在这一组里证据最少，分数倒数第二，和证据一致。
- **#82 新规则**：不涉及。
- **S8（可选，未采纳）的误伤检查**：
  - 按原文（仿真点名对照的当前 GPU、有匹配约束、用 ≥7B 的当前 LLM、有数字，0.55–0.65）：本篇缺 GPU、匹配约束和模型，不命中。即使命中，下限 0.55 也只排第 19，要 0.56 才进。
  - 同组里 TileLens 有具名模型和数字，缺具名 GPU 和匹配约束，不命中（它已是 0.62）；Hot-Cold Tiering 没写仿真，也没点名 GPU，不命中。
  - 如果把 S8 放宽到「LLM 负载上的仿真、有数字」、不要求点名 GPU 和模型：94 个池子里带仿真字眼的 F 方向论文 35 篇，有百分比或倍数的 17 篇，其中 15 篇低于 0.55、10 篇讲 LLM，放宽后大约 10 篇被抬到 0.55 以上。本篇 0.55 仍进不了，要再抬 0.01 以上才进，所以放宽 S8 也不能稳定救回它，误伤面却扩大了几倍。不建议。
- **P7**：本池 1,128 篇切成 18 个子批次，单个分数占比最高 29%（b8，49 个标签、14 个不同分数，0.50）。本篇所在的 b5 有 53 个标签、16 个不同分数，最多的占 26%。没有命中。
- **建议**：不改。仿真刻画类的体系结构论文在日常运行里只能靠热点保送和读者 boost，回顾刊用 `--must`。原因 11 的结论不变，这次多了一个「S8 也覆盖不到」的例子：摘要不点名模型和 GPU 的仿真研究，S8 的条件写得窄是有意的（见 RPU 一节），放宽的代价大于收益。summary_zh 漏写仿真和全部数字，计入 P8。

### 2610.12242 TokenRouter: Efficient Serving System for Token-Level LLM Routing（批次 2026-10-08）——进了前 15（第 3，2 篇 0.62 里排前），0.62 是规则的正确执行：有代码和 NeurIPS 录用，「2.01-64.15x」的对照是没点名的「existing systems」，没写 GPU 和模型；本批 ai-infra 最高只有 0.64

- **标签**：B（推理服务），score 0.62，`star_candidate` false。cats 只有 cs.CL；comment「Accepted by NeurIPS 2026」（回顾入库拿到的是最新版本）；`code` 为 github.com/thu-nics/TokenRouter；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「针对 token 级路由造成的步骤失同步和批准入延迟，设计专门的推理服务系统。」，没写数字。
- **规则版本**：ai-infra v7（#230）。
- **排名**：ai-infra 打标签 49 篇、相关 37 篇、13 个不同分数。本篇第 3：前两名是两篇 0.64 的 HF 补充（2609.34117 SlimWise，B；2610.07043 TRIAGE，A）；0.62 有 2 篇（本篇、2610.11358 RaReCache），本篇在池子第 83 位，排前。B 方向本篇第 2（SlimWise 第 1）。本批 ai-infra 只有 6 个方向，配额 6 个名额；按分第 15 名 0.52。本批 ai-infra 没有 `star_candidate`。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 摘要的证据：「Across diverse routing algorithms, workloads, and model pairs, TokenRouter achieves 2.01-64.15x higher decoding throughput than existing systems」，加代码。对照没有点名（「existing systems」「current systems … Built on single-LLM assumptions」），GPU、模型对、路由算法都没写。AI Infra 评分表看的三项（GPU 型号、主流框架或厂商库、代码）只占代码一项。汇总原因 1 的 AI Infra 一条写的是「只占一项不够」，0.62 是**规则的正确执行**。
  - 64 倍这个上限，对照的是为单个模型设计的服务系统在 token 级路由下的表现，倍数大是问题设定的结果。我推测 agent 也是这样理解的，没有因为倍数大而加分，依据是同批写了点名模型和 TTFT 倍数的 RaReCache 同为 0.62。
  - NeurIPS 不是系统会议。评分表只在 S4（编译器 / 内核抽象）一档把「accepted at a systems venue」当作条件，对推理服务论文没有对应项，录用信息基本不起作用。
  - 本批整体偏低：37 篇相关论文里，摘要点名主流框架的 4 篇（SlimWise 实现在 vLLM 上 0.64，PageWeaver 对比 FlashInfer 0.60，50M-token 记忆 0.58，STEPQuant 0.52），没有一篇写生产部署（本篇摘要的「production systems」说的是会话级路由已被广泛采用，不是本系统的部署）。0.70–0.84 档要的「beating vLLM / SGLang / Megatron-class baselines, with code released or a production deployment」整批没有一篇满足，所以最高 0.64。
  - 本批 ai-infra 偏低的另一面：2610.11959 MiMo-V2.6（llm A 0.86，本批 llm 唯一的 `star_candidate`）的 ai-infra 标签只有 A 0.56，第 7。摘要写了「an asynchronous training that consumes 1,568 samples and 2.7-3.7B tokens per step at context lengths of up to 1M」「high-concurrency multi-framework rollout, decoupled control and data planes」和「We open-source … RL framework」，但没有一个系统数字、GPU 和对照。和 DeepSeek-V4 的 ai-infra 0.52 是同一种情况：模型报告里的系统部分按 AI Infra 评分表只算得上开源一项。
- **对比**：
  - 2609.34117 SlimWise（B 0.64，HF 补充，本批第 1）：「Implemented in vLLM」「On Qwen3.6-35B-A3B, SlimWise improves decode throughput by up to 1.81x」，有具名框架和模型，没有 GPU 和代码。和本篇各占一项，高 0.02。
  - 2610.11358 RaReCache（B 0.62）：两个模型家族、「up to a 3.04x prefill speedup」「reduces median and 99th-percentile time-to-first-token (TTFT) by 5.0x and 6.4x」，单 GPU、没有代码。同分。
  - 2602.13692 ThunderAgent（02-16，旧规则池子，H 0.78）：证据结构和本篇相近：代码、对照是没点名的「state-of-the-art inference systems」、「1.5-3.6x throughput improvements」，多了 RL rollout 和磁盘内存两组数字，高 0.16。新规则池子里同为「代码加没点名的对照」的 DeltaBox（05-21，有 ATC 录用）是 0.68。旧规则对这一类给分更松，新规则下本篇的 0.62 和 DeltaBox 的 0.68 在同一个区间。
- **建议**：不改规则。本篇本批第 3，日常运行中必然入选，⭐ 由主会话读全文决定。

### 2610.23064 BaGuaLu-2: Taming Dynamic Memory Fluctuation for Efficient MoE Model Training over 10,000 GPUs（批次 2026-10-16）——打分正确

- **标签**：A（训练系统），score 0.77，`star_candidate` true，star_why「万卡 MoE 训练，显存动态供给，对比强基线」。cats 只有 cs.DC；comment 为空；没有代码；`affiliation` 为空。只有 ai-infra 一个标签。summary_zh「按批次精确分配激活显存，万卡训练 1040B 模型，MFU 35%，比 Megatron-Kuai 快 1.14 倍」。
- **规则版本**：ai-infra v7（#228）。
- **排名**：ai-infra 打标签 69 篇、相关 56 篇、17 个不同分数。本篇第 2：第 1 是 2610.22863 Understanding KV Residency in Production-Scale Agentic LLM Workloads（B 0.80，Microsoft M365 四类生产负载、超过 1.21 亿次模型调用）；0.77 有 2 篇（本篇、HF 补充 2610.17901 FlashMask-3），本篇在池子第 212 位，排前。本批 ai-infra 的 `star_candidate` 3 篇，就是前 3 名。切线 0.56。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **为什么打对了**：摘要写了评分表要的规模和对照：「training a model with 1040 billion parameters across 12,288 GPUs while sustaining over 2 EFlops at 35% MFU」「delivers 1.14x and 1.13x average throughput improvements over Megatron-Kuai and AdaPipe」。万卡、万亿参数、点名的 Megatron 系对照和数字。没有代码、没写 GPU 型号、没写生产部署，按 0.70–0.84 档的字面「with code released or a production deployment」缺一项，但规模远超「real multi-GPU or cluster results」，0.77 合理。和 MinT（0.76，1T 级模型、百万适配器，没写 GPU、主流对照和代码）是同一类：靠规模过 0.75。
- **P7**：所在的 b3 有 41 个标签、24 个不同分数，是 6 个池子里分数最分散的子批次之一。

### 2610.28577 Cache Engineering for Agents（批次 2026-10-20）——本批第 1（2 篇 0.62 里排前），按规则打分正确：有代码和四个数字，但没写 GPU、模型和主流框架，三项只占代码一项；整批 40 篇相关论文没有一篇对比 vLLM / SGLang 或写生产部署，所以最高只有 0.62

- **标签**：H（Agent 基础设施），score 0.62，`star_candidate` false。cats 只有 cs.CL；comment 为空；`code` 为 github.com/thu-nics/AKV；`affiliation` 为空。只有 ai-infra 一个标签，没有 llm 标签。summary_zh「针对智能体长轨迹，在不破坏前缀缓存的前提下控制 KV cache 的 I/O 与存储开销。」，没写数字，也没写 drop / repos 这两个让 agent 自己操作缓存的做法。
- **规则版本**：ai-infra v7（#231）。
- **排名**：ai-infra 打标签 49 篇、相关 40 篇、12 个不同分数。本篇第 1，和 HF 补充 2610.17644 DisaggKD（A 0.62）同分，本篇在池子第 29 位，排前。H 方向本批只有 2 篇。配额给了 H、A、B、I、E、D、F 七个方向；按分第 15 名 0.52。本批 ai-infra 没有 `star_candidate`，PR #231 的提名只有 search-rec 一篇。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 摘要的证据：「a tool-response rolling-drop cache policy improves average benchmark scores by 1.7 points and reduces average cost by 27.7%, compared with conventional threshold-triggered summarization」「With AKV, it achieves up to 1.2x the output throughput and a 1.5x speedup in P95 request latency」「Recursive self-improvement of cache policies further reduces cost by 7.1% over expert design」，加代码。前一组数字的对照是 agent 侧的摘要式上下文压缩，后一组的对照没有点名。GPU、模型、推理框架都没写（「compatible with existing serving APIs」不算点名）。三项只占代码一项，0.62 是**规则的正确执行**。
  - 跨批次：83 个现行规则池子里 AI Infra H 方向相关 281 次打分，≥0.70 的 3 篇是 ThunderAgent（旧规则，0.78）、Sutradhara（0.74，「Implemented on vLLM」「on A100 GPUs」）、SAGA（05-01，旧规则，0.72）；agent 的 KV cache / 前缀缓存类论文里本篇和 TVCACHE 并列最高（0.62）。要过 0.70，按 Sutradhara 的例子要写出实现所在的框架和 GPU。
  - **整批为什么低**：
    - 40 篇相关论文里，没有一篇摘要写生产部署；把 vLLM / SGLang / Megatron / FlashInfer 一类当作对照或实现基础的只有 4 篇（Weight Placement 0.60 是「Megatron-style column split」的做法，不是对照；MLIPS 0.52；Stratified Sparse Attention 0.48；Jetson 深度估计基准 0.50）。写了 GPU 和代码两项的 BitMTP（0.58，H20、RTX 3090、Jetson Orin，NeurIPS 2026）和 ReaDy（0.55）都是小模型的低比特或投机草稿方法。0.70–0.84 档的条件整批没有一篇满足。
    - 不是打标签异常：13 个子批次的 ai-infra 最高分在 0.47–0.62 之间，没有扎堆，P7 回放没有命中（见第六批一节）。同一天的 search-rec 最高 0.80（2610.27423），说明不是所有 agent 都打得紧。
    - 同一天的 llm 最高也只有 0.66（A 方向的 Sage-A1.5、MemT-1.0 和 C 方向的 Lafa），没有一篇大实验室的旗舰报告。我推测 10-20 这一天本来就没有 AI Infra 的强论文，依据是三项证据的分布和 llm 一侧同样偏低；回顾入库看不到当天的热度，不能用热度核对。
  - 漏标 llm：本篇的 drop 和 repos 是 agent 自己调用的缓存操作，「Task accuracy can also suffer when too little context is retained」，结果里有任务分数（+1.7）。llm scope 的相关范围写了「long context: context extension, length extrapolation, long-context evaluation, context compression and memory」和「agents (capability side): planning, tool use, memory」，ai-infra scope 写了「(a paper may be tagged in both)」。我认为它应该同时打 llm（D 或 G）。按 `select.py` 重算，打成 llm D 或 G 时 0.60 就进 10-20 的 llm 前 15（切线 0.60，本篇在池子第 29 位，同分排前），0.58 不进。这不改变 ai-infra 一侧的入选。
- **对比**：
  - 2610.17644 DisaggKD（A 0.62，HF 补充）：点名了「Qwen3.5-35B-A3B to 9B pair」，没有 GPU、代码和倍数。同分。
  - 2610.28576 The Token-Energy Law of LLM Decode（I 0.60）：写了「NVIDIA Hopper and Blackwell GPUs」和「at most 3.73%」的误差，三个模型，没有代码。和本篇各占一项。
  - 2610.12242 TokenRouter（10-08，B 0.62）：同一个组（thu-nics）、同样只占代码一项、同分。两篇都是回顾点名，说明这个组的摘要写法（不写硬件和对照名）在入库时都拿到 0.62。
- **建议**：不改评分规则。本篇本批第 1，日常运行中必然入选。llm 漏标属于 classify.md 多主题一条的执行问题，不是 S5 的情形（S5 管的是以某主题的模型为评测对象），记入第六批一节，单篇不足以提出新规则。

### 2609.37693 FP64 Is All You Want, INT8 Is All You Need, FP4/6/8 Is All You Have（批次 2026-11-27）——分数基本合理：话题在范围边缘，证据也偏薄；热度加分不给补充论文对它没有影响

- **标签**：D（算子与编译），score 0.48，`star_candidate` false。cats 只有 cs.DC；comment「12 pages. Preliminary version; an extended version with the proofs, the search details and further measurements will follow」；没有代码；`affiliation` 为空（精读后是 ETH Zurich）。summary_zh「把用低精度 GEMM 模拟 FP64 的 Ozaki 方案归为一族，求最少 GEMM 数并给出下界」，没提 Blackwell 上的实测。
- **来源**：这是 2026 年 9 月的论文，`src` 为 `hn`，作为热门补充进了 2026-11-27 的论文池。HN 帖子发于 2026-11-29 06:58 UTC；入库在 11-29 晚上跑（热度快照 21:11 ET），当时 `hot_extras` 的 HN 窗口是「运行时刻往前 2 天」（#64 之后改成了按批次固定的窗口），所以收了进来。
- **排名**：本批 AI Infra 只有 12 篇带标签、9 篇相关（≥0.45），少于 `issue_cap` 15，9 篇全部入选。它在 9 篇里排第 8，0.48 没有同分。`star_candidate` 一篇也没有（本批最高 0.68）。
- **热度**：
  - `data/heat/2026-11-29.json`：HN 233 分、59 条评论；11-30 为 245 分。`site/data/hot/2026-11-29.json` 的 HN 榜第 1，`picked.hn` 就是它，所以被保送为 ⭐（`data/boosts.jsonl`：`from: shown`）。
  - 出刊（#49，约 11-29 22:00 ET）时这份快照已经有 233 分，但它是补充论文，`select.py` 不给热度加分。如果给：0.04·log2(1+233/20) = 0.146，rank 0.626，从第 8 升到第 5（排在 4 篇 0.66–0.68 之后、0.62 之前）。入选不变（9 篇全入选），`star_hint` 也不变（只看 `star_candidate`）。所以这条规则对这一篇**没有实际影响**。
  - 换到大批次就有影响了：2026-11-25 的 AI Infra 有 26 篇相关，切线 0.50，0.48 的补充论文会落在前 15 之外，加上热度（0.626）就能进。不过即使被挤出，`hot.py` 仍会把它保送回来（`place()` 只看 `tags`，不看 `min_score`），所以热点论文不会因此丢失，只会晚一天出现在正文。
- **诊断**：
  - 按分档表，摘要命中 0.45–0.54 一档的「Single-GPU … evaluation, self-built or outdated baselines」：「Implemented on three Blackwell GPUs」是单卡实测，对比的是「native FP64」，不是 scope 要求的「strong mainstream implementations」。comment 自己写着「Preliminary version … further measurements will follow」，没有代码。论文的主体是组合优化和下界（「pose the choice of a scheme as a combinatorial program」「derive lower bounds on the GEMM count over the whole family」），是数值方法，不是系统。
  - 精读证实了摘要里的证据偏弱：「up to 83x on B300」的对照是被削弱的原生 FP64，同卡上 cuBLAS 自带的 FP64 模拟也有约 70 倍；在 FP64 没被削弱的 B200 上只快约 2 倍。按 ⭐ 硬规则它有真实硬件上的加速，但「fair, mainstream baselines」这一条要打折扣。论文的价值在方法（新格式给出可表示值和累加器精度就能搜出方案和下界），这在评分表里没有对应的一项。
  - 话题在范围边缘：FP64 矩阵乘是科学计算的负载，不是训练或推理。scope 的相关条件是「the systems side of AI — making models train, serve or run faster」，FALSE 里有「general distributed systems unrelated to AI」。我推测 agent 把它当成「勉强相关」，所以分数压在相关线附近，依据有两条：同批的 2611.35524 Upright DRAM on Logic 只有设计空间探索、没有真实硬件（「We size this design with a design space exploration」，按分档表应在 0.20–0.44 的「Simulator-only」），却因为负载是 LLM 解码拿了 0.50，比有实测的本篇高；另一篇同话题的 2611.31030 Emulated FP64 BLAS in Blocked Triangular Inversion（2026-11-23，有四块 GPU 的实测和代码）只拿了 0.30，落在相关线以下。这两篇的处理是一致的：FP64 模拟被当作 HPC 话题。
  - HN 上的关注来自标题和硬件趋势（AI 芯片削弱 FP64，用低精度单元算 FP64），这类读者兴趣不在 AI Infra 评分表的维度里，属于已有的原因 5（重要性来自摘要之外）。
- **对比（同批次排在它前面的）**：
  - 2611.35314 ZenAttention（E，0.66）：同样是单卡（「628 effective TOPS on an RTX 5090」），但对照的是主流实现「1.45x SageAttention2++」，「one kernel runs without retraining across eight streaming video and world models」，有代码。单卡这一条没把它压下去，因为基线、开源、AI 负载三项都有。
  - 2611.35212 Ambar（H，0.68）：「increases the number of agents per server by 5.9x」，Agent 沙箱是 scope 里明确列出的方向，评分表各项能对上。
  - 2611.35524 Upright DRAM on Logic（F，0.50）：见上，只有设计空间探索，分数却比本篇高 0.02，说明「AI 负载」在实际打分里比「真实硬件」更重。
- **建议**：不改评分规则。
  - 如果把「在 AI 加速器上用低精度单元模拟高精度运算」明确写进 D / F 的相关范围，误伤检查（五个论文池，检索 emulat / Ozaki / FP64 / double precision）：会把 2611.31030（0.30，HPC 数值精度分析）抬进相关，它的读者是写数值库的人，不是 AI Infra 工程师；本篇的分数也只会从 0.48 到 0.55 左右，进不了 `star_candidate`。收益小，不建议。
  - 值得记下的是热点保送和 ⭐ 标准的关系：这篇的 ⭐ 来自 HN 榜，精读写出了「cuBLAS 自带的模拟已经拿到大部分收益」「初版，没有代码」，按 ⭐ 标准的「Count a criterion only if the paper's own evidence supports it after the reservations」本来不够格。这是 CLAUDE.md 有意的设计（「`star` 是榜单定的，不按『宁缺毋滥』否决」），不是打分的问题；如果读者觉得范围边缘的热门论文不该自动 ⭐，可以让 `hot.py` 只对 score ≥ 0.55 的论文给 `star`，其余给 `shown`。

## Search & Rec（`search-rec`）

search-rec 的评分表和 llm / ai-infra 的差别：权重项多了「strong venue acceptance in comment」和「closeness to core search/rec problems」；线上 A/B 本来就在 0.70–0.84 和 0.85 档里；0.70–0.84 档的「with code or models released」在实际打分中没有被执行（我推测，依据是 9 篇只有线上信号的工业论文都在 0.70–0.73，有没有代码不影响）。

### 2601.01684 LACONIC: Dense-Level Effectiveness for Scalable Sparse Retrieval via a Two-Phase Training Curriculum（批次 2026-01-05）——本批第 1（单独 0.70），按规则打分正确：SIGIR 录用、开源 1B/3B/8B 模型、MTEB 数字都有，但摘要自己写了「ranking 15th on the leaderboard」，不是新的参照模型；B 方向发布模型、跑 MTEB / BEIR 的论文里它和 F2LLM-v2 并列第二

- **标签**：B（检索模型），score 0.70，`star_candidate` false。cats 为 cs.IR（主）、cs.CL；comment「SIGIR 2026 camera ready」（回顾入库拿到的是最新版本，当天的 v1 不一定有）；摘要写了「We fully open source our code implementation and trained checkpoints」，但没有链接，`code` 字段为空。`affiliation` 为空，摘要没写机构。summary_zh「基于 Llama3 的 1B/3B/8B 学习式稀疏检索器，8B 在 MTEB 检索上达 60.2 nDCG@10」，漏了「74% less index memory」和开源。
- **规则版本**：新规则（search-rec v7，#173）。
- **排名**：打了 search-rec 标签 28 篇，相关 21 篇，本篇第 1，0.70 只有它一篇；11 个不同分数。`issue_cap` 20，切线 0.46。各方向最高分：B 0.70（4 篇）、G 0.66、F 0.63（7 篇）、H 0.55、E 0.52、A 0.50。本批没有 `star_candidate`。
  - 日常运行中 01-05（周一）要和 01-06、01-07 合成周三那一期，这两天没有论文池，无法核对。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个模型家族（「a family of learned sparse retrievers based on the Llama3 architecture (1B, 3B, and 8B)」）；完整的训练配方（两阶段课程）；具体数字（「60.2 nDCG@10 on the MTEB Retrieval benchmark」「74% less index memory than an equivalent dense model」）；代码和模型发布；SIGIR 录用（评分表权重项「strong venue acceptance in comment」）。
  - 缺的：0.85 档的 Typical paper 是「a released embedding / reranking model … that becomes the new reference」，本篇摘要自己写了「ranking 15th on the leaderboard as of February 5th, 2026」，说明它不是榜首；对照只有「an equivalent dense model」，没点名强基线；没有真实日志或线上验证。0.70–0.84 档的「core … method with online A/B or real-log validation at scale」它不满足，0.55–0.69 档的「A complete method on standard public benchmarks (BEIR, MTEB …) with strong baselines」之上，多出的是发布和 SIGIR。0.70 在两档交界，**是规则的正确执行**。
  - 跨批次看，77 个池子里 B 方向摘要写了 MTEB / BEIR / MMEB、又写了发布的相关论文 19 篇，中位数 0.62。过 0.75 的只有 Qwen3-VL-Embedding（0.82，「MMEB-V2 第一」，系列名可认）；本篇和 F2LLM-v2（0.70，「ranks first on 11 MTEB benchmarks」，全部发布）并列第二。发布的检索模型在 search-rec 要拿到榜首或出自能认出的大实验室才过 0.75，和原因 1、原因 5 一致。
  - 读者看重它，我推测是因为学习式稀疏检索在 LLM 底座上追平稠密检索、能在 CPU 上跑倒排索引，这对检索系统的部署有意义；这一点摘要写了（「commodity CPU hardware」），但评分表没有「部署成本」这一项，agent 没有把它当作证据。
- **对比**：
  - 2603.19223 F2LLM-v2（2026-03-20，B，0.70）：多语言 embedding 家族、MTEB 11 个子榜第一、发布全部模型和数据。证据比本篇多「第一」，分数相同（03-20 池子里的 HF 补充；日常运行中它在 03-19 的池子里，0.68）。
  - 2601.04720 Qwen3-VL-Embedding（2026-01-08，B，0.82）：MMEB-V2 第一、开源、出处能从模型名认出。
  - 2607.00004 Why Advanced Encoders Lag on Sparse Retrieval?（2026-04-20 池子，B，0.66）：同为学习式稀疏检索，摘要有分析和方法，低 0.04。
- **建议**：不改规则。本篇是本批第 1，在日常运行中必然入选；⭐ 标准的前提（核心检索问题）和「complete, reproducible or open-source method」满足，「industrial or real-scale validation」要看全文有没有 CPU 部署的规模实验。主会话可以选它。

### 2601.05513 LEAPS: An LLM-Empowered Adaptive Plugin in Taobao AI Search（批次 2026-01-09）——本批第 1（单独 0.68），按规则打分正确：淘宝 AI 搜索全量部署、写了月活规模和 A/B，但没有一个线上数字；和只有部署、没有线上数字的 Kunlun、AIGQ 同为 0.68

- **标签**：D（Query 理解），score 0.68，`star_candidate` false。cats 只有 cs.IR；comment 为空；没有代码。`affiliation`「淘宝」。summary_zh「在淘宝搜索上游加 Query 扩展、下游加相关性校验，并通过在线 A/B 验证」，写了 A/B，没写部署时间和用户规模。
- **规则版本**：新规则（search-rec v7，#174）。
- **排名**：打了标签 15 篇，相关 13 篇，本篇第 1，0.68 只有它一篇；8 个不同分数。相关篇数少于 `issue_cap` 20，全部入选。各方向最高分：D 0.68（就是本篇，D 方向只有它一篇）、C 0.62、A / B / H 0.60、E 0.55、F 0.50。本批没有 `star_candidate`。
  - 日常运行中 01-09（周五）和 01-08 合成周日那一期：相关 44 篇，本篇第 3，前面是 Qwen3-VL-Embedding（0.82）和 PROMISE（0.73），仍在前 20。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：具名大平台（「Fully deployed on Taobao AI Search since August 2025」）；用户规模（「serves hundreds of millions of users monthly」）；线上验证的字样（「Extensive offline experiments and online A/B testing show that LEAPS significantly enhances the conversational shopping experience」）；可复用的做法（上游 Query 扩展、下游相关性校验，三阶段训练）。
  - 缺的：A/B 没有一个数字，离线实验也没有数据集和数字；没有代码和会议。
  - search-rec 的 0.75 线在工业论文之间不由某一项证据决定（原因 1）。和本篇证据结构最接近的是「只有部署、没有线上数字」的 Kunlun（Meta Ads，0.68）和 AIGQ（淘宝，0.68），三篇同分。按「evidence that is not stated … counts as absent」，0.68 **是规则的正确执行**。
- **对比**：
  - 2611.22503 From Relevance to Utility: Rubric Alignment in Yuanbao Search（2026-11-17，A，0.74）：同为 LLM 时代的中文搜索产品，具名平台加线上数字，高 0.06。
  - 2603.01486 Agentic Multi-Source Grounding … A DoorDash Case Study（2026-03-02，D，0.66，SIGIR 2026）：同为 Query 理解、具名平台、部署（「serving over 95% of daily search impressions」），有离线数字（「+4.6pp over the legacy production system」）但没有线上 A/B 数字，低 0.02。
- **建议**：不改规则。本篇在日常运行中必然入选（本批第 1、合期后第 3）。⭐ 标准的前提和「industrial or real-scale validation」满足，主会话读全文后可以选。

### 2601.06021 Chaining the Evidence: Robust Reinforcement Learning for Deep Search Agents with Citation-Aware Rubric Rewards（批次 2026-01-09）——本批第 3（3 篇 0.60 里靠池子顺序排第一），按规则打分正确：有代码，但摘要没有一个数字、没有点名榜单；同一篇论文在 01-12 的池子里作为 HF 补充又打了一次，0.64

- **标签**：A（搜索 Agent / Deep Research），score 0.60，`star_candidate` false；另有 llm G 0.56。cats 只有 cs.CL；comment 为空；`code` 为 https://github.com/THUDM/CaRR。`affiliation` 为空（代码地址写着 THUDM，按 `classify.md`「only if an institution/company is stated in the abstract or comment」不算写明）。summary_zh「提出 CaRR 细粒度奖励，要求深度搜索 Agent 找出隐藏实体并给出引用、构成完整证据链」，摘要本来就没有数字。
- **规则版本**：新规则（search-rec v7，#174）。
- **排名**：相关 13 篇，本篇第 3；0.60 有 3 篇（本篇、Efficient Temporal-aware Matryoshka Adaptation、RECOR），本篇在池子第 1 位（cs.CL、投稿最晚），同分排第一。相关篇数少于上限，全部入选。A 方向只有本篇一篇。
  - 和 01-08 合期后：相关 44 篇，本篇第 10，在前 20。
  - **两次打分**：01-12 的池子（#80 之前入库，旧规则；search-rec 的打分部分相同）把它作为 HF 补充又打了一次：search-rec A 0.64、llm F 0.62。和 01-12、01-13、01-14 合成周三那一期时它排第 6。日常运行中 01-09 的池子先建，01-12 的 `build` 会去掉它；回顾批次的建池顺序反过来，所以两个池子都有。同一组相邻池子里 search-rec 还有 Over-Searching（0.57 / 0.56）一对。
- **热度**：本批 `src` 只有 `arxiv`；01-12 的那一份来自 HF Daily，但历史批次没有热度快照，排序只按分。
- **诊断**：
  - 摘要能计分的：一个针对 deep search agent 的奖励设计（CaRR、C-GRPO）；代码和数据；「exhibits strong generalization to open-ended deep research tasks」。
  - 缺的：「consistently outperforms standard outcome-based RL baselines across multiple deep search benchmarks」没有点名榜单、没有数字、没写模型规模；对照只是自己的 outcome-reward 基线。评分表 0.55–0.69 档要「complete method on standard public benchmarks … with strong baselines」，本篇连榜单名都没写，0.60 在这一档的下部，**是规则的正确执行**。
  - 跨批次看，77 个池子里 A 方向相关 223 篇，≥0.70 只有 6 篇、≥0.75 只有 KARL（0.76）。过 0.70 的都写了具体数字（OpenResearcher 的「54.8% accuracy on BrowseComp-Plus, a +34.0 point improvement」、Agentic Search in the Wild 的 14M 条真实查询）。
  - 出处：代码地址写着 THUDM，`affiliation` 没填，和 Gated DeltaNet-2 的 NVlabs 情况相同（原因 5）。
- **对比**：
  - 2603.20278 OpenResearcher（2026-03-18，A，0.72）：同为训练 deep research agent，写了模型规模、语料规模、榜单和数字，全部发布，高 0.12。
  - 2603.15594 OpenSeeker（2026-03-16，A，0.68）：开源全部训练数据、有数字，高 0.08。
- **建议**：不改规则。摘要没有数字的方法论文，规则无从计分；本篇在日常运行中入选（单批第 3、合期第 10），够不上 ⭐ 提名是证据问题。

### 2601.08620 ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios（批次 2026-01-13）——本批第 1（单独 0.72），按规则打分正确；它是 77 个池子里 search-rec H 方向（评测 / Benchmark）唯一过 0.70 的论文，H 方向 284 篇没有一篇过 0.75

- **标签**：H（评测 / Benchmark / 生成式引擎），score 0.72，`star_candidate` false；另有 vlm D 0.50。cats 为 cs.AI（主）、cs.CV；comment 为空；`code` 为空，摘要给了 https://hf.co/vidore。`affiliation` 为空。summary_zh「ViDoRe v3基准评测含表格、图表和跨文档综合的视觉RAG流程」，漏了规模（10 个数据集、约 26,000 页、3,099 条人工核验的查询、6 种语言、12,000 小时标注）和全部结论。
- **规则版本**：新规则（search-rec v7，#177）。
- **排名**：打了标签 28 篇，相关 24 篇，本篇第 1，0.72 只有它一篇；12 个不同分数。切线 0.47。各方向最高分：H 0.72（3 篇）、G 0.68、F 0.60（8 篇）、B 0.60、A 0.58、C 0.53、E 0.50（5 篇）。本批没有 `star_candidate`。
  - 日常运行中 01-12、01-13、01-14 合成周三那一期：相关 76 篇，本篇和 01-12 的 Applying Embedding-Based Retrieval to Airbnb Search 同为 0.72，同分按批次顺序本篇第 2。01-12 是旧规则池子，search-rec 的打分部分相同。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：规模（「10 datasets … ~26,000 document pages paired with 3,099 human-verified queries, each available in 6 languages」「12,000 hours of human annotation effort」）；标注的完整度（相关性、bounding box、参考答案）；对现有 RAG 流程的评测结论（「visual retrievers outperform textual ones, late-interaction models and textual reranking substantially improve performance」）；可商用的发布许可。
  - 缺的：结论没有一个数字，没有点名被评测的模型。0.85 档的「benchmark that becomes the new reference」从摘要判断不了。
  - 跨批次看，77 个池子里 search-rec H 方向相关 284 篇，中位数 0.52，≥0.70 只有本篇，第二高是 DRACO（0.68）。评分表 0.85 档写了「a released … benchmark that becomes the new reference」，0.70–0.84 档没有给评测基准的写法；实际打分中评测基准的天花板就在 0.70 左右。这和原因 12 在 LLM I 方向看到的一样：只看摘要分不出哪个基准以后会被广泛采用。
  - 「ViDoRe」是已有的系列名（v1、v2 之后的第三版）。我推测系列名和标注规模一起把它抬到了 H 方向的最高分，依据是同批同为基准、证据更具体（有数字、有代码）的 DeepResearch Bench II 只有 0.62；但 star_why 为空，无法确认。
  - 本篇主要评测视觉检索器和多模态生成，有 vlm 标签（D，0.50），S5 在这里起了作用。
- **对比**：
  - 2601.09562 MM-BRIGHT（2026-01-14，H，0.58）：同为多模态检索基准、有代码和数字，规模小一个量级，见下一节。
  - 2602.11685 DRACO（2026-02-12，H，0.68）：跨领域 deep research 基准、有发布，低 0.04。
  - 2601.08536 DeepResearch Bench II（同批，H，0.62）。
- **建议**：不改规则。
  - 要让评测基准过 0.75，规则得给「大规模人工标注、开放许可的基准」一个高档。77 个池子里 H 方向相关 284 篇，按关键词粗筛有 116 篇写了代码或数据的发布，从摘要分不出哪个会成为参照，误伤面太大。
  - 本篇在日常运行中必然入选（单批第 1、合期第 2）。⭐ 标准的前提（核心检索 / RAG 评测）满足，「complete, reproducible or open-source」满足，主会话可以选它。

### 2601.09562 MM-BRIGHT: A Multi-Task Multimodal Benchmark for Reasoning-Intensive Retrieval（批次 2026-01-14）——单批第 5，本批相关只有 19 篇、全部入选；但日常运行中和 01-12、01-13 合成一期时，它在 12 篇 0.58 里因池子顺序排第 25，被折叠。0.58 合乎 H 方向的常见分数

- **标签**：H，score 0.58，`star_candidate` false。cats 只有 cs.IR；comment 是 v3 的勘误说明（「Fixes a Biology evaluation bug in Table 6 … rankings and conclusions are unchanged」），没有录用信息；`code` 为 https://github.com/mm-bright/MM-BRIGHT。`affiliation` 为空。summary_zh「含 2803 条真实查询、覆盖 29 个技术领域的多模态检索基准，最佳多模态模型仅 27.6 nDCG@10」，写了关键数字。没有 vlm 标签。
- **规则版本**：新规则（search-rec v7，#178）。
- **排名**：打了标签 27 篇，相关 19 篇，本篇第 5；0.58 有 3 篇（DeepResearchEval、OpenDecoder、本篇），本篇在池子第 282 位，同分排最后。9 个不同分数。相关篇数少于 `issue_cap`，全部入选。各方向最高分：C 0.66、G 0.62、H 0.58（4 篇）、E 0.58、A 0.57、F 0.56（6 篇）、D 0.56。本批没有 `star_candidate`。
  - **日常运行**：01-14 是周三，那一期覆盖 01-12、01-13、01-14。合并后相关 76 篇，第 14 到第 25 名全是 0.58（12 篇），前 20 只收得下其中 6 篇（D 方向的方向名额占了 0.56 的一个位置）。本篇是 3 个批次里最晚的、池子位置靠后，排第 25，被折叠；要到 0.59 才进前 20。H 方向的名额已经给了 ViDoRe V3。这是原因 2（切线附近同分扎堆）的又一例。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：「the first multimodal benchmark for reasoning-intensive retrieval」；规模（「2,803 real-world queries spanning 29 diverse technical domains, with four tasks」）；具体数字和点名的模型（「BM25 achieves only 8.5 nDCG@10 … the best multimodal model Nomic-Vision reaches just 27.6 nDCG@10 on multimodal-to-text retrieval actually underperforming the best text-only model (DiVeR: 32.2)」）；代码和数据。
  - 缺的：没有会议；规模比 ViDoRe V3 小一个量级；「多模态模型不如纯文本模型」是一个反常的结论，但摘要只把它当作「headroom」，没有写成对通行做法的否定。
  - H 方向 284 篇的中位数是 0.52，本篇 0.58 在中位数之上；同批同为「推理密集型检索」基准的 TEMPO 0.57。按 H 方向的实际打分，0.58 **合乎规则**。和 ViDoRe V3 相差 0.14 偏大，但差别有来源：ViDoRe V3 多了十倍的规模、12,000 小时的人工标注和系列名，本篇多了数字和代码。
  - S5：本篇的主要实验是评测多模态检索模型（GME、CLIP、SigLIP、BGE-VL、Nomic-Vision），查询里有图表和截图。vlm 的范围包括「multimodal benchmarks」「documents, OCR, tables, charts, GUI screenshots」，可能该打 vlm 标签，没打。不影响 search-rec 的入选。
- **对比**：
  - 2601.08620 ViDoRe V3（2026-01-13，H，0.72），见上一节。
  - 2601.09523 TEMPO（同批，H，0.57）：同为推理密集型检索基准，低 0.01。
- **建议**：不改分数规则。
  - 合期后被折叠是同分扎堆和池子顺序的问题（原因 2、P1）。P1（同分时用代码、会议打破平局）在这里可能把它往前推（本篇有代码），但 P1 的顾虑仍在：回顾批次的 comment 带当天没有的录用信息，「有代码」会把没有代码的分析论文往后推。
  - 入库层面这类论文靠读者 boost 和回顾刊的 `--must`。

### 2601.12681 HyFormer: Revisiting the Roles of Sequence Modeling and Feature Interaction in CTR Prediction（批次 2026-01-19）——本批第 1（单独 0.72），按规则打分正确：十亿级工业数据、点名的强基线、缩放行为和线上 A/B 都写了，但平台没具名、线上没有数字、没有参数量和代码；和 LLaTTE 是同一种情况

- **标签**：F（推荐系统），score 0.72，`star_candidate` false。cats 只有 cs.IR；comment 为空；没有代码；`affiliation` 为空（摘要只写「high-traffic production systems」，按 `classify.md`「only if an institution/company is stated」留空是对的）。summary_zh「把长序列建模与特征交互合并进单一 Transformer 主干，在十亿级工业数据上超过 LONGER 与 RankMixer」，没写线上 A/B 和缩放行为。
- **规则版本**：search-rec v7（#183，2026-12-01 08:56 UTC 合并，在 #82 之后）。这 6 个池子（01-19、01-20、01-26、02-02、02-03、02-04）都在 #82 之后入库，下同。
- **排名**：打了 search-rec 标签 33 篇，相关 29 篇，15 个不同分数，切线 0.50。本篇第 1，0.72 只有它一篇；第 2 名是 2601.11808 SIVF（G，0.66）。F 方向 4 篇，第二高 0.52。
  - 日常运行中 01-19（周一）和 01-20（周二）会并进周三 01-21 那一期（01-21 没有论文池）。两批合并后相关 49 篇，本篇仍是第 1。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它，排序只按分。本清单 01-19 至 02-04 的其余 8 篇都一样，不再重复。
- **诊断**：
  - 摘要能计分的：工业规模的离线数据（「Extensive experiments on billion-scale industrial datasets」）；点名的工业强基线和对等预算（「consistently outperforms strong LONGER and RankMixer baselines under comparable parameter and FLOPs budgets」）；缩放行为（「superior scaling behavior with increasing parameters and FLOPs」）；线上验证（「Large-scale online A/B tests in high-traffic production systems further validate its effectiveness, showing significant gains over deployed state-of-the-art models」）。
  - 缺的：平台名、线上数字、参数量、离线数字、代码、会议。
  - 对照评分表：对得上 0.70–0.84 档的「A core retrieval / ranking / recommendation method with online A/B or real-log validation at scale」，0.72 在这一档的下部。原因 1 的 search-rec 一条已经记下：只有线上信号、没有平台名和规模数字的工业论文停在 0.70–0.73（LLaTTE 0.72），本篇是同一种情况，**是规则的正确执行**。
  - 出处：LONGER 和 RankMixer 都是字节的线上模型，和 0.80 的 TokenMixer-Large 是同一条研究线。打标签的 agent 没有把这两个基线名当作出处线索，`affiliation` 为空，star_why 也没写。我推测读者看重它，是因为它来自这条已经在字节多场景部署的研究线；这只能从基线名推出来，摘要没有写明。
- **对比**：
  - 2601.17836 SparseCTR（01-26，F，0.74）：平台没具名，但有线上数字（「increased CTR by 1.72% and CPM by 1.41%」）、缩放规律（「maintaining performance improvements across three orders of magnitude in FLOPs」）和代码。比本篇多线上数字和代码，高 0.02，仍没过 0.75。
  - 2602.01865 GRAB（02-02，F，0.74）：具名平台（百度）加两个线上数字，见 GRAB 一节。
  - 2602.06563 TokenMixer-Large（02-06，F，0.80）：同一条研究线，写了字节、7B / 15B 参数和四个场景的线上数字。差别正是平台名、参数量和线上数字三项。
- **S12**：本篇写了缩放行为和线上 A/B，但平台没具名，缩放也只写成「superior scaling behavior」，没有测出幂律。不命中。
- **建议**：不改。本篇在日常运行中是那一期的第 1，⭐ 标准的前提（核心推荐问题）和「industrial or real-scale validation」都满足，主会话读全文后可以直接选。

### 2601.11888 Agentic-R: Learning to Retrieve for Agentic Search（批次 2026-01-19）——进了前 20（单批第 4，合并后第 5），0.62 是规则的正确执行：7 个公开 QA 榜单、有代码，但没有一个数字；A 方向在 77 个池子里过 0.75 的只有 1 篇

- **标签**：A（搜索 Agent / Deep Research），score 0.62，`star_candidate` false。cats 为 cs.IR（主）、cs.CL；comment 为空；代码 `github.com/8421BCD/Agentic-R`；`affiliation` 为空。summary_zh「为 agentic search 训练同时考虑局部相关性与全局答案效用的检索器」。
- **排名**：本批相关 29 篇，本篇第 4，0.62 只有它一篇。A 方向 5 篇，第一是 2601.13217 Mr Dre（0.64，ACL 2026 SAC Highlight），所以本篇不靠方向名额，靠分数进前 20。01-19、01-20 合并后相关 49 篇，本篇第 5，排在同为 A 方向的 Rerank Before You Reason（0.63）后面。
- **诊断**：
  - 摘要能计分的：一个明确的问题（「how to design a retriever for agentic search remains largely underexplored」）；方法（用局部相关性加全局答案正确性衡量段落效用，agent 和检索器交替迭代训练）；评测规模（「seven single-hop and multi-hop QA benchmarks」「consistently outperforms strong baselines across different search agents」）；代码。
  - 缺的：没有一个结果数字，基线没点名，搜索 agent 没点名，没有工业数据或线上验证，没有会议。
  - 对照评分表：0.55–0.69 档的「A complete method on standard public benchmarks … with strong baselines」，本篇正好是这一类，0.62 在档中间。0.70–0.84 档要的线上或真实日志验证、「a rigorous study that contradicts a common practice」都没有。**是规则的正确执行**。
  - 跨批次看，A 方向本来就很难过 0.70。77 个现行规则池子（全部 80 个去掉 v1 的 11-23 至 11-25）里，search-rec A 方向相关 223 次打分，≥0.70 的 6 篇，≥0.75 的只有 KARL（03-05，0.76，和 Claude 4.6、GPT 5.2 比、自建六类任务的基准）。另外 5 篇是：真实使用日志（Agentic Search in the Wild，14M 条请求）、具名产品加线上数字（Yuanbao Search 0.74）、完整开源的训练流程（OpenResearcher、REDSearcher 0.72），和一篇推翻通行做法的研究（Beyond Semantic Similarity，05-04，0.72：不用任何 embedding 模型、只用 grep 等终端工具，在 BRIGHT、BEIR 上超过稀疏、稠密和重排基线）。本篇是标准 QA 榜单上的方法论文，不属于这几类。
- **对比**：
  - 2605.05242 Beyond Semantic Similarity（05-04，A，0.72）：同样研究「agentic search 该用什么样的检索」，没有代码、没有数字，但结论和通行做法相反（「without any embedding model, vector index, or retrieval API」），高 0.10。这说明 A 方向的 0.70 以上靠的是结论是否出人意料，代码和榜单数量起的作用小。
  - 2601.13217 Mr Dre（同批，A，0.64）：评测类，有数字（「regress on 16-28% of previously covered content」）、代码、ACL 2026 SAC Highlight，只高 0.02。
- **建议**：不改。本篇在前 20 里；按 ⭐ 标准，前提满足，「complete, reproducible or open-source method」有代码，另一条要看全文有没有足够的实验，主会话可以按标准判断。

### 2601.14224 Rerank Before You Reason: Analyzing Reranking Tradeoffs through Effective Token Cost in Deep Search Agents（批次 2026-01-20）——本批第 1（0.63），按规则打分正确：分析类论文，有代码和 ACL Findings，但只有一个榜单、没有一个数字；和原因 10 记下的 search-rec 分析论文同在 0.60–0.66

- **标签**：A，score 0.63，`star_candidate` false。cats 只有 cs.IR；comment「Findings of ACL 2026」（回顾入库拿到的是最新版本）；代码 `github.com/sahel-sh/DeepHone`；`affiliation` 为空。summary_zh「在 BrowseComp-Plus 上提出有效 token 成本指标，发现适度重排比增加推理预算更省成本」，写对了结论。
- **排名**：本批打了标签 20 篇，相关 20 篇，全部入选；本篇第 1，第 2 名 0.56。本批只有 9 个不同分数，最高才 0.63，是这 6 个池子里分数最低的一批（单个池子 n_arxiv 434 篇）。01-19、01-20 合并后相关 49 篇，本篇第 4。
- **诊断**：
  - 摘要能计分的：一个分析问题（「how to allocate reasoning budget in deep search pipelines, focusing on the role of listwise reranking」）；新指标（effective token cost）；一个和通常做法相反的结论（「moderate reranking often yields larger gains than increasing search-time reasoning, achieving comparable accuracy at substantially lower cost」）；代码；ACL Findings。
  - 缺的：只有 BrowseComp-Plus 一个榜单；没有一个数字（「substantially lower cost」没说低多少）；模型和重排器没点名。
  - 对照评分表：0.70–0.84 档的「a rigorous study that contradicts a common practice, with code or models released」，本篇有代码，结论也和「加推理预算」的通行思路相反；但「rigorous」能依据的只有「tradeoffs between model scale, reasoning effort, reranking depth」，没有数字，只有一个榜单。按「evidence that is not stated counts as absent」落在 0.55–0.69 档，**是规则的正确执行**。
  - 它属于原因 10 记下的那一类：search-rec 里以分析为主要贡献、结论和通行做法相反的论文，大多在 0.60–0.66。这 6 个池子里同类的还有 5 篇，见「Search & Rec 清单批次的误伤检查」。
- **对比**：2602.21456 Revisiting Text Ranking in Deep Research（02-25，A，0.66，SIGIR 2026）：同样在 BrowseComp-Plus 上研究深度搜索里的排序，点名了「2 open-source agents, 5 retrievers, and 3 re-rankers」，结论里也有「re-ranking is highly effective」，没有数字和代码，高 0.03。两篇的差在评测规模写没写出来，不在代码。
- **S13**：不命中。研究对象是检索流水线里的重排（满足限定一），但只有一个榜单（不满足「3 个以上数据集或代表方法」），也没有数字说明通行做法的结论受影响多大（不满足限定二）。
- **建议**：不改。本篇在日常运行中是那一期的第 4，主会话可以按 ⭐ 标准选（前提满足；有代码；「a finding that changes common beliefs」要看全文的数字是否支撑）。

### 2601.17438 UniGRec: Unified Generative Recommendation with Soft Identifiers for End-to-End Optimization（批次 2026-01-26）——进了前 20（单批第 9，6 篇 0.60 里排第 6；合并后第 15），0.60 是规则的正确执行：公开数据集上的方法论文，有代码，没有数据集名和数字；同一思路、多了 SIGIR 录用的 DIGER 是 0.63

- **标签**：F，score 0.60，`star_candidate` false。cats 为 cs.IR（主）、cs.LG；comment「11 pages, 6 figures」；代码 `github.com/Jialei-03/UniGRec`；`affiliation` 为空。summary_zh「用可微软标识符联合训练分词器与推荐器，解决训练与推理不一致」。
- **排名**：本批打了标签 59 篇，相关 56 篇，16 个不同分数，切线 0.52。本篇第 9；0.60 有 6 篇，本篇在池子里排最后（第 700 位），同分排第 6。F 方向 16 篇，第一是 SparseCTR（0.74），本篇第 3 档。
  - 日常运行中 01-26（周一）会和 01-27、01-28 合成周三那一期。合并后相关 107 篇，本篇第 15；非配额名额的最后一篇是 0.58 的 PaperSearchQA，8 篇 0.60 全部入选，本篇离切线还有 0.02。
- **诊断**：
  - 摘要能计分的：生成式推荐里的一个公认问题（分词器和推荐器分开训练）；完整的方法（可微软标识符加三个配套机制）；代码。
  - 缺的：数据集没点名（「Extensive experiments on real-world datasets」），没有一个数字，基线没点名，没有会议、工业数据和线上验证。
  - 对照评分表：0.55–0.69 档的「A complete method on standard public benchmarks … with strong baselines」，数据集和基线都没点名，0.60 在档的中下部。**是规则的正确执行**。
- **对比**：2601.19711 DIGER: Differentiable Semantic ID for Generative Recommendation（01-27，F，0.63）：同样是让推荐损失直接更新语义 ID，同样「multiple public datasets」、没有数字、有代码，多了「Accepted by SIGIR2026」，高 0.03。两篇在合并后的那一期里都入选（第 5 和第 15）。
- **建议**：不改。

### 2601.20083 LLaTTE: Scaling Laws for Multi-Stage Sequence Modeling in Large-Scale Ads Recommendation（批次 2026-01-28）——本批第 1（单独 0.72），按规则打分正确：Meta 线上部署、有转化提升和缩放规律，但没写模型规模；search-rec 里只有线上信号、没有规模数字的工业论文都停在 0.70–0.73

- **标签**：F（推荐系统），score 0.72，`star_candidate` false。cats 为 cs.IR（主）、cs.AI、cs.LG；comment 只有「Lee Xiong, Zhirong Chen, and Rahul Mayuranath contributed equally to this work」；没有代码；`affiliation` 为「Meta」。summary_zh「在生产级广告推荐中发现序列建模服从幂律缩放，语义特征是缩放的前提，并用两阶段架构满足延迟约束」，没写 4.3% 的线上数字。
- **规则版本**：新规则（search-rec v7）。#82 没有改 search-rec 的 scope，升级到 v7 只是因为 `classify.md` 加了 S5，所以 search-rec 的打分规则和旧批次相同。
- **排名**：打了 search-rec 标签 26 篇，其中相关（≥0.45）23 篇，本篇第 1，0.72 只有它一篇。`issue_cap` 20，切线 0.47。F 方向 6 篇，第二高 0.60（MERGE）。
  - 回顾刊按单个批次出。按日常运行，2026-01-28 是周三，那一期要覆盖上一期之后的几个批次；2026-01-26 的论文池后来入库了（#185）。01-26、01-27、01-28 合成一期后相关 107 篇，本篇第 2，排在 01-26 的 2601.17836 SparseCTR（0.74）后面；01-27 的 2601.17617 Agentic Search in the Wild 在 01-26 的池子里是 0.66，合并时用的是这个分数，排第 4。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它，排序只按分。
- **search-rec 评分表和 llm / ai-infra 的差别**（第一次复盘这个主题）：
  - 权重项多了两项：「closeness to core search/rec problems」和「strong venue acceptance in comment」。会议录用在 search-rec 是明写的加分项，在 llm、ai-infra 不是。
  - 工业验证本身就是主要证据：「industrial / real-scale validation (online A/B, real logs, millions of items)」。0.85 档的 Typical paper 是「A production system at a major platform with online A/B results and enough detail to reproduce」，0.70–0.84 档是「A core retrieval / ranking / recommendation method with online A/B or real-log validation at scale, or a rigorous study that contradicts a common practice, with code or models released」。LLM 要靠 #82 的 S3 才有这一维，search-rec 一开始就有。
  - 0.70–0.84 档末尾的「with code or models released」在实际打分里没有被执行：按关键词粗筛 37 个现行规则池子里 search-rec ≥0.70 的 28 篇，工业论文大多没有代码，仍拿到 0.70–0.80。
- **诊断**：
  - 摘要能计分的：生产部署和线上数字（「Deployed as the largest user model at Meta, this multi-stage framework drives a 4.3% conversion uplift on Facebook Feed and Reels」），一个可推广的发现（「sequence modeling in recommendation systems follows predictable power-law scaling similar to LLMs」「semantic features bend the scaling curve: they are a prerequisite for scaling」），以及可复用的架构做法（两阶段、上游异步用户模型）。出处从「Meta」「Facebook Feed and Reels」就能认出，`affiliation` 也填了 Meta，所以原因 5（看不到出处）在这里不成立。
  - 缺的是规模数字：摘要说「largest user model at Meta」「deeper and longer architectures」，但没有参数量、序列长度、数据量；没有 A/B 的字样，也没写实验做法；没有代码。按「evidence that is not stated (scale, baselines, release) counts as absent」，落在 0.70–0.84 档下部，0.72 是**规则的正确执行**。
  - 跨批次看，search-rec 的 0.75 线卡的是规模数字（按关键词粗筛，「线上 / 部署」「规模数字」「代码」「会议」四项）：
    - ≥0.70 的 28 篇里，只有线上 / 部署信号、没有规模数字和代码的 9 篇全在 0.70–0.73：PROMISE 0.73、App Store 0.73、GEMs 0.72、UG-Separation 0.72、本篇 0.72、Airbnb 0.72、MTFM 0.71、2607.24439 0.70、MBGR 0.70。
    - ≥0.75 的 8 篇里，5 篇工业论文有 4 篇写了参数量或数据规模（TokenMixer-Large 0.80、Beyond Item IDs 0.78、Douyin Multimodal Embedding 0.76、Generative Recommendation for Large-Scale Advertising 0.76），另一篇 Mosaic（Meta，0.76）有会议录用。
  - 这是原因 1 在 search-rec 的形式：线上部署在这个主题只够 0.70，规模数字才把它推过 0.75。
- **对比**：
  - 2602.06563 TokenMixer-Large（2026-02-06，F，0.80，`star_candidate`）：同为大平台上线的排序模型、同样没有代码，多了「scales its parameters to 7-billion and 15-billion」和四个业务场景的线上数字（「+1.66% in orders and +2.98% in per-capita preview payment GMV … +2.0% in advertising … +1.4% revenue growth for live streaming」）。差 0.08 主要来自参数量和多场景。
  - 2603.06586 Scaling Multilingual Semantic Search in Uber Eats Delivery（同批，B，0.69）：「hundreds of millions of query-document interactions」「six markets and three verticals」，有数据规模，但没有线上数字（「substantial recall gains over a strong baseline」），低 0.03。
  - 2601.20199 MERGE（同批，F，0.60，CIKM'26，有代码）：「online A/B tests show substantial gains in key business metrics」，没写平台和数字。有代码和会议录用，仍比本篇低 0.12，说明具名平台加具体数字比代码分量重。
- **建议**：
  1. （可选，S12）search-rec 的 0.70–0.84 档加一句：「在具名大平台的生产数据上测出推荐模型的幂律缩放，并给出部署后的线上指标：可给 0.75–0.80」。
     - 误伤检查（37 个现行规则池子）：search-rec 相关论文里摘要同时含缩放规律和线上 / 部署的 11 篇。要求「测出缩放规律」（不是引用别人的）和「具名平台 + 线上数字」两条，命中 3 篇：本篇（0.72）、TokenMixer-Large（已经 0.80，不变）、2602.10811 EST（2026-02-11，0.66，「EST exhibits a stable and efficient power-law scaling relationship」「Deployed on Taobao's display advertising platform … 3.27% RPM … 1.22% CTR lift」，会从本批第 7 升到第 1）。不命中：PROMISE（平台没具名、是测试时缩放）、UG-Separation 和 MBGR（只是引用缩放规律）、SOLARIS（Meta 部署但没测缩放）。所以这条规则改变 2 篇的分数，2 篇都是本批同类里证据最强的，我不认为是误报。
     - 价值有限：本篇本来就是本批第 1，改了只多一个 ⭐ 提名。优先级低于 S1–S10。
  2. 不改分数也可以：本篇是第 1，主会话可以按 ⭐ 标准（「industrial or real-scale validation」+「a finding that changes common beliefs」）直接选它，`star hints` 为空不妨碍。

### 2602.01865 GRAB: An LLM-Inspired Sequence-First Click-Through Rate Prediction Modeling Paradigm（批次 2026-02-02）——本批第 1（单独 0.74），差 0.01 没到 ⭐ 提名：具名平台（百度）、全量上线、两个线上数字和缩放行为都写了，没有参数量和代码；search-rec 有 12 篇停在 0.74，0.75 一篇都没有

- **标签**：F，score 0.74，`star_candidate` false。cats 为 cs.IR（主）、cs.AI；comment 为空；没有代码；`affiliation` 为「Baidu」（标题全称「Generative Ranking for Ads at Baidu」）。summary_zh「百度广告的端到端生成式 CTR 模型 GRAB，全量上线后收入提升 3.05%，CTR 提升 3.49%」，写全了平台和数字。
- **排名**：本批打了标签 56 篇，相关 53 篇，15 个不同分数，切线 0.51。本篇第 1，第 2 名 0.64；本批没有 `star_candidate`。
  - 日常运行中 02-02（周一）、02-03（周二）、02-04（周三）合成周三那一期，三个池子都有。合并后相关 100 篇，本篇第 2，排在 Nemotron ColEmbed V2（0.76）后面；VK-LSVD（02-04，0.74）同分，按批次顺序排在本篇后面。
- **诊断**：
  - 摘要能计分的：具名平台和全量部署（「Full-scale online deployment demonstrates that GRAB significantly outperforms established DLRMs, delivering a 3.05% increase in revenue and a 3.49% rise in CTR」）；缩放行为（「its expressive power shows a monotonic and approximately linear improvement as longer interaction sequences are utilized」）；新的注意力机制（CamA）。
  - 缺的：参数量、离线数字、基线没点名、复现细节、代码、会议。
  - 对照评分表：对得上 0.70–0.84 档的「online A/B or real-log validation at scale」，接近 0.85 档的「A production system at a major platform with online A/B results」，缺「enough detail to reproduce」。0.74 和 0.76 都说得过去，**按规则不算打错**。
  - 原因 1 的 search-rec 一条在这里又得到一个例子：具名平台加线上数字，0.74，和 SORT（AliExpress）、Multi-Value（淘宝）、Yuanbao Search 同分。77 个现行规则池子里，`affiliation` 非空、摘要写了线上或部署并带百分比数字的 search-rec 相关论文 31 篇，≥0.75 的只有 5 篇（GenPage、LinkedIn 的 2602.12354、RecGPT-V3、UniPinRec、抖音多模态 embedding），其余 26 篇在 0.50–0.74。
  - **0.74 是 search-rec 的一个停留点**：77 个现行规则池子里 search-rec 打 0.74 的 12 篇，0.75 的 0 篇，0.76 的 6 篇；12 篇里 10 篇是摘要写了线上或部署的工业论文（SparseCTR、Zenith、本篇、IDProxy、SORT、Multi-Value、FLUID、OxygenREC-v2、PushDualGen、Yuanbao Search），另外两篇是 VK-LSVD 数据集和 jina-embeddings-v5。别的主题 0.74 和 0.76 的比例是 llm 8 / 13、ai-infra 7 / 15、vlm 6 / 6。我推测 agent 对「证据强、但拿不准要不要提名 ⭐」的工业论文倾向于给 0.74，依据是 0.75 本身几乎不被使用（6 个主题合计 2 次），而 search-rec 停在 0.74 的比例明显高于 llm 和 ai-infra；没有 agent 的推理记录，不能确认。
- **对比**（同一期）：
  - 2601.17836 SparseCTR（01-26，F，0.74）：平台没具名，有线上数字、缩放规律和代码，同分。
  - 2602.04460 DOS（02-04，F，0.66，WWW 2026 short，`affiliation` 美团）：「successfully deployed in Meituan's mobile application, serving hundreds of millions of users」，线上 A/B 没有数字，低 0.08。
  - 2602.01775 CrossAdapt（同批，F，0.62）：写了「Tencent WeChat Channels (~10M daily samples)」上的部署，只有离线 AUC 数字，`affiliation` 为空。
- **S12**：边缘命中。S12 要「在具名大平台的生产数据上测出推荐模型的幂律缩放，并给出线上指标或写明已部署」。本篇有具名平台、全量部署和线上数字，但缩放写的是「approximately linear improvement as longer interaction sequences are utilized」，是序列长度上的近似线性，不是幂律。按字面不命中；agent 宽松理解时会从 0.74 升到 0.75–0.80，成为本批和合并后那一期的第二个 `star_candidate`，入选名单不变。这是对清单论文有利的命中，不是误伤。
- **建议**：不改规则。本篇在日常运行中是那一期的第 2，主会话会读到它；⭐ 标准的前提和「industrial or real-scale validation」都满足，「a finding that changes common beliefs」要看全文的缩放实验。把「具名平台加线上数字」直接写成 0.75 以上会抬高上面 26 篇，其中有 RedMem-Store、IceBreaker、Qwen App 图像编辑推荐这类离核心问题较远的论文，不建议。

### 2602.02338 Rethinking Generative Recommender Tokenizer: Recsys-Native Encoding and Semantic Quantization Beyond LLMs（批次 2026-02-02）——单批第 12，进前 20；日常运行合成一期后排第 26，低于切线：10 个数据集、平均 10% 以上的提升、122 倍的成本下降和代码都写了，证据是 40 篇离线 SID 方法论文里最多的之一，分数却在它们的中下部

- **标签**：F，score 0.58，`star_candidate` false。cats 为 cs.IR（主）、cs.AI；comment 为空；代码 `github.com/FuCongResearchSquad/ReSID`；`affiliation` 为空。summary_zh「提出不依赖 LLM 的推荐原生 Semantic ID 框架 ReSID，改进表示学习和量化以服务自回归推荐」，没写 10 个数据集、10% 和 122 倍。
- **排名**：
  - 单批：相关 53 篇，本篇第 12；0.58 有 5 篇，本篇在池子里排第 65 位，同分排第 1。F 方向 11 篇，前面有 GRAB（0.74）、RecGOAT 和 Dynamic Prior Thompson Sampling（0.64）、CrossAdapt（0.62）。单批出刊时在前 20 里。
  - 日常运行（02-02 至 02-04 合成一期）：相关 100 篇，20 个不同分数。8 个方向名额（B 0.76、F 0.74、A 0.64、E 0.63、H 0.62、G 0.62、C 0.60、D 0.51）加 12 个按分补的名额，补到第 12 个正好是 8 篇 0.62 的最后一篇；0.60 和 0.58 都进不去。本篇排第 26，0.58 的 7 篇里排第 1，**低于切线**。要进这一期需要 0.62（0.62 同分时 02-02 的论文排在前面，本篇会挤掉 02-04 的 WideSeek-R1）。
- **诊断**：
  - 摘要能计分的：针对一种通行做法（「existing methods largely follow a semantic-centric pipeline: item embeddings are learned from foundation models and discretized using generic quantization schemes」）给出的替代方案；理论分析；评测规模（「extensive experiments across ten datasets」）；具体数字（「consistently outperforms strong sequential and SID-based generative baselines by an average of over 10%, while reducing tokenization cost by up to 122x」）；代码。
  - 缺的：基线没点名，没有工业数据和线上验证，没有会议。
  - 对照评分表：方法论文，没有线上或真实日志验证，按 Typical paper 落在 0.55–0.69 档。档内它写出了「standard public benchmarks」（10 个数据集）、「strong baselines」（只是没点名）、数字和代码，按权重项应在档的上部（0.64–0.68）。0.58 **在档内偏低**；分档本身没有错。
  - 跨批次看，离线的语义 ID / 生成式推荐方法论文分数和证据多少关系不大。77 个现行规则池子里，F 方向摘要讲语义 ID 或分词、没写线上、部署或工业数据的相关论文 40 篇，分数在 0.45–0.64，最高是 SID 分词器评测（0.64）和 DIGER（0.63），大部分在 0.55–0.62。证据最全的几篇（本篇 10 个数据集加数字加代码、SmartGR 四个数据集加数字）分别是 0.58 和 0.53；没有数据集名、没有数字的 UniGRec、CRAB、From Token Generation to Item Ranking 都是 0.60。
  - 打分 agent 不是整体偏严：本篇所在的子批次 b1 有 33 个相关标签，平均 0.583、最高 0.90，是这个池子 22 个子批次里平均分最高的。同一子批次的另外两篇 search-rec 论文是 0.57 和 0.56。我推测 agent 把它看成「又一个 SID 分词器变体」，标题里的「Rethinking」「Beyond LLMs」没有被当作发现计分；依据是 summary_zh 只写了做法、没写任何结果。
  - 这是原因 2 在 search-rec 的一个例子：0.55–0.64 之间的排序和证据关系不大，而合并成一期后切线正好落在 0.62，档内差 0.04 就决定了进不进刊。
- **对比**：
  - 2601.17438 UniGRec（01-26，F，0.60）：同为改进 SID 的方法论文，数据集没点名，没有数字，有代码，高 0.02。
  - 2601.19711 DIGER（01-27，F，0.63，SIGIR 2026）：「multiple public datasets」、没有数字，有代码和会议，高 0.05。
  - 2602.04460 DOS（02-04，F，0.66）：同为改进 SID 量化，美团部署、线上 A/B 没有数字，高 0.08。
- **S13**：不命中。本篇主要贡献是方法，不是评测或分析。
- **建议**：
  1. 不改规则。分档没有错；要让本篇进刊，需要的是档内按证据排序，这和 P1（用次级信号打破平局）同属一类问题，P1 已因为回顾批次的 comment 带录用信息而暂不做。把「10 个以上数据集加具体数字加代码」写成加分项，在 77 个池子里会抬高大量离线方法论文，会挤掉方向名额以外的工业论文，读者更看重后者。
  2. 入库层面救不回，日常运行里要靠读者 boost（boost 按钮在「其他相关」里也有）。

### 2602.03692 Bringing Reasoning to Generative Recommendation Through the Lens of Cascaded Ranking（批次 2026-02-03）——本批第 1（单独 0.64），合并后第 9，按规则打分正确：WWW 2026、代码、3 个骨干模型和 4 个数据集，还有一个诊断性的发现，但没有一个数字

- **标签**：F，score 0.64，`star_candidate` false。cats 只有 cs.IR；comment「Accepted by WWW2026」；代码 `github.com/Linxyhaha/CARE`；`affiliation` 为空。summary_zh「发现生成式推荐中 token 级偏差随生成逐步放大，并借鉴级联排序引入推理以缓解」，写对了发现。
- **排名**：本批打了标签 32 篇，相关 30 篇，14 个不同分数，切线 0.52。本篇第 1，第 2 名 A-RAG（0.63）。F 方向 7 篇，第二高 0.56。合并成一期（02-02 至 02-04）后相关 100 篇，本篇第 9（0.64 有 4 篇，本篇排最后），在前 20 里。
- **诊断**：
  - 摘要能计分的：一个诊断性的发现（「we show that current GR models suffer from a critical bias amplification issue, where token-level bias escalates as token generation progresses」），并和多阶段流水线对比给出原因；方法（CARE：渐进的历史编码和以 query 为锚的并行推理）；评测（「We instantiate CARE on three GR backbones. Empirical results on four datasets」）；代码和数据；WWW 2026。
  - 缺的：没有一个数字（偏差放大多少、提升多少都没写），数据集和骨干模型没点名，没有工业数据和线上验证。
  - 对照评分表：方法论文，0.55–0.69 档。权重项里「findings that change common beliefs」「complete, reusable method」「strong venue acceptance」三项都有一些，0.64 在档的上部。**是规则的正确执行**。
- **对比**：
  - 2602.00682 RecGOAT、2602.00943 Dynamic Prior Thompson Sampling（02-02，F，0.64）：同分，都是方法论文。
  - 2605.25330 SID 分词器评测（05-25，F，0.64，CIKM）：同为生成式推荐里指出一个系统性问题的论文，有数字和代码，同分。
- **S13**：不命中。主要贡献是方法，发现只是动机；也没有数字。
- **建议**：不改。

### 2602.03992 Nemotron ColEmbed V2: Top-Performing Late Interaction Embedding Models for Visual Document Retrieval（批次 2026-02-04）——打分正确

- **标签**：search-rec B（检索模型），score 0.76，`star_candidate` true，star_why「开源模型登顶 ViDoRe V3，附完整训练配方」；另有 vlm D 0.52。cats 只有 cs.IR；comment「Proceedings of the 1st Late Interaction Workshop (LIR) @ ECIR 2026」；`code` 为空；`affiliation` 为「NVIDIA」。summary_zh 写了三个规模和榜单第一。
- **排名**：search-rec 相关 17 篇，第 1，本批唯一的 `star_candidate`；合并成一期（02-02 至 02-04）后相关 100 篇，仍是第 1，也是那一期唯一的 `star_candidate`。vlm 一侧 0.52，在 8 篇同分里因池子顺序排最后，单批正好是第 20 名。
- **摘要写了哪几项**：三个发布的模型和骨干（「We release three variants - with 3B, 4B, and 8B parameters」）；具体名次和分数（「ranks first on the ViDoRe V3 leaderboard as of February 03, 2026, achieving an average NDCG@10 of 63.42」）；训练配方（「cluster-based sampling, hard-negative mining, bidirectional attention, late interaction, and model merging」）。对上 0.85 档的「a released embedding / reranking model … that becomes the new reference」的一半，0.76 合理。

### 2602.04634 WideSeek-R1: Exploring Width Scaling for Broad Information Seeking via Multi-Agent Reinforcement Learning（批次 2026-02-04）——单批第 5（A 方向唯一一篇），合并后排第 20，是最后一个名额：0.62 是规则的正确执行，摘要有「4B 追平 671B」和一个数字，但只有一个榜单、没写代码；llm 一侧 0.64，是本批 llm 第 7

- **标签**：search-rec A，score 0.62；llm G（Agent），score 0.64；两边 `star_candidate` 都是 false。cats 为 cs.AI（主）、cs.LG、cs.MA，没有 cs.IR；comment 只有项目主页「https://wideseek-r1.github.io/」；`code` 为空；`affiliation` 为空。summary_zh「训练主智能体加子智能体框架，并行完成广泛信息搜集任务」，没写 4B 对 671B 和 40.0%。
- **排名**：
  - search-rec 单批：打了标签 20 篇，相关 17 篇，10 个不同分数，切线 0.45（全部入选）。本篇和 Modular Expert Merging 同为 0.62，并列第 5；它是本批唯一的 A 方向论文，也会拿到方向名额。
  - 日常运行（02-02 至 02-04 合成一期）：相关 100 篇。12 个按分补的名额正好装下 8 篇 0.62，本篇在池子顺序上是 0.62 的最后一篇，排第 20。所有 0.62 都入选，所以不是靠同分顺序进的；但前面任何一篇论文的分数再高一点（例如 ReSID 到 0.62），它就会掉出去。
  - llm（每天出刊，按单批）：相关 112 篇，本篇第 7，G 方向第一，在前 15 里。
- **诊断**：
  - 摘要能计分的：一个新的方向（「width scaling with multi-agent systems to address broad information seeking」）；方法（lead agent 加并行 subagent，用 MARL 联合训练）；训练数据（「a curated dataset of 20k broad information-seeking tasks」）；一个数字和一个强对照（「WideSeek-R1-4B achieves an item F1 score of 40.0% on the WideSearch benchmark, which is comparable to the performance of single-agent DeepSeek-R1-671B」）；随 subagent 数增加的缩放趋势。
  - 缺的：只有 WideSearch 一个榜单；没写代码（只有项目主页）；对照只有一个模型；没有会议。
  - 对照评分表：0.55–0.69 档。A 方向过 0.70 的 6 篇靠的是真实日志、具名产品、完整开源流程或推翻通行做法的结论（见 Agentic-R 一节），本篇是单一榜单上的方法论文，**是规则的正确执行**。和 search-rec 的核心问题（检索、排序本身）距离也偏远：研究对象是多 agent 的组织方式，检索只是工具调用。
- **对比**：2602.02636 WideSeek: Advancing Wide Research via Multi-Agent Scaling（02-02，A，0.62；llm G 0.60）：同一个题目（Wide Research、多 agent 缩放、端到端 RL），还自建了基准，没有数字，同分。两篇在合并后的那一期里都入选。
- **建议**：不改。

### 2602.06563 TokenMixer-Large: Scaling Up Large Ranking Models in Industrial Recommenders（批次 2026-02-06）——打分正确

- **标签**：F（推荐系统），score 0.80，`star_candidate` true，star_why「150亿参数排序模型，字节多场景在线收益」。cats 只有 cs.IR；comment 为空；没有代码；`affiliation` 为「ByteDance」。规则版本：新规则（search-rec v7，打分部分和旧规则相同）。
- **排名**：打了标签 18 篇，相关 16 篇，本篇第 1，也是本批唯一的 `star_candidate`；相关篇数少于 `issue_cap` 20，全部入选。第 2 名只有 0.62。热度快照里没有它。
- **诊断**：摘要把 search-rec 评分表要的几样都写出来了：规模（「scales its parameters to 7-billion and 15-billion on online traffic and offline experiments」）、具名平台的生产部署（「Currently deployed in multiple scenarios at ByteDance」）、四个场景的线上数字。和 0.85 档「A production system at a major platform with online A/B results and enough detail to reproduce」相比，缺的是复现细节和代码，0.80 合理。它和同为工业推荐的 LLaTTE（0.72）的差别正是参数量和多场景数字，见 LLaTTE 一节。

### 2602.07298 Principled Synthetic Data Enables the First Scaling Laws for LLMs in Recommendation（批次 2026-02-09）——单批第 10（5 篇 0.62 里排第 4），按规则打分正确：没有平台、模型规模、数据集名和代码，只有一个 +130% 的数字；日常运行合成一期后排第 24，被折叠

- **标签**：search-rec F（推荐系统），score 0.62，`star_candidate` false；另有 llm B 0.47。cats 为 cs.IR（主）、cs.AI；comment「update according to icml reviewers feedback」，说明投过 ICML，没有写录用；`code` 为空；`affiliation` 为空。summary_zh「用分层合成数据持续预训练 LLM，首次在推荐领域观察到稳健的幂律缩放。」，漏了 +130% 这个数字。
- **规则版本**：search-rec v7（#195，2026-12-01 09:12 UTC 合并，在 #82、#160 之后）。search-rec 的 scope 从 #42 起没有改过打分部分。
- **排名**：2026-02-09 是周一批次，池子 1,043 篇；search-rec 标签 61 篇，相关 52 篇，17 个不同分数。各方向最高分：C 0.80（2 篇）、F 0.66（21 篇）、A 0.62（5 篇）、B 0.62（4 篇）、H 0.58（6 篇）、D 0.52、E 0.52、G 0.50。本篇按分数第 9（0.62 有 5 篇：GISA、Reasoning-Augmented Representations、Illusory Completion、W&D、本篇，本篇排第 4），方向名额插进来后在出刊列表里排第 10，入选。
  - 日常运行中 02-09（周一）、02-10、02-11 合成周三那一期：相关 115 篇，前 20 按分数补到 0.64，本篇排第 24，被折叠（0.62 共 6 篇）。F 方向在这一期有 47 篇。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它。
- **诊断**：
  - 摘要能计分的：一个「首次」的说法（「we empirically demonstrate, for the first time, robust power-law scaling for an LLM that is continually pre-trained on our high-quality, recommendation-specific data」）；一个数字（「+130% on recall@100 for SasRec」，合成数据训练的模型对真实数据训练的模型）；一个和通行做法相反的结论（问题出在原始交互数据的噪声，不在模型）。
  - 缺的：LLM 的规模、数据集名、和哪些基线比、代码，都没写；缩放规律只用困惑度衡量（「consistent and predictable perplexity reduction」），没有推荐指标随规模变化的结果；没有工业数据或线上验证。0.70–0.84 档要「online A/B or real-log validation at scale」或「a rigorous study that contradicts a common practice, with code or models released」，本篇两条都不满足。0.62 在 0.55–0.69 档的中段，**是规则的正确执行**。
  - 读者看重它，我推测是因为它给「推荐里的 LLM 为什么没有缩放规律」给了一个可检验的解释和一条数据路线；这要读全文判断，摘要证据只够这个分。
- **对比**（77 个现行规则池子里摘要讲自己测出缩放规律的 search-rec 论文）：
  - 学术论文都在 0.60–0.62：2603.04816 Scaling Laws for Cross-Encoder Reranking（03-05，C，0.62）、2602.05062 Scaling Laws for Embedding Dimension in Information Retrieval（02-05，B，0.60）、2602.23671 FuXi-Linear（02-27，F，0.60）。本篇和它们同分。
  - 工业论文高出一截：Kunlun（Meta Ads，0.68）、LLaTTE（Meta，0.72）。差在生产数据和部署。
- **S12 能不能命中**：不能。S12 要「在具名大平台的生产数据上测出推荐模型的幂律缩放」，本篇用的是合成数据，没有平台。这是 S12 有意排除的一类。
- **建议**：不改规则。本篇在单批出刊时入选，主会话可以按 ⭐ 标准判断；日常运行合成一期时它在第 24，要靠读者 boost。

### 2602.07309 Semantic Search At LinkedIn（批次 2026-02-09）——打分正确

- **标签**：search-rec C（排序与相关性），score 0.80，`star_candidate` true，star_why「LinkedIn 生产 LLM 排序，吞吐提升 75 倍」；另有 ai-infra B 0.55。cats 为 cs.IR（主）、cs.AI、cs.LG；comment 为空；没有代码；`affiliation` 为「LinkedIn」。summary_zh 写了 75 倍。
- **排名**：本批第 1（单独 0.80），本批唯一的 `star_candidate`；第 2 名 0.66（MDL、MSN）。和 02-10、02-11 合成一期后仍是第 1，`star hints` 多出 02-10 的 SARM（0.77）。
- **摘要写了哪几项**：具名平台和两个具名产品（「LinkedIn's LLM-based semantic search framework for AI Job Search and AI People Search」）；系统数字（「boosts ranking throughput by over 75x under a fixed latency constraint while preserving near-teacher-level NDCG」）；完整做法（LLM 相关性裁判、向量召回、多教师蒸馏的小模型、剪枝和上下文压缩）。线上效果没有数字（「delivering significant gains in quality and user engagement」），没有参数量、用户规模、代码和会议。
- **对原因 1**：又一篇线上效果没有数字、靠具名平台和系统数字过 0.75 的工业论文（同类：GenPage、TokenMinds）。

### 2602.07520 MDL: A Unified Multi-Distribution Learner in Large-scale Industrial Recommendation through Tokenization（批次 2026-02-09）——本批第 2（2 篇 0.66 里排前），分数偏低但没有改变入选：具名平台、一个月线上 A/B 的两个数字、全量部署、数亿日活都写了，按评分表字面在 0.70–0.84 档；我推测线上数字太小（+0.0626%）让 agent 把它看成增量工作

- **标签**：search-rec F（推荐系统），score 0.66，`star_candidate` false。cats 为 cs.IR（主）、cs.AI、cs.LG；comment「9 pages, 4 figures」；没有代码；`affiliation` 为「字节跳动抖音」。summary_zh「把场景和任务信息作为特殊token，在抖音搜索等工业数据上统一多场景多任务推荐。」，没写线上 A/B、全量部署和用户规模。
- **规则版本**：search-rec v7（#195）。
- **排名**：本批相关 52 篇，0.66 有 2 篇（本篇在池子第 585 位，MSN 第 929 位），本篇第 2，也是 F 方向第一，靠方向名额也必然入选。日常运行合成周三那一期后按分数第 10，在前 20 里。
- **热度**：历史批次，没有热度数据。
- **诊断**：
  - 摘要能计分的：具名平台的线上 A/B 和数字（「Online A/B testing on Douyin Search platform over one month yields +0.0626\% improvement in LT30 and -0.3267\% reduction in change query rate」）；全量部署和用户规模（「MDL has been fully deployed in production, serving hundreds of millions of users daily」）；离线对比（「significantly outperforms state-of-the-art MSL and MTL baselines」，没有数字）。
  - 缺的：参数量、代码、会议；离线结果没有数字。
  - 对照评分表：0.70–0.84 档的第一种 Typical paper 是「A core retrieval / ranking / recommendation method with online A/B or real-log validation at scale」，本篇按字面满足。末尾的「with code or models released」在 search-rec 实际没有被执行过（见本节开头），不能用来解释 0.66。
  - 我推测 agent 看了线上数字的大小：LT30 +0.0626% 的绝对值很小。依据是 COTTI（离线 AUC 只高 0.0004）也是具名平台加线上数字却停在 0.55；反例是 RECAP 的「0.139% improvement」拿到 0.70。这一点无法从数据确认。
  - 方向：线上实验在抖音搜索，摘要开头写的是「Industrial recommender systems」，打成 F 说得通；打成 C 对本期入选没有影响（C 方向已有 LinkedIn 的 0.80）。
- **对比**：
  - 2602.08530 PIT（同批，F，0.60，`affiliation` 为空）：「In a large-scale deployment at Kuaishou, an online A/B test yielded a substantial 0.402% uplift in App Stay Time」，具名平台加线上数字，0.60。
  - 2603.03988 SORT（AliExpress，0.74）、2605.17994 Multi-Value（淘宝，0.74）：同为具名平台加线上数字，高 0.08。
  - 2607.15730 RECAP（快手，0.70，RecSys 2026）：线上数字同样很小（0.139%），有会议，高 0.04。
- **建议**：不改规则（理由见建议表的 S14 一行）。本篇在单批和合成一期里都入选。按 ⭐ 标准，前提（核心推荐 / 搜索排序问题）和「industrial or real-scale validation」满足，第二条要看全文是否给出可复现的做法；主会话可以选它。

### 2602.07526 MSN: A Memory-based Sparse Activation Scaling Framework for Large-scale Industrial Recommendation（批次 2026-02-09）——本批第 3（2 篇 0.66 里排后），按规则打分正确：抖音搜索部署、KDD 2026，但线上没有数字、没有参数量和代码；和 Kunlun、DeGRe 同属「有部署没数字」的 0.66–0.68

- **标签**：search-rec F（推荐系统），score 0.66，`star_candidate` false。cats 只有 cs.IR；comment「9 pages. Updated to the KDD 2026 camera-ready version; publication metadata corrected」（回顾入库拿到的是最新版本，当天的 v1 不一定有录用信息）；没有代码。`affiliation` 为空，但摘要写了「deployed in the Douyin Search Ranking System」，按 `classify.md` 的例子（「"online experiments at AliExpress" → "AliExpress"」）应该填抖音。summary_zh「用基于记忆的稀疏激活降低推荐模型缩放的访存开销并增强个性化。」，没写部署、线上实验和 KDD。
- **规则版本**：search-rec v7（#195）。
- **排名**：本批第 3（0.66 两篇里因池子顺序排在 MDL 后面）；F 方向的方向名额已经给了 MDL，本篇靠分数入选。日常运行合成周三那一期后按分数第 11，在前 20 里。
- **热度**：历史批次，没有热度数据。
- **诊断**：
  - 摘要能计分的：具名平台的部署和线上 A/B（「successfully deployed in the Douyin Search Ranking System, achieving significant gains over deployed state-of-the-art models in both offline evaluation metrics and large-scale online A/B test」）；可复用的部件（PKM 记忆、Sparse-Gather 算子）；comment 里的 KDD 2026（权重项「strong venue acceptance in comment」）。
  - 缺的：线上和离线都没有数字；没有参数量、记忆容量；没有代码。按「evidence that is not stated … counts as absent」，「large-scale online A/B test」只有定性说法，够不上 0.70 档的「validation at scale」证据。0.66 **是规则的正确执行**。
  - `affiliation` 为空、summary_zh 漏掉部署，和 Kunlun 一节记下的现象一样（跨池统计见原因 1 的 Search & Rec 一条）。
  - 标题和摘要讲的是「scaling framework」，但没有测缩放规律，S12 不适用。
- **对比**：
  - 2602.10016 Kunlun（02-10，F，0.68）：Meta Ads 部署、没有线上数字，有 MFU 数字，0.68。
  - 2605.25749 DeGRe（05-25，C，0.68）：KDD 2026 ADS Oral 加最佳论文提名，淘宝部署，线上没有数字，0.68。
  - 2606.16838 OneRank（06-15，0.66，「KDD 2026 Accepted」）：同样有会议和线上字样、没有数字，0.66。
  - 三篇加本篇都在 0.66–0.68，说明「具名平台部署 + 会议、没有数字」在 search-rec 稳定落在这一段。
- **建议**：不改规则。本篇在单批和合成一期里都入选，主会话可以按 ⭐ 标准判断。

### 2602.07987 Learning to Alleviate Familiarity Bias in Video Recommendation（批次 2026-02-09）——低于切线（第 44，10 篇 0.50 里排最后）：打低了，摘要写了 YouTube 上线、线上 A/B 和 WWW 2026，按同类论文应在 0.62–0.68；`affiliation` 没填，部署没有被当作证据

- **标签**：search-rec F（推荐系统），score 0.50，`star_candidate` false。cats 为 cs.IR（主）、cs.LG；comment「Accepted to the Companion Proceedings of the ACM Web Conference 2026 (WWW '26)」；没有代码。`affiliation` 为空，但摘要最后一句是「LAFB has already been launched in the post-ranking stage of YouTube's recommendation system」，按 `classify.md` 应该填 YouTube。summary_zh「LAFB 在后排序阶段估计个性化去偏因子，缓解推荐结果中熟悉内容占优。」，没写 YouTube、线上 A/B 和上线。
- **规则版本**：search-rec v7（#195）。
- **排名**：本批相关 52 篇，0.50 有 10 篇，本篇在池子第 876 位，排在 10 篇的最后，按分数第 44。前 20 的切线：按分数补到 0.58，方向名额补进 D 0.52、E 0.52、G 0.50 各一篇。要进前 20 至少要 0.58。日常运行合成周三那一期后第 93 / 115，切线约 0.64。
- **热度**：历史批次，没有热度数据。
- **诊断**：
  - 摘要能计分的：具名的全球性平台上线（「launched in the post-ranking stage of YouTube's recommendation system」）；线上 A/B 和对照（「large-scale offline evaluations and online A/B testing in a real-world recommendation system, under a unified serving stack that also compares LAFB with deployable popularity-oriented remedies」）；结果的方向（新内容观看份额、新创作者曝光、多样性上升，总观看时长和短期满意度持平）；comment 里的 WWW 2026。
  - 缺的：线上结果没有数字；没有代码；方法本身轻（后排序阶段的去偏系数），论文是 Companion（短文 / 工业轨道），不是主会。
  - 对照评分表：0.45–0.54 档是「Small or dated datasets only, weak baselines」，本篇不符合这一档的任何一项。按「有部署、没有数字」的同类论文，合理的位置是 0.62–0.68（见对比）。0.50 **打低了**。
  - 原因：本篇所在的子批次（池子第 832–895 篇）20 个标签 9 个不同分数，0.50 占 6 个（30%），不是整批同分，P7 不会命中。同一子批次的 HyperBandit+（多臂老虎机冷启动，没有部署）也是 0.50，本篇和它同分。我推测 agent 没有把最后一句的 YouTube 上线读成本文的部署：`affiliation` 为空、summary_zh 也没写，和 Kunlun（「deployed in major Meta Ads models」，`affiliation` 为空，0.68）、COTTI（飞猪，`affiliation` 为空，0.55）是同一现象，本篇是其中分数最低的一例。
- **对比**：
  - 2606.25147 TokenMinds（06-24，F，0.78，`affiliation`「YouTube」）：YouTube 线上 A/B，线上效果也没有数字，只有算力节省的数字，0.78。
  - 2607.23749 Breaking the Loop（07-27，0.66，`affiliation`「YouTube Music」）：在 YouTube Music 上比较几种去偏和探索干预的线上效果，0.66。
  - 2602.10016 Kunlun（0.68）：具名平台部署，线上没有数字。
- **S12、S13**：都不适用（不是缩放规律，也不是评测类论文）。
- **建议**：
  1. 用规则救回它代价太大。要让「具名平台部署或线上 A/B」本身保底到 0.66，按关键词粗估 77 个池子要改 100 篇以上的分数，32 篇从折叠变成入选，02-09 一批就多进 6 篇、挤掉本清单里的 2602.07298（见建议表的 S14 一行）。我不建议加这样的保底。
  2. 更直接的问题是 agent 漏读了部署这句。可以把 P8 扩成「summary_zh 写结论和关键数字；摘要写了部署或线上实验的平台时写出平台名」，同时提醒 `affiliation` 按已有规则填。这不保证分数会变，跨池统计只说明两者相关（见原因 1 的 Search & Rec 一条）。
  3. 入库层面本篇靠读者 boost 和回顾刊的 `--must`。

### 2602.08612 OneLive: Dynamically Unified Generative Framework for Live-Streaming Recommendation（批次 2026-02-09）——低于切线：按分数第 19，被方向名额挤出前 20；摘要没有一个实验结果、没写平台，comment 是「Work in progress」，0.56 合乎规则

- **标签**：search-rec F（推荐系统），score 0.56，`star_candidate` false。cats 只有 cs.IR；comment「Work in progress」；没有代码；`affiliation` 为空（摘要确实没有写平台，填空是对的）。summary_zh「把生成式推荐的统一架构迁移到直播场景，应对其实时交互复杂性」，和摘要一致。
- **规则版本**：search-rec v7（#195）。
- **排名**：本批 0.56 有 2 篇，本篇池子顺序在后，按分数第 19。select.py 先给每个方向取最高一篇（本批 8 个方向，C、F、A、B、H 的第一名本来就在前 17，D 0.52、E 0.52、G 0.50 靠方向名额进来），再按分数补满 20 个，补到 0.58 为止，两篇 0.56 都在外面。没有方向名额时本篇是第 19，会入选。日常运行合成周三那一期后第 47 / 115。
- **热度**：历史批次，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个面向直播场景的完整生成式框架，四个部件（动态 tokenizer、时间感知门控注意力、带 Sequential MTP 和 QK Norm 的 decoder-only 架构、多目标对齐）。
  - 缺的：没有一句实验结果，没有数据集、基线、数字、线上实验、平台、代码。摘要在方法列表处结束。按评分表，0.55–0.69 档要「A complete method on standard public benchmarks … with strong baselines」，本篇连这一档的证据也没写；0.56 已经给足，**是规则的正确执行**。
  - 读者看重它，我推测是因为它属于快手的 One 系列生成式推荐（OneRec 一线），名字能让熟悉这个领域的人认出出处；摘要没写快手，作者不在打标签的输入里（原因 5）。
- **对比**（77 个池子里标题以 One 开头的 search-rec 论文）：
  - 2601.21770 OneMall（01-29，0.68，`affiliation`「快手」，comment 同为「Work in progress」）：摘要写了快手和数字，高 0.12。
  - 2603.02999 OneRanker（03-03，0.70，`affiliation`「Tencent」，有数字）。
  - 2606.06260 OneReason Technical Report（06-04，0.62，「Work in progress」，没有数字）。
  - 差距和「有没有写平台和数字」一致，不是系列名在起作用。
- **建议**：不改规则。方向名额把它挤出前 20 是出刊机制（「另外几个现象」第一条），放开配额的代价那里已经估过。入库层面靠读者 boost 和 `--must`。

### 2602.10016 Kunlun: Establishing Scaling Laws for Massive-Scale Recommendation Systems through Unified Architecture Design（批次 2026-02-10）——第 4（单独 0.68），按规则打分基本正确：Meta Ads 部署、B200 上的 MFU 和缩放效率都写了，但没有线上数字、参数量和代码；S12 要求线上指标，按字面命中不了它

- **标签**：F（推荐系统），score 0.68，`star_candidate` false。cats 为 cs.IR（主）、cs.AI；comment 只有「10 pages, 4 figures」，没有录用信息（回顾入库拿到的是最新版本）；没有代码。`affiliation` 为空，但摘要写了「Kunlun is now deployed in major Meta Ads models」，按 `classify.md`「only if an institution/company is stated in the abstract」应该填 Meta。summary_zh「通过提升MFU与资源分配效率，使推荐模型呈现可预测的幂律缩放」，没写 Meta 部署，也没写 17% → 37% 的 MFU。没有其他主题的标签（见诊断最后一条）。
- **规则版本**：新规则（search-rec v7，#150 入库，在 #82 之后）。search-rec 的打分部分和旧规则相同。
- **排名**：打了 search-rec 标签 35 篇，相关 34 篇，本篇第 4，0.68 只有它一篇；本批 18 个不同分数。`issue_cap` 20，切线 0.50。各方向最高分：C 0.77（3 篇）、F 0.71（11 篇）、D 0.64、G 0.64、H 0.62、B 0.61（8 篇）、E 0.52、A 0.50。F 方向第一是 SMES（0.71），本篇是 F 的第二，靠分数进前 20，不靠方向名额。本批唯一的 `star_candidate` 是 SARM（0.77）。
  - 日常运行中 2026-02-10（周二）和 2026-02-11（周三）会合成一期。合并后相关 68 篇，本篇第 7，仍在前 20。
- **热度**：历史批次，`src` 只有 `arxiv`，热度快照里没有它，排序只按分。
- **诊断**：
  - 摘要能计分的：具名大平台的生产部署（「deployed in major Meta Ads models」）；具体的系统数字（「increase MFU from 17% to 37% on NVIDIA B200 GPUs」）；对最强方法的相对结果（「double scaling efficiency over state-of-the-art methods」）；标题和正文都以缩放规律为目标（「Establishing Scaling Laws」「predictable power-law scaling」）。
  - 缺的：线上指标只有「delivering significant production impact」，没有数字，也没有 A/B 字样；没有参数量、数据量；没有代码。按「evidence that is not stated (scale, baselines, release) counts as absent」，它落在 0.70–0.84 档「online A/B or real-log validation at scale」之外，0.68 合乎规则。
  - 和 LLaTTE 是同一类论文：同为 Meta、同以缩放规律为卖点、同样没写模型规模。差别是 LLaTTE 写了「4.3% conversion uplift on Facebook Feed and Reels」，拿到 0.72；本篇只写「significant production impact」，0.68。差 0.04 可以归到线上数字这一项。
  - `affiliation` 为空、summary_zh 漏掉部署这两点说明打标签的 agent 没有把最后一句的 Meta 部署当成主要证据。我推测这句只被当作一般性的「已部署」，依据是同批同样写了部署、但写了平台名和数字的 SMES（快手）、HeMix（AMAP）都填了 `affiliation`，分数在 0.71–0.73。
  - MFU、B200 和训练效率属于 AI Infra 的「training systems … memory optimisation」，本篇没有 ai-infra 标签（原因 7）。它的主要贡献是推荐模型架构，不打 ai-infra 也说得通，这里只记录。
- **对比**：
  - 2602.09401 SARM（同批，C，0.77，`star_candidate`，star_why「4 亿日活全量部署，A/B 稳定提升」）：「large-scale A/B tests show consistent improvements over production baselines. SARM is fully deployed and serves over 400 million users daily」。没有平台名、没有线上数字、没有参数量，只多了用户规模，高出本篇 0.09。
  - 2602.09387 HeMix（同批，C，0.73）：写了参数量（「scales smoothly from ~100M to ~1500M parameters」）、具名平台和三个线上数字（「+0.88% GMV, +2.74% PV_CTR and +0.84% UV_CVR」），证据比 SARM 全，分数反而低 0.04。
  - 2602.09386 SMES（同批，F，0.71）：「deployed in Kuaishou … supporting over 400 million daily active users」「GAUC gain of 0.29% and a 0.31% uplift in user watch time」，用户规模和 SARM 一样，多了平台名和数字，低 0.06。
  - SARM、HeMix、SMES 在池子里是第 444、446、447 篇，同在第 6 个子批次，由同一个 agent 打分。三篇里证据最少的拿了最高分，所以 search-rec 的 0.75 线在工业论文之间不由某一项证据决定（见「对汇总的影响」）。
- **S12 能不能命中**：S12 的条件是「在具名大平台的生产数据上测出推荐模型的幂律缩放，并给出部署后的线上指标」。本篇满足前两条（Meta Ads、建立缩放规律），线上指标只有「significant production impact」，按字面不命中。
- **建议**：
  1. （可选，修订 S12）把最后一个条件改成「并给出线上指标，或写明已部署在具名平台的主力模型里」。
     - 误伤检查（48 个现行规则池子，即全部池子去掉 v1 的 11-23 至 11-25）：search-rec 相关论文里摘要同时含「scaling law / power-law」和部署 / 线上字样的 10 篇。原 S12 命中 LLaTTE、TokenMixer-Large、EST 三篇（TokenMixer-Large 已是 0.80，实际改分的是 2 篇）；修订后只多出本篇。其余 6 篇不命中：PROMISE（平台没具名、是测试时缩放）、UG-Separation、MBGR、SOLARIS、RankUp、Versioned Late Materialization 都只引用缩放规律（如 RankUp「The scaling laws for recommender systems have been increasingly validated」），没有自己测。新增的 11 个池子里只有本篇同时含这两类字样。
     - 效果：本篇从 0.68 升到 0.75–0.80，从本批第 4 升到第 1 或第 2，成为第二个 `star_candidate`；入选名单不变。
  2. 不改分数也可以：本篇在前 20 里，⭐ 标准的前提（核心推荐问题）和「industrial or real-scale validation」都满足，主会话读全文后可以直接选。

### 2602.11518 KuaiSearch: An E-Commerce Search Dataset with Authentic Queries and Product Texts for Recall, Ranking, and Relevance（批次 2026-02-12）——第 6（2 篇 0.63 里排后），按规则打分正确：真实用户数据、覆盖三个环节、有代码，但摘要没有一个规模数字，0.85 档的「成为新参照的基准」入库时判断不了

- **标签**：search-rec H（评测 / Benchmark），score 0.63，`star_candidate` false。cats 只有 cs.IR；comment 为空；`code` 为 github 链接；`affiliation` 为「快手」。summary_zh「发布含真实用户查询和未匿名商品文本的电商搜索数据集，覆盖召回、排序和相关性三个环节」，和摘要一致。
- **规则版本**：search-rec v7（#196）。
- **排名**：打了标签 28 篇，相关 24 篇，14 个不同分数，切线 0.48。本篇第 6（0.63 有两篇，另一篇是 C 方向的 Query-focused and Memory-aware Reranker，池子顺序在前）。各方向最高分：F 0.71（10 篇）、H 0.68（5 篇，DRACO）、C 0.63、G 0.62、A 0.58、D 0.58、B 0.56、E 0.49。本批没有 `star_candidate`。日常运行中 02-12（周四）和 02-13 合成周日那一期：相关 43 篇，本篇第 7，切线 0.55，入选；那一期唯一的 `star_candidate` 是 Feed SR。
- **热度**：历史批次，没有热度数据。
- **诊断**：
  - 摘要能计分的：真实平台数据（「a large-scale dataset built from real user search interactions on the Kuaishou platform」）；和已有数据集的区别（真实查询、未匿名的商品文本、保留冷启动用户和长尾商品、覆盖召回 / 排序 / 相关性三个环节）；基准实验和代码。
  - 缺的：没有一个规模数字（查询、用户、商品各多少都没写），基准实验没有结果（「Results demonstrate the value of KuaiSearch」）；没有会议。
  - 对照评分表：0.85 档有「a released … benchmark that becomes the new reference」，但「会成为新参照」入库时判断不了；0.70–0.84 档没有专门给数据集的一句。按「evidence that is not stated (scale …) counts as absent」，「large-scale」没有数字，0.63 **是规则的正确执行**。
- **对比**（77 个池子里标题带 dataset 的 search-rec 论文 29 篇，中位数 0.50）：
  - 2602.04567 VK-LSVD（02-04，F，0.74，WWW 2026）：「over 40 billion interactions from 10 million users and almost 20 million videos」，数据集已发布，用作 VK RecSys Challenge 2025。规模数字、会议和使用情况都写了，是这一类最高的。
  - 2607.24862 KuaiLive-M3（07-27，F，0.60，`affiliation`「快手」）：同为快手的真实数据集，写了用户数和交互数，没写代码，0.60。
  - 2602.11685 DRACO（同批，H，0.68）：来自 Perplexity 真实使用记录的 deep research 基准，已发布，高 0.05。
- **S13**：不适用。本篇是数据集，不是用数字说明通行评测方式有误的研究。
- **建议**：不改规则。本篇在单批和合成一期里都入选。按 ⭐ 标准，前提（核心搜索问题）满足，「real-scale validation」和「open-source」两条看全文的规模和发布情况，主会话可以选它。

### 2602.12354 An Industrial-Scale Sequential Recommender for LinkedIn Feed Ranking（批次 2026-02-13）——打分正确

- **标签**：search-rec F，score 0.82，`star_candidate` true，star_why「替换主排序器，12亿成员线上运行三个月」。cats 只有 cs.IR；comment 为空；没有代码；`affiliation` 为「LinkedIn」。summary_zh 写了 12 亿成员和三个月，没写两个线上数字。
- **排名**：打了标签 21 篇，相关 19 篇，全部入选；本篇第 1（单独 0.82），唯一的 `star_candidate`，第 2 名 0.62。和 02-12 合成周日那一期后（相关 43 篇）仍是第 1，也是那一期唯一的 `star_candidate`。
- **摘要写了哪几项**：具名平台和规模（「deployment at a scale of 1.2 billion members」「serving the majority of LinkedIn's Feed traffic for over three months」）；线上 A/B 数字（「+2.10% time spent, +3.52% like, comments, or reshares」）；替换的对象（DCNv2 排序器）和部署经验（为什么没选其他序列模型和 LLM 排序）。没有参数量、代码和会议。是 0.85 档「A production system at a major platform with online A/B results」的写法，差复现细节。

### 2602.16986 Bending the Scaling Law Curve in Large-Scale Recommendation Systems（批次 2026-02-19）——打分正确；平台没具名，S12 按字面不命中，不影响

- **标签**：search-rec F，score 0.82，`star_candidate` true，star_why「十亿用户全量部署，训练快5倍推理快21倍」；另有 ai-infra B 0.58。cats 为 cs.IR（主）、cs.SI；comment 为空；没有代码；`affiliation` 为空（摘要没写公司，填空是对的）。summary_zh 写全了 5 倍、21 倍和 4%–8%。
- **排名**：打了标签 26 篇，相关 22 篇，12 个不同分数，切线 0.50。本篇第 1（单独 0.82），唯一的 `star_candidate`；第 2 名 2602.17654 Mine and Refine（B，0.70）。日常运行中 02-19（周四）和 02-20 合成周日那一期，02-20 没有论文池，无法核对。
- **摘要写了哪几项**：用户规模和全量部署（「fully deployed at scale, serving billions of users daily」）；线上数字（「4% to 8% consumption and engagement improvements」）；缩放效率数字（「over 5x faster training scaling and 21x faster inference scaling」）；模型和系统协同设计。没写平台名、参数量、代码和会议。我推测「HSTU」这个系列名让 agent 认出了出处（Meta 的 HSTU），依据是 star_why 用了「十亿用户」，和 TokenMinds、SARM 一样把用户规模当作主要证据；无法确认。
- **对原因 1 的补充**：本篇 `affiliation` 为空却拿到 0.82，是「`affiliation` 为空时部署不被当作证据」这个现象的反例。区别是摘要里没有平台名可填，部署和数字写在正文主线上。
- **S12**：本篇测的是缩放效率（「bending the curve」），有线上数字，但平台没具名，按 S12 的字面「具名大平台」不命中。已经是 0.82，不影响。

### 2602.21009 HiSAC: Hierarchical Sparse Activation Compression for Ultra-long Sequence Modeling in Recommenders（批次 2026-02-24）——本批第 1（5 篇 0.60 里排前），分数偏低：淘宝「猜你喜欢」部署加 +1.65% CTR 的线上 A/B，按评分表字面在 0.70–0.84 档；`affiliation` 没填、summary_zh 漏掉部署，和 LAFB 是同一现象；入选不受影响

- **标签**：search-rec F（推荐系统），score 0.60，`star_candidate` false。cats 为 cs.IR（主）、cs.CL；comment 为空；没有代码。`affiliation` 为空，但摘要写了「Deployed on Taobao's "Guess What You Like" homepage」，按 `classify.md` 应该填淘宝。summary_zh「用多级语义 ID 与层次结构压缩用户超长行为序列，缓解生产环境的延迟与显存限制。」，没写淘宝、线上 A/B 和 1.65%。
- **规则版本**：search-rec v7（#203）。
- **排名**：打了标签 24 篇，相关 23 篇，9 个不同分数，切线 0.47。本批最高就是 0.60，有 5 篇（本篇、Generative Pseudo-Labeling、PRECTR-V2、From Logs to Language、T-REX），本篇在池子第 69 位，排第 1。本批没有 `star_candidate`，`star hints` 为空。日常运行中 02-23、02-24、02-25 合成周三那一期：相关 72 篇，最高只有 0.66（Revisiting Text Ranking in Deep Research），本篇按分数第 7，入选；这一期也没有 `star_candidate`。
- **热度**：历史批次，没有热度数据。
- **诊断**：
  - 摘要能计分的：具名平台的主力场景部署和线上数字（「Deployed on Taobao's "Guess What You Like" homepage, HiSAC achieves significant compression and cost reduction, with online A/B tests showing a consistent 1.65% CTR uplift」）；对通行做法（兴趣中心汇总长序列）的具体改进（多级语义 ID、层次投票、Soft-Routing Attention）。
  - 缺的：压缩和成本没有数字；没有参数量、序列长度、离线数字、代码和会议。
  - 对照评分表：0.70–0.84 档的「A core retrieval / ranking / recommendation method with online A/B or real-log validation at scale」本篇按字面满足。0.60 是 0.55–0.69 档里「公开榜单上的完整方法」的分数，低于同类。
  - 本篇所在子批次（池子第 64–127 篇）35 个标签 14 个不同分数，P7 不会命中。同一子批次的 Generative Pseudo-Labeling（没有部署、没有数字）也是 0.60。
  - 我推测和 LAFB 是同一原因：agent 没有把部署这句当成本文的工业验证。依据是 `affiliation` 和 summary_zh 都漏掉了淘宝，且跨池统计里 `affiliation` 为空的「具名平台 + 线上数字」论文中位数比填了的低 0.10（见原因 1 的 Search & Rec 一条）。
- **对比**：
  - 2607.15591 RecGPT-V3（07-17，F，0.80，`affiliation`「淘宝」）：同一个「猜你喜欢」场景，四个线上指标和三个系统数字，0.80。
  - 2605.17994 Multi-Value（05-18，0.74，`affiliation`「淘宝」）：淘宝加线上数字，0.74。
  - 2602.08575 RankGR（02-09，F，0.55，`affiliation` 为空）：同为「Guess You Like」，只写了「online gains」，0.55。
  - 2602.17058 A Long-term Value Prediction Framework In Video Ranking（02-19，F，0.68，`affiliation` 为空）：淘宝部署，0.68，说明 `affiliation` 为空也不一定压到 0.60。
- **建议**：不改规则。本篇在单批是第 1，合成一期也在第 7，必然入选；够不上 0.75 不会影响它出现在刊里。按 ⭐ 标准，前提（核心推荐问题）和「industrial validation」满足，第二条要看全文的做法是否完整可复现；本期 `star hints` 为空，按 CLAUDE.md 选了要在 PR 描述里说明。

### 2603.00632 Stop Treating Collisions Equally: Qualification-Aware Semantic ID Learning for Recommendation at Industrial Scale（批次 2026-03-02）——本批第 2（单独 0.67），打低了 0.03 左右：摘要有快手电商 5% 流量的 A/B 和两个线上数字，字面上就是 0.70–0.84 档的「core … method with online A/B」；`affiliation` 没填快手，summary_zh 也漏了 A/B，和 Kunlun 是同一种情况

- **标签**：F（推荐系统），score 0.67，`star_candidate` false。cats 为 cs.IR（主）、cs.LG；comment 为空；没有代码。`affiliation` 为空。summary_zh「区分语义 ID 中有害与无害的碰撞，改进工业规模推荐的语义 ID 学习」，没写快手、没写 A/B 和任何数字。
- **规则版本**：新规则（search-rec v7，#206）。
- **排名**：打了标签 56 篇，相关 47 篇，本篇第 2，0.67 只有它一篇；16 个不同分数。切线 0.56。各方向最高分：F 0.74（11 篇）、D 0.66、B 0.64（8 篇）、G 0.62、H 0.62、A 0.60、E 0.58。F 方向第一是 IDProxy（0.74），本篇是 F 的第二，靠分数进前 20。本批没有 `star_candidate`。
  - 日常运行中 03-02、03-03、03-04 合成周三那一期：相关 89 篇，本篇第 7，在前 20。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：核心推荐问题（语义 ID 的碰撞）；公开数据集上的数字（「improving top-K ranking quality by 5.9% over the best baseline」）；具名平台的线上 A/B 和做法（「In an online A/B test on Kuaishou e-commerce with a 5% traffic split, QuaSID increases ranking GMV-S2 by 2.38% and improves completed orders on cold-start retrieval by up to 6.42%」）；可插拔（「the proposed repulsion loss is plug-and-play and enhances a range of SID learning frameworks」）。
  - 缺的：没有代码、会议、参数量。
  - 对照评分表：0.70–0.84 档的 Typical paper「A core retrieval / ranking / recommendation method with online A/B or real-log validation at scale」，本篇每一项都对得上，还多了公开数据集的对照和流量比例。按字面应该在 0.70 以上，0.67 偏低。
  - `classify.md` 对 `affiliation` 的示例正是这种情况：「"online experiments at AliExpress" → "AliExpress"」。本篇写了「online A/B test on Kuaishou e-commerce」，`affiliation` 却为空，summary_zh 也没提 A/B。我推测打标签的 agent 没有把最后两句的线上实验当成主要证据，依据是同批写了平台名的 IDProxy（小红书）、DoorDash 都填了 `affiliation`、summary_zh 都写了部署，分数在 0.66–0.74；这和 Kunlun（Meta Ads 写在最后一句，`affiliation` 空、summary_zh 漏部署，0.68）是同一种情况。
  - 同一条研究线的另一篇也一样：2604.23522 AdaSID（2026-04-27，F，0.66）写了「In Kuaishou e-commerce, an online A/B test on short-video retrieval covering tens of millions of users achieves … a 0.98% GMV improvement」，`affiliation` 同样为空，summary_zh 只写「并在工业规模验证」。
  - 跨批次的粗略统计（77 个池子，摘要同时有线上 / 部署字样和百分比数字的 search-rec 相关论文 59 篇，正则粗筛，没有逐篇核对）：summary_zh 提到部署或线上的 28 篇，中位数 0.68，≥0.70 的 13 篇；没提的 31 篇，中位数 0.62，≥0.70 的 4 篇。`affiliation` 填了的 25 篇中位数 0.68，没填的 34 篇 0.625。summary_zh 和分数是同一次输出，这只说明两者相关，不能说明哪个是原因；我推测 summary_zh 和 `affiliation` 反映了 agent 读摘要时注意到了什么，漏写的那一批分数也偏低。
- **对比**：
  - 2603.02999 OneRanker（2026-03-03，F，0.70）：具名平台（微信视频号）、全量部署、一个线上数字，没有公开数据集，`affiliation` 填了 Tencent，高 0.03。
  - 2605.21832 FLUID（2026-05-21，F，0.74）：同为把 item ID 换成语义编码，「over one billion」用户、三个线上数字，没写平台名，`affiliation` 为空，0.74。所以 `affiliation` 为空不必然压分。
  - 2604.23522 AdaSID（2026-04-27，F，0.66）：见上。
- **建议**：
  1. 不加新的分数规则。本篇的证据在现行评分表里已经够 0.70，问题在执行。
  2. （可选，并入 P8）`classify.md` 的 P8 在「summary_zh 写结论和关键数字」之外加一句「摘要写了平台名的，`affiliation` 填平台所属公司」。不改分数规则，不需要误伤检查。本篇和 AdaSID、Kunlun 三例都是平台名写在摘要后半段、`affiliation` 为空、分数比同类低 0.03–0.06。是否能改变分数要上线后看，现有数据只能说明相关。
  3. 本篇在日常运行中入选（单批第 2、合期第 7）。⭐ 标准的前提和「industrial or real-scale validation」满足，主会话可以选它。

### 2603.01590 IDProxy: CTR Prediction with Multimodal LLMs for Cold-Start Recommendation at Xiaohongshu（批次 2026-03-02）——本批第 1（单独 0.74），按规则打分正确：小红书两个场景全量部署、日活上亿、RecSys 工业 track 口头报告，但没有一个线上数字；离 ⭐ 提名差 0.01，在一次打分的波动之内

- **标签**：F，score 0.74，`star_candidate` false。cats 为 cs.IR（主）、cs.LG；comment「20th ACM Conference on Recommender Systems (RecSys 2026) - Industry Track Paper, Oral Presentation」（回顾入库拿到的是最新版本）；没有代码。`affiliation`「小红书」。summary_zh「用多模态 LLM 生成代理嵌入，解决小红书新内容冷启动的 CTR 预测，已在线上部署」。
- **规则版本**：新规则（search-rec v7，#206）。
- **排名**：相关 47 篇，本篇第 1，0.74 只有它一篇。F 方向第一。本批没有 `star_candidate`，`star hints` 为空。
  - 日常运行中和 03-03、03-04 合期：相关 89 篇，本篇和 SORT（03-04，0.74）同分，按批次顺序第 2，前面是 PinCLIP（0.80，本期唯一的 `star_candidate`）。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：具名平台和部署场景（「deployed in 2025 in Xiaohongshu's Content Feed and Display Ads features」）；用户规模（「reaching hundreds of millions of users daily」）；核心推荐问题（冷启动 CTR）；RecSys 录用。
  - 缺的：「Extensive offline and online experiments demonstrate the effectiveness」没有一个数字；没有参数量和代码。
  - 原因 1 记下的 search-rec 现象在这里又出现一次：只有部署和用户规模、没有线上数字的 SARM 拿了 0.77，证据相当的本篇 0.74，Kunlun、LEAPS 0.68。0.74 在 0.70–0.84 档内，**是规则的正确执行**；离 0.75 只差 0.01，相邻池子同一篇论文两次打分的差中位数是 0.02，本篇的 ⭐ 提名取决于一次打分的波动。
- **对比**：
  - 2602.09401 SARM（2026-02-10，C，0.77）：用户规模加 A/B 字样，没有平台名和数字。
  - 2603.03988 SORT（2026-03-04，C，0.74，CIKM'26）：AliExpress 全量、六个线上数字、MFU 45%，同为 0.74。
- **建议**：不改规则。本篇在日常运行中必然入选；⭐ 标准的前提和「industrial or real-scale validation」满足，主会话可以选它。

### 2603.02999 OneRanker: Unified Generation and Ranking with One Model in Industrial Advertising Recommendation（批次 2026-03-03）——本批第 2（单独 0.70），按规则打分正确：微信视频号广告全量部署、一个线上 GMV 数字，没有规模、代码和会议；具名平台加线上数字的工业论文在 0.63–0.80 之间都有

- **标签**：F，score 0.70，`star_candidate` false。cats 只有 cs.IR；comment 为空；没有代码。`affiliation`「Tencent」。summary_zh「提出统一生成与排序的 OneRanker，已在微信渠道广告系统全量部署，GMV 提升 1.34%」，写了部署和数字。
- **规则版本**：新规则（search-rec v7，#207）。
- **排名**：打了标签 23 篇，相关 20 篇，本篇第 2，0.70 只有它一篇；13 个不同分数。相关篇数等于 `issue_cap`，全部入选。各方向最高分：C 0.72（就是第 1 名 Building Better Encoder-only Cross-Encoders）、F 0.70（10 篇）、B 0.62、D 0.60、A 0.58、G 0.52、E 0.45。本批没有 `star_candidate`。
  - 日常运行中和 03-02、03-04 合期：相关 89 篇，本篇第 5。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：具名平台的全量部署和一个线上数字（「The full deployment on Tencent's WeiXin channels advertising system has shown a significant improvement in key business metrics (GMV - Normal +1.34%)」）；架构设计（生成和排序在一个模型里）。
  - 缺的：没有离线数据集和对照，没有参数量、用户规模、代码和会议。
  - 按原因 1，具名平台加线上数字不保证过 0.75。本次 8 个池子里的同类论文：GLIDE（Spotify，两个线上数字、百万级用户）0.80、IDProxy（小红书，部署、日活上亿、没有数字）0.74、本篇 0.70、LEAPS（淘宝）0.68、QuaSID（快手）0.67、DoorDash 0.66、Cold-Starting Podcast Ads（Spotify，WSDM 2026，「up to a 22% reduction in effective Cost-Per-Stream … and an 18-24% increase in podcast stream rates」）0.63。0.70 在这一组的中间，**是规则的正确执行**。
- **对比**：
  - 2605.25726 SIREN（2026-05-25，F，0.68）：同为微信，具名平台加线上数字，低 0.02。
  - 2601.02306 Cold-Starting Podcast Ads（2026-01-05，F，0.63）：具名平台、两个更大的线上数字、WSDM 录用，低 0.07。
- **建议**：不改规则。本篇在日常运行中必然入选。

### 2603.04384 AgentIR: Reasoning-Aware Retrieval for Deep Research Agents（批次 2026-03-04）——第 4（单独 0.67），按规则打分正确：一个榜单、一个 agent、有代码和大幅领先的数字，正好在 0.55–0.69 档的顶部；0.70–0.84 档要的线上验证或「推翻通行做法的研究」它都没有

- **标签**：B（检索模型），score 0.67，`star_candidate` false。cats 只有 cs.CL；comment 为空，没有录用信息；摘要给了项目页（「Code and data are available at: https://texttron.github.io/AgentIR/」），但 `code` 字段为空（不是 github 链接）。`affiliation` 为空。summary_zh「把 agent 搜索前的推理轨迹和 query 一起编码，并用 DR-Synth 合成训练数据，训练出的 AgentIR-4B 在 BrowseComp-Plus 上达到 68%」，写全了方法和关键数字。没有 llm 标签。
- **规则版本**：新规则（search-rec v7，#151）。
- **排名**：打了标签 24 篇，相关 22 篇，本篇第 4，0.67 只有它一篇；14 个不同分数。切线 0.49。各方向最高分：B 0.80（6 篇）、C 0.74（3 篇）、H 0.60（6 篇）、F 0.59（6 篇）、E 0.56（1 篇）。B 方向第一是 PinCLIP（0.80），本篇是 B 的第二，靠分数进前 20。本批唯一的 `star_candidate` 是 PinCLIP。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个新的检索设定（「Deep Research agents generate explicit natural language reasoning before each search call, revealing rich intent … that existing retrievers entirely ignore」）；发布的模型、数据和合成方法（AgentIR-4B、DR-Synth、代码和数据）；在难榜单上的大幅领先（「AgentIR-4B achieves 68% accuracy … compared to 50% with conventional embedding models twice its size, and 37% with BM25」）。
  - 缺的：只有一个榜单（BrowseComp-Plus）、一个 agent（Tongyi-DeepResearch）；没有真实日志或线上验证；没有会议。0.70–0.84 档的 Typical paper 要「online A/B or real-log validation at scale, or a rigorous study that contradicts a common practice」，本篇是方法论文，两条都不满足。0.55–0.69 档的「A complete method on standard public benchmarks … with strong baselines」是它的位置，0.67 在这一档的顶部，**是规则的正确执行**。
  - 跨批次看，48 个现行规则池子里摘要提到 BrowseComp 的 search-rec 相关论文 26 篇，最高的是 2605.05242 DCI（0.72），本篇第二，其余在 0.48–0.68。学术界的搜索 agent / agent 检索论文在 search-rec 没有一篇到 0.75：非工业论文过 0.75 的只有发布模型家族的 Qwen3-VL-Embedding（0.82）和企业搜索 agent 的 KARL（0.76，多个任务、和 Claude 4.6、GPT 5.2 比 Pareto 前沿）。
  - 读者看重的价值（为 agent 设计检索器这个新方向、作者是检索领域的知名组）入库时看不到：作者不在打标签的输入里（原因 5）。
- **对比**：
  - 2605.05242 Beyond Semantic Similarity: Rethinking Retrieval for Agentic Search via Direct Corpus Interaction（2026-05-04，A，0.72）：同样针对 agent 检索、同样用 BrowseComp-Plus，没有代码，但覆盖「several BRIGHT and BEIR datasets」「BrowseComp-Plus and multi-hop QA」，结论是不用检索器也行（和通行做法相反）。多出的是榜单数量和反常识结论，高 0.05。
  - 2603.01425 LaSER（同批 HF 补充，B，0.60）：同为「把推理放进检索器」，摘要只有「significantly outperforms state-of-the-art baselines」，没有数字和代码，低 0.07。
  - 2605.10848 Pi-Serini（2026-05-13，A，0.66，有代码）：同一个榜单，有数字（「83.1% answer accuracy」），结论是 BM25 够用。和本篇证据量相当，分数也相当。
- **建议**：不改规则。
  - 要把本篇推过 0.75，规则得给「单一榜单上大幅领先的新检索范式」一个高档，这会把同类的 BrowseComp-Plus 方法论文一起抬上去（26 篇里有代码、有数字的还有 Pi-Serini、ICA、FineVerify 等），而它们的价值同样要靠作者和后续采用来判断，摘要里分不开。
  - 本篇在前 20 里。按 ⭐ 标准，前提（核心检索问题）满足，「complete, reproducible or open-source method」满足，「a finding that changes common beliefs」（检索器应该读 agent 的推理）需要读全文判断。主会话可以选它；入库层面这类论文靠读者 boost 和回顾刊的 `--must`。

### 2603.07605 Deep Research for Recommender Systems（批次 2026-03-09）——低于切线（第 29，切线 0.50）：摘要只有主张和框架，没有数据集名、数字、代码和会议，0.48 合乎规则；要到 0.51 才进前 20，同分时它只有 cs.IR、在池子第 825 位，0.50 也进不去

- **标签**：F（推荐系统），score 0.48，`star_candidate` false。cats 只有 cs.IR；comment「24 pages, 5 figures, 5 tables」，没有录用信息；没有代码。`affiliation` 为空。summary_zh「主张推荐系统从被动列表转向主动助手，提出深度研究式推荐范式」，没写 RecPilot 和实验。
- **规则版本**：新规则（search-rec v7，#208）。
- **排名**：打了 search-rec 标签 46 篇，相关 36 篇，本篇第 29；12 个不同分数。`issue_cap` 20，切线 0.50。
  - 0.48 有 4 篇（Global Cross-Modal Geo-Localization、Samyama、Fine-Grained Table Retrieval、本篇），本篇在池子第 825 位，排最后。
  - 0.50 有 6 篇，前 20 只收了其中 2 篇（第 271 位的 Decomposition-Driven Multi-Table Retrieval 靠分数，第 441 位的 SeDa 靠 G 方向名额）。本篇要到 0.51 才进前 20，差 0.03。
  - F 方向相关 4 篇：0.62（Generalizing Linear Autoencoder Recommenders，ICLR 2026）、0.58（VRec）、0.52（Multi-TAP）、本篇。F 方向的名额给了 0.62 那篇。
  - 日常运行中 03-09（周一）要和 03-10、03-11 合成周三那一期，这两天没有论文池；合期后相关篇数只会更多，切线不会更低。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个新的问题设定（「we propose a novel deep research paradigm for recommendation, which replaces conventional item lists with comprehensive, user-centric reports」）；一个多 agent 框架（用户轨迹模拟 agent、自我进化的报告生成 agent）；「Extensive experiments on public datasets demonstrate that RecPilot not only achieves strong performance in modeling user behaviors but also generates highly persuasive reports」。
  - 缺的：数据集名、对照、数字、代码、会议都没有。摘要的前一半是主张（「This paper argues that this traditional "tool-based" paradigm fundamentally limits user experience」），评测的是「报告的说服力」，不是推荐准确率。评分表 0.45–0.54 档是「Relevant, with narrow scope or thin evidence」，本篇证据薄，0.48 **是规则的正确执行**。
  - 跨批次看，77 个池子里 F 方向相关 556 篇，摘要没有一个数字的 355 篇中位数 0.52；本篇比中位数低 0.04，差在没有数据集名和代码（同池的 VRec「four real-world datasets」、有代码，0.58；MemRec 有代码和 ACL 录用，0.58）。
  - 读者看重它，我推测是因为它把 deep research 的交互方式搬到推荐上，提出了一个新的产品形态，作者组可能也有来历；这两样摘要证据体现不出来，作者入库时看不到（原因 5）。这和 LLM 的新范式论文（原因 3）是同一类：价值在问题设定，摘要没有规模和数字。
- **对比**：
  - 2601.08816 MemRec（2026-01-13，F，0.58，ACL 2026，有代码）：同为 LLM agent 推荐的新范式（「collaborative memory, a paradigm」），「four benchmarks」「state-of-the-art」，没有数字，高 0.10。
  - 2603.07725 VRec（同批，F，0.58，有代码）：「reason-verify-recommend paradigm」，四个真实数据集，没有数字，高 0.10。
  - 2608.01949 A Self-Triggered Agentic Push Recommendation System（2026-08-03，F，0.72）：同为 agent 式推荐的新形态，但写了具名平台的部署和线上数字。
- **建议**：不改规则。
  - 要把本篇抬过 0.51，规则得给「提出新范式」一个加分。误伤检查：77 个池子里摘要写了「novel / new paradigm」「paradigm shift」「reframe」「we argue」、又没有一个数字的 search-rec 相关论文 72 篇，中位数 0.52，31 篇低于 0.51。这样的加分会把这 31 篇里的大部分一起抬进前 20，从摘要分不出哪个范式以后会被采用。
  - 这类论文靠读者 boost 和回顾刊的 `--must`。

### 2603.17533 A Unified Language Model for Large Scale Search, Recommendation, and Reasoning（批次 2026-03-18）——本批第 3（单独 0.63），按规则打分正确：1,000 万条目的真实目录、多种任务和强基线，但只有离线实验，没有平台名、数字和代码

- **标签**：F，score 0.63，`star_candidate` false。cats 为 cs.IR（主）、cs.LG；comment 为空；没有代码。`affiliation` 为空。summary_zh「NEO 把预训练 LLM 适配为以 SID 表示条目的免工具生成器，在超 1000 万条目目录上统一推荐、搜索与用户理解」。
- **规则版本**：新规则（search-rec v7，#209）。
- **排名**：打了标签 25 篇，相关 23 篇，本篇第 3，0.63 只有它一篇；12 个不同分数。切线 0.46。各方向最高分：F 0.80（5 篇，GLIDE）、A 0.72（OpenResearcher）、B 0.58、E 0.56、C 0.55、H 0.52、G 0.52。本篇是 F 的第二，靠分数入选。本批唯一的 `star_candidate` 是 GLIDE。
  - 日常运行中和 03-16（旧规则池子，search-rec 打分部分相同）合期（03-17 没有论文池）：相关 54 篇，本篇第 5。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个统一搜索、推荐和用户理解的生成模型（SID 作为一种模态、文本控制任务和输出格式、约束解码保证条目有效）；真实规模（「a real-world catalog of over 10M items across multiple media types」）；「NEO consistently outperforms strong task-specific baselines and exhibits cross-task transfer」。
  - 缺的：只有离线实验，没有数字；没写平台；没有代码和会议。0.70–0.84 档的「real-log validation at scale」它算是有一半（真实目录、离线），但没有一个数字；按「Score from what the abstract and comment actually state」，0.63 在 0.55–0.69 档的中间，**是规则的正确执行**。
  - 本篇在池子里和 GLIDE（Spotify）相邻（第 420 位和第 418 位），同在子批次 b6，由同一个 agent 打分。「multiple media types」「podcast」之类的线索指向音频平台，我推测是同一家公司，但摘要没写，依据只有提交时间相邻，不能确认。GLIDE 写了平台和线上数字拿到 0.80，本篇都没写停在 0.63，同一个 agent 的这两个分数是一致的。
- **对比**：
  - 2603.17540 GLIDE（同批，F，0.80），见下一节。
  - 2606.31984 GR2 Technical Report（2026-06-30，F，0.66）：同为把 LLM 改造成生成式推荐器、有线上字样，summary_zh 漏了线上结果，0.66。
- **建议**：不改规则。本篇在日常运行中入选（单批第 3、合期第 5），够不上 ⭐ 提名是证据问题。

### 2603.17540 Deploying Semantic ID-based Generative Retrieval for Large-Scale Podcast Discovery at Spotify（批次 2026-03-18）——打分正确

- **标签**：F，score 0.80，`star_candidate` true，star_why「Spotify 线上 A/B，生成式推荐真实部署」。cats 为 cs.IR（主）、cs.LG；comment 为空；没有代码。`affiliation`「Spotify」。规则版本：新规则（search-rec v7，#209）。
- **排名**：相关 23 篇，本篇第 1，也是本批唯一的 `star_candidate`；和 03-16 合期后（54 篇）仍是第 1。历史批次，没有热度数据。
- **诊断**：摘要写了具名平台的生产部署和做法（「a production-scale generative recommender for podcast discovery at Spotify」）、大规模线上 A/B 和两个数字（「Across experiments involving millions of users, GLIDE increases non-habitual podcast streaming on Spotify home surface by up to 5.4% and new-show discovery by up to 14.3%」）、离线和人工评测，以及满足生产成本和延迟约束。对照 0.85 档「A production system at a major platform with online A/B results and enough detail to reproduce」，缺复现细节和代码，0.80 合理。同为 Spotify、线上数字更大的 Cold-Starting Podcast Ads（01-05）只有 0.63，见 OneRanker 一节和「Search & Rec 清单批次的误伤检查」。

### 2603.20278 OpenResearcher: A Fully Open Pipeline for Long-Horizon Deep Research Trajectory Synthesis（批次 2026-03-18）——本批第 2（单独 0.72），按规则打分正确：全部发布、有模型规模和榜单数字，但只在一个榜单上大幅领先、其余是「competitive」，没有真实日志；A 方向 223 篇只有 KARL 过 0.75

- **标签**：A（搜索 Agent / Deep Research），score 0.72，`star_candidate` false；另有 llm G 0.70（llm 本批第 2，G 方向第一，同样没有 ⭐ 提名）。cats 为 cs.IR（主）、cs.AI、cs.CL；comment 为空；`code` 为 https://github.com/TIGER-AI-Lab/OpenResearcher。`affiliation` 为空（代码地址写着 TIGER-AI-Lab）。summary_zh「在 1500 万文档语料上离线合成九万余条深度研究轨迹，微调 30B-A3B 在 BrowseComp-Plus 上达 54.8%」，写了关键数字。
- **规则版本**：新规则（search-rec v7，llm v5，#209）。
- **排名**：相关 23 篇，本篇第 2，0.72 只有它一篇；A 方向第一，靠方向名额和分数都能入选。和 03-16 合期后（54 篇）第 2，A 方向第二高是 OpenSeeker（0.68）。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：完整、可复用的流水线（「decouples one-time corpus bootstrapping from multi-turn trajectory synthesis and executes the search-and-browse loop entirely offline … over a 15M-document corpus」）；规模（「over 97K trajectories, including a substantial long-horizon tail with 100+ tool calls」，30B-A3B 学生、GPT-OSS-120B 教师）；数字（「54.8% accuracy on BrowseComp-Plus, a +34.0 point improvement over the base model」）；全部发布（流水线、轨迹、模型、离线搜索环境）；对设计选择的分析。
  - 缺的：只和自己的基座比，其余榜单是「remaining competitive on BrowseComp, GAIA, and xbench-DeepSearch」；没有真实日志或线上验证；没有会议。0.70–0.84 档的「complete, reusable … with code or models released」它满足，0.72 在这一档的下部，**是规则的正确执行**。
  - 跨批次看，77 个池子里 search-rec A 方向相关 223 篇，≥0.70 只有 6 篇：KARL 0.76、元宝搜索 0.74、DCI、本篇、REDSearcher、Agentic Search in the Wild 0.72。学术界开源的搜索 agent 训练流水线在 search-rec 都停在 0.68–0.72（OpenSeeker 0.68、REDSearcher 0.72、本篇 0.72）。这和 AgentIR 一节的结论一致：0.70–0.84 档要的线上验证或推翻通行做法的研究，方法论文都没有。
- **对比**：
  - 2603.05218 KARL（2026-03-05，A，0.76）：企业搜索 agent，多个任务、和闭源前沿模型比 Pareto 前沿，是 A 方向唯一过 0.75 的。
  - 2603.15594 OpenSeeker（2026-03-16，A，0.68）：同为开源全部训练数据的搜索 agent，低 0.04。
  - 2602.14234 REDSearcher（2026-02-16，A，0.72）：同类，同分。
- **建议**：不改规则。本篇在 search-rec 和 llm 两边都是本批第 2，日常运行中必然入选；⭐ 标准的前提（核心搜索 agent 问题）和「complete, reproducible or open-source method」满足，主会话可以选它。

### 2603.19223 F2LLM-v2: Inclusive, Performant, and Efficient Embeddings for a Multilingual World（批次 2026-03-19）——本批第 1（单独 0.68），按规则打分基本正确：8 个规模、200 多种语言、「11 个 MTEB 榜单第一」和全部发布都写了，但没有一个分数、没点名对照；发布检索模型过 0.75 的两篇出处都能从模型名认出，本篇认不出

- **标签**：B（检索模型），score 0.68，`star_candidate` false。cats 为 cs.CL（主）、cs.AI；comment 为空；摘要写了「we release all models, data, code, and intermediate checkpoints」，但没有链接，`code` 为空。`affiliation` 为空，摘要没写机构。没有其他主题的标签。summary_zh「F2LLM-v2 发布 80M 至 14B 共 8 个尺寸的多语言嵌入模型，14B 在 11 个 MTEB 榜单排名第一」，漏了 200 多种语言和全部发布。
- **规则版本**：新规则（search-rec v7，#211）。
- **排名**：打了标签 14 篇，相关 12 篇，本篇第 1，0.68 只有它一篇；7 个不同分数。相关篇数少于 `issue_cap`，全部入选。各方向最高分：B 0.68（2 篇）、F 0.66（4 篇，OCP）、H 0.58、E 0.52（4 篇）、A 0.50。本批没有 `star_candidate`。
  - **日常运行**：03-19（周四）和 03-20（周五）合成周日那一期。合并后相关 29 篇，0.68 有 3 篇（本篇、03-20 的 AIGQ 和 GenFacet），本篇批次在前、同分排第一，所以是第 1；切线 0.50。那一期没有 `star_candidate`。
  - **两次打分**：03-20 的池子（#152）比 03-19 的池子（#211）先建，所以本篇作为 HF 补充又进了 03-20 的池子，打了 B 0.70，summary_zh 多写了「覆盖 200 多种语言」。`select.py` 按批次顺序保留 03-19 的 0.68。日常运行中 03-19 先建池，03-20 的 `build` 会去掉它，只有 0.68 这一次。LACONIC 一节引用的「F2LLM-v2（2026-03-20，B，0.70）」是这一份补充的分数。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个模型家族（「8 distinct sizes ranging from 80M to 14B」）；训练数据规模和覆盖（「60 million publicly available high-quality data samples」「more than 200 languages, with a particular emphasis on previously underserved mid- and low-resource languages」）；完整的训练配方（两阶段 LLM embedding 训练、matryoshka、剪枝、蒸馏）；名次（「F2LLM-v2-14B ranks first on 11 MTEB benchmarks, while the smaller models in the family also set a new state of the art for resource-constrained applications」）；全部发布。
  - 缺的：没有一个分数；「11 MTEB benchmarks」没写是哪几个（MTEB 有按语言和领域分的多个子榜，我推测这里是多语言子榜，不是英文主榜，依据是摘要强调多语言和低资源语言）；没点名对照模型；效率只写了「far more efficient than previous LLM-based embedding models while retaining competitive performances」，没有数字；没有会议。
  - 对照评分表：0.85 档的 Typical paper 有「a released embedding / reranking model … that becomes the new reference」，本篇是发布的 embedding 模型，但能不能成为参照从摘要判断不了；0.70–0.84 档的 Typical paper 是线上 / 真实日志验证或「rigorous study … with code or models released」，发布的模型论文不完全对得上。0.68 落在 0.55–0.69 档的顶部，加上发布可以到 0.70 左右，**按字面是规则的正确执行**。
  - 跨批次看，86 个池子里 B 方向摘要写了 MTEB / BEIR / MMEB / ViDoRe、又写了发布的相关论文 23 篇（本篇两份都算），中位数 0.62。过 0.75 的只有 2 篇：Qwen3-VL-Embedding（0.82，「77.8 on MMEB-V2, ranking first」）和 Nemotron ColEmbed V2（0.76，「ranks first on the ViDoRe V3 leaderboard … average NDCG@10 of 63.42」）。两篇的出处都能从模型名认出（Qwen、Nemotron / NVIDIA Eagle），`affiliation` 都填了，也都写了具体分数。本篇的发布比 Nemotron ColEmbed V2 更全（模型、数据、代码、中间检查点，8 个规模对 3 个），名次的说法更宽（11 个榜单对 1 个），少的是具体分数和可认的出处，分数低 0.06–0.08。
  - 我推测差距主要来自出处，依据是 23 篇里过 0.75 的两篇都是大实验室的系列模型，写了榜首但出处认不出的只有本篇，停在 0.68 / 0.70；但两篇 star_why 都只写了「榜单第一」「开源」，具体分数可能也起了作用，分不开。原因 5 说「在 search-rec 出处不是瓶颈」，那是对工业论文说的（平台名一般写在摘要里）；发布检索模型的论文出处要从模型名认，这一类和 LLM 一侧的情况相同。
  - 读者看重它，我推测是因为它覆盖低资源语言、8 个规模都发布、连训练数据和中间检查点一起开放，这对多语言检索的部署有用。作者组是 Ant Group 的 Codefuse（我的背景知识，没有核对），入库时看不到。
- **对比**：
  - 2602.03992 Nemotron ColEmbed V2（2026-02-04，B，0.76，`star_candidate`）：发布 3 个规模、一个榜单第一并写了分数，ECIR workshop。
  - 2601.04720 Qwen3-VL-Embedding（2026-01-08，B，0.82）：发布 2B / 8B、MMEB-V2 第一并写了分数，出处可认。
  - 2601.01684 LACONIC（2026-01-05，B，0.70，SIGIR）：发布 1B / 3B / 8B，摘要写了「ranking 15th」，同为 0.70 左右。
- **建议**：不改规则。
  - 给「发布模型、声称榜首」一个 0.75 的档，按字面在 23 篇里只多出本篇，但「state of the art」「first」这类说法在发布模型的摘要里很常见，写法稍宽就会把更多论文带上去；本篇在两种口径下都是第 1，不影响入选。
  - ⭐ 标准的前提（核心检索问题）和「complete, reproducible or open-source method」满足，「industrial or real-scale validation」要看全文的评测规模。主会话读全文后可以选它；入库层面能做的是 P4（作者进输入，只用来判断出处），本篇正好是 P4 能起作用的例子。

### 2603.19809 How Well Does Generative Recommendation Generalize?（批次 2026-03-20）——第 5，F 方向第一，本批相关只有 18 篇，必然入选；摘要没有数据集名、数字和代码，0.64 已经给足，够不上 0.75 是证据问题

- **标签**：F（推荐系统），score 0.64，`star_candidate` false。cats 只有 cs.IR；comment 为空，没有录用信息；没有代码。`affiliation` 为空。summary_zh「按记忆与泛化需求划分样本，发现生成式推荐在需泛化的样本上更好，ID 模型在需记忆的样本上更好」，漏了本文最反常的结论（「what appears to be item-level generalization often reduces to token-level memorization for GR models」），也没写两类模型互补和按样本组合的指标。
- **规则版本**：新规则（search-rec v7，#152）。
- **排名**：打了标签 21 篇，相关 18 篇，本篇第 5，0.64 只有它一篇；12 个不同分数。相关篇数少于 `issue_cap` 20，全部入选。各方向最高分：B 0.70（2 篇）、D 0.68（2 篇）、G 0.66（2 篇）、F 0.64（4 篇，就是本篇）、H 0.58、C 0.58、E 0.49。本批没有 `star_candidate`，最高 0.70（F2LLM-v2），`star hints` 为空。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：检验一个通行假设（「A widely held hypothesis for why generative recommendation (GR) models outperform conventional item ID-based models is that they generalize better」）；把样本按记忆 / 泛化分开的分析方法；一个和直觉相反的发现（物品层面的泛化常常是 token 层面的记忆）；一个简单的组合指标（「memorization-aware indicator」）。
  - 缺的：没有数据集名、没有一个数字（「Extensive experiments show」）、没有代码、没有会议。0.70–0.84 档的第二种 Typical paper 是「a rigorous study that contradicts a common practice, with code or models released」，本篇的结论只部分反驳通行假设（GR 在泛化样本上确实更好），又没有代码，不满足。按「Score from what the abstract and comment actually state」，0.64 已经高于同类分析论文的常见分数（见对比），**是规则的正确执行**。
  - 读者看重它，我推测是因为它回答了生成式推荐这条线上一个大家默认的问题，作者组也有来历；这两样入库时都看不到（原因 5）。
- **对比**：
  - 2603.19223 F2LLM-v2（同批 HF 补充，B，0.70）：「F2LLM-v2-14B ranks first on 11 MTEB benchmarks」「we release all models, data, code, and intermediate checkpoints」。有榜单名次和全部发布，是本批唯一到 0.70 的。
  - 2603.20336 GEM（同批，G，0.66，SIGMOD 2026）：有会议和「up to 16x speedup over state-of-the-art methods」，高本篇 0.02。
  - 2601.21192 Do Reasoning Models Enhance Embedding Models?（2026-01-29，B，0.60）：同为检验通行假设（「Contrary to expectation … a null effect」），点名了 MTEB 和 BRIGHT，但同样没有数字和代码，0.60。
- **建议**：不改规则。本篇在日常运行中必然入选（F 方向第一，且本批全部入选），够不上 `star_candidate` 是因为摘要没有证据，规则无从计分。下文对 2605.25330 提的 S13 也不会命中它（没有数字、没有代码）。

### 2603.23183 Reasoning over Semantic IDs Enhances Generative Recommendation（批次 2026-03-24）——本批第 2（单独 0.64），按规则打分正确：KDD 2026 录用、两阶段方法，但摘要没有数据集名、数字和代码；在离线的「推理 + 语义 ID」生成式推荐论文里已经是最高一档

- **标签**：F（推荐系统），score 0.64，`star_candidate` false。cats 为 cs.IR（主）、cs.AI；comment「Accepted by KDD 2026」（回顾入库拿到的是最新版本）；没有代码。`affiliation` 为空，摘要没写机构。没有其他主题的标签。summary_zh「提出 SIDReasoner：先强化语义 ID 与语言的对齐，再用强化学习优化推荐推理」，摘要本来就没有数字。
- **规则版本**：新规则（search-rec v7，#212）。
- **排名**：打了标签 14 篇，相关 12 篇，本篇第 2，0.64 只有它一篇；9 个不同分数。相关篇数少于上限，全部入选。各方向最高分：B 0.74（3 篇，KARMA）、F 0.64（2 篇，就是本篇）、D 0.54、E 0.52、G 0.52。本批没有 `star_candidate`。
  - **日常运行**：03-23 没有论文池，03-24、03-25 合成周三那一期：相关 25 篇，本篇第 3（前面是 OneSearch-V2 0.76、KARMA 0.74），F 方向第一，切线 0.50。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个明确的问题（「effective reasoning over SIDs remains underexplored and challenging. Itemic tokens are not natively meaningful to LLMs」）；两阶段方法（用更强的教师模型合成以 SID 为中心的语料做多任务对齐，再用结果驱动的强化学习优化推理，「without requiring explicit reasoning annotations」）；「Extensive experiments on three real-world datasets」；可解释性和跨领域泛化的说法；KDD 录用（评分表权重项「strong venue acceptance in comment」）。
  - 缺的：数据集名、对照、数字、模型规模、代码都没有；没有线上或真实日志验证。0.55–0.69 档要「A complete method on standard public benchmarks … with strong baselines」，本篇连数据集名都没写；0.64 在这一档的中上部，KDD 大概补了一点，**是规则的正确执行**。
  - 跨批次看，86 个池子里摘要讲推理加语义 ID 或生成式推荐、没写线上或部署的 F 方向论文 21 篇，中位数 0.58；0.64 有 3 篇（本篇、CARE、GR2），只有一篇有数字和代码的离线研究到 0.68。这和原因 2 记下的情况一致：F 方向讲语义 ID 的离线方法论文分数在 0.45–0.64，本篇在上沿。
  - 读者看重它，我推测是因为它较早把 LLM 推理用到 SID 表示的生成式推荐上，而且不依赖推荐专用的推理标注；这是研究方向的价值，摘要证据体现不出来。
- **对比**：
  - 2602.03692 Bringing Reasoning to Generative Recommendation Through the Lens of Cascaded Ranking（CARE，2026-02-03，F，0.64，WWW 2026，有代码）：同为把推理放进生成式推荐，3 个骨干、4 个数据集，没有数字，同分。
  - 2602.07774 GR2: Generative Reasoning Re-ranker（2026-02-09，F，0.64）：同为推理增强的生成式推荐，同分。
  - 2603.07725 VRec: Verifiable Reasoning for LLM-based Generative Recommendation（2026-03-09，F，0.58，有代码）：四个真实数据集、没有数字，低 0.06。
- **建议**：不改规则。本篇在日常运行中入选（单批第 2、合期第 3），够不上 ⭐ 提名是证据问题；按 ⭐ 标准，前提满足，「industrial validation」和「open-source」都没有，「a finding that changes common beliefs」要读全文判断。

### 2603.24422 OneSearch-V2: The Latent Reasoning Enhanced Self-distillation Generative Search Framework（批次 2026-03-25）——打分正确

- **标签**：B，score 0.76，`star_candidate` true，star_why「工业部署生成式搜索，线上 A/B 加代码」。cats 为 cs.IR（主）、cs.AI、cs.CL；comment 给了代码地址；`code` 为 https://github.com/benchen4395/onesearch-family。`affiliation` 为空：摘要只写了「OneSearch, as a representative industrial-scale deployed generative search framework」，没写平台名（OneSearch 是快手电商搜索的系统，这是我的背景知识，摘要里没有），所以为空合乎 `classify.md`。summary_zh 写了已部署和两个线上数字。规则版本：新规则（search-rec v7，#214）。
- **排名**：打了标签 20 篇，相关 13 篇，本篇第 1，也是本批唯一的 `star_candidate`；和 03-24 合期后（25 篇）仍是第 1、唯一的 `star_candidate`。历史批次，没有热度数据。
- **诊断**：摘要写了已部署系统的升级、三个线上 A/B 数字（「+3.98\% item CTR, +2.07\% buyer volume, and +2.11\% order volume」）、人工评测的两个数字、「without incurring additional inference costs or serving latency」和代码，对上 0.70–0.84 档的「core … method with online A/B … with code or models released」，0.76 合理。平台没具名、`affiliation` 为空仍到了 0.76，和 ULTRA-HSTU（0.82）、FLUID（0.74）一样，说明 `affiliation` 为空不必然压分。

### 2604.04949 Learning to Retrieve from Agent Trajectories（批次 2026-03-30）——本批第 5（单独 0.63，B 方向第一），按规则打分正确：提出用 agent 轨迹训练检索器的新设定，但摘要没有榜单名、数字和代码；为 agent 设计检索器的论文在 search-rec 没有一篇到 0.75

- **标签**：B（检索模型），score 0.63，`star_candidate` false。cats 为 cs.IR（主）、cs.AI、cs.CL；comment 为空；没有代码。`affiliation` 为空。没有 llm 标签。summary_zh「主张检索模型应直接用搜索智能体的轨迹训练，以解决人类点击假设与智能体查询方式的错配」，只写了主张，没写 LRAT 和结果（摘要本来也没有数字）。
- **规则版本**：新规则（search-rec v7，#216）。
- **排名**：打了标签 31 篇，相关 23 篇，本篇第 5，0.63 只有它一篇；14 个不同分数。切线 0.45（20 个名额，0.46 的两篇和 0.45 的一篇被折叠，另一篇 0.45 靠 G 方向名额入选）。各方向最高分：F 0.73（4 篇，RCLRec）、H 0.66（4 篇）、C 0.66、A 0.64（5 篇）、B 0.63（4 篇，就是本篇）、E 0.52、G 0.45。本批没有 `star_candidate`。
  - **日常运行**：03-30（周一）、03-31、04-01 合成周三那一期：相关 55 篇，本篇第 6，切线 0.56；那一期没有 `star_candidate`。
  - **两次打分**：04-08 的池子（#120，在 #82 之前合并，search-rec 打分部分相同）比 03-30 的池子先建，本篇作为 HF 补充又打了一次：B 0.66。差 0.03。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个新的问题设定（「retrieval is increasingly consumed by agents rather than human beings … retrieval models trained under human-centric assumptions exhibit a fundamental mismatch」）；对 agent 轨迹的分析和找到的信号（「browsing actions, unbrowsed rejections, and post-browse reasoning traces」）；方法 LRAT（从轨迹挖监督、按相关强度加权）；「Extensive experiments on both in-domain and out-of-domain deep research benchmarks … across diverse agent architectures and scales」。
  - 缺的：榜单名、对照、数字、模型规模、代码和会议都没有。0.55–0.69 档的「complete method on standard public benchmarks with strong baselines」，本篇连榜单名都没写；0.63 在这一档的中间，**是规则的正确执行**。
  - 跨批次看，86 个池子里标题有「retriev」、摘要讲 agent 并训练检索器的 search-rec A / B 方向论文 41 篇（本篇两份都算），中位数 0.55，最高的是 DCI（0.72），其后是 Rethinking Reasoning-Intensive Retrieval（0.68）、AgentIR（0.67）、本篇（0.66 / 0.63）、Agentic-R（0.62），没有一篇到 0.75。这和 AgentIR 一节的结论一致：0.70–0.84 档要的线上验证或推翻通行做法的研究，学术界的 agent 检索方法论文都没有。
  - 读者看重它，我推测是因为它给 agent 时代的检索找了一种新的监督来源（agent 轨迹代替人类点击），相当于给 agent 做点击日志学习排序；这是研究方向的价值，和 AgentIR、生成式推荐泛化一样，入库时只能从摘要的主张里看出一部分（原因 5）。
- **对比**：
  - 2603.04384 AgentIR（2026-03-04，B，0.67）：同为给深度研究 agent 设计检索器，有代码、一个榜单、大幅领先的数字（68% 对 50%），高 0.04。
  - 2601.11888 Agentic-R（2026-01-19，A，0.62）：同为「为 agentic search 学检索器」，7 个 QA 榜单、有代码，没有数字，低 0.01。
- **建议**：不改规则。本篇在日常运行中入选（单批第 5、合期第 6）。要把它推过 0.75，规则得给「新的检索监督设定」一个高档，从摘要分不出哪个设定以后会被采用，误伤面和 AgentIR 一节说的一样。按 ⭐ 标准，前提满足，「a finding that changes common beliefs」（检索器应该从 agent 行为学）要读全文判断。

### 2603.29845 Cold-Starts in Generative Recommendation: A Reproducibility Study（批次 2026-03-31）——本批第 4（4 篇 0.58 里排第 3），按规则打分正确：摘要只写了研究设定，没有一句结论、没有数据集名、数字和代码；合期后排第 13，在前 20 里

- **标签**：F（推荐系统），score 0.58，`star_candidate` false。cats 只有 cs.IR；comment 为空；没有代码。`affiliation` 为空。summary_zh「在受控设置下检验生成式推荐器处理用户和物品冷启动的能力」。
- **规则版本**：新规则（search-rec v7，#217）。
- **排名**：打了标签 16 篇，相关 15 篇，本篇第 4；0.58 有 4 篇（MemRerank、GISTBench、本篇、Zero-shot Cross-domain KD on YouTube Music），本篇在池子第 366 位，同分排第 3；8 个不同分数。相关篇数少于上限，全部入选；本篇是 F 方向在池子里最靠前的 0.58，拿了 F 方向的名额。各方向最高分：G 0.66、C / H / F 0.58、E / B 0.52、A 0.45。本批没有 `star_candidate`。
  - **日常运行**：和 03-30、04-01 合成周三那一期：相关 55 篇，0.58 有 9 篇、占第 10 到第 18 名，本篇第 13；切线 0.56，0.58 的 9 篇全部入选，同分顺序不影响本篇。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：研究对象（基于预训练语言模型的生成式推荐能不能缓解用户冷启动和物品冷启动）；动机（「cold-start is rarely treated as a primary evaluation setting in existing studies, and reported gains are difficult to interpret because key design choices, such as model scale, identifier design, and training strategy, are frequently changed together」）；做法（「a systematic reproducibility study of generative recommendation under a unified suite of cold-start protocols」）。
  - 缺的：摘要在交代研究设定之后就结束了（916 个字符，以句号收尾，不是「摘要截断」一节说的「...」截断），没有一句结论；没有数据集、被复现的模型、数字、代码和会议。0.70–0.84 档的「a rigorous study that contradicts a common practice, with code or models released」要看结论，本篇的摘要没有结论可判断。我没有联网，不能确认 arXiv 上的摘要是不是更长；打标签的 agent 看到的就是这 916 个字符。0.58 在 0.55–0.69 档的下部，**是规则的正确执行**，按摘要只有设定、没有结果来说已经不低。
  - 跨批次看，复现 / 再评测类的推荐论文：SID 分词器评测（05-25，0.64，有数字、代码和 CIKM）、生成式推荐泛化（03-20，0.64）、A Standardized Re-evaluation of Conversational Recommender Systems on the ReDial Dataset（05-13，0.58）、From Top-1 to Top-K: A Reproducibility Study（04-21，0.56）。本篇在这一组里，和原因 10 记下的 search-rec 分析类论文一样停在 0.56–0.66。
  - S13 不命中：没有数字、数据集数和代码，三个条件都不满足。读者看重它，我推测是因为它检验的正是一个通行看法（「生成式推荐借助语义信息能缓解冷启动」），这是 S13 想要的那类论文；结论支不支持这个看法，摘要没写。
- **对比**：
  - 2603.19809 How Well Does Generative Recommendation Generalize?（2026-03-20，F，0.64）：同为检验生成式推荐的通行看法，摘要没有数据集名、数字和代码，但写了结论，高 0.06。
  - 2605.25330 Faithful Evaluation of Semantic-ID Tokenizers for Generative Recommendation（2026-05-25，F，0.64）：同为生成式推荐的再评测，有数字、4 个数据集 × 5 个分词器、代码和 CIKM，同样停在 0.64。
- **建议**：不改规则。本篇在两种口径下都入选；摘要没有结论的研究论文，规则无从计分。

### 2604.00590 UniMixer: A Unified Architecture for Scaling Laws in Recommendation Systems（批次 2026-04-01）——本批第 2（单独 0.60，F 方向第一），按规则打分正确：统一三类缩放模块的架构论文，摘要提到线上实验但没有平台、规模和一个数字，缩放曲线写成「shown in the following figure」；S12 不命中

- **标签**：F（推荐系统），score 0.60，`star_candidate` false。cats 为 cs.IR（主）、cs.AI；comment 为空；没有代码。`affiliation` 为空，摘要没写机构和平台。summary_zh「统一注意力、TokenMixer 与因子分解机三类扩展架构，并提出轻量的 UniMixing-Lite」，漏了「offline and online experiments」。
- **规则版本**：新规则（search-rec v7，#218）。
- **排名**：打了标签 23 篇，相关 17 篇，本篇第 2，0.60 只有它一篇；9 个不同分数。相关篇数少于上限，全部入选。各方向最高分：H 0.62（3 篇）、F 0.60（2 篇，就是本篇）、A / E / B 0.58、G 0.50。本批没有 `star_candidate`。
  - **日常运行**：和 03-30、03-31 合成周三那一期：相关 55 篇，本篇第 9，切线 0.56。
  - **两次打分**：04-03 的池子（#117，在 #82 之前合并，search-rec 打分部分相同）比 04-01 的池子先建，本篇作为 HF 补充又打了一次：F 0.58。差 0.02。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：把注意力、TokenMixer、因子分解机三类主流缩放模块统一到一个框架（「establish a unified theoretical framework that unifies the mainstream scaling blocks」）；把规则式的 TokenMixer 改成可学习的参数化结构，去掉「heads 数必须等于 token 数」的限制；轻量版 UniMixing-Lite「further compresses the model parameters and computational cost while significantly improve the model performance」；「Extensive offline and online experiments are conducted to verify the superior scaling abilities」。
  - 缺的：平台、数据规模、参数量或 FLOPs、对照、任何一个数字、代码和会议都没有。摘要里「The scaling curves are shown in the following figure.」说明缩放的证据在图里，没有进摘要。按「evidence that is not stated … counts as absent」，线上实验只有字样、缩放规律只有说法；0.60 在 0.55–0.69 档的中下部，**是规则的正确执行**。
  - 跨批次看，86 个池子里标题带「scal」的 search-rec F / C 方向推荐论文 82 篇，中位数 0.635。证据结构相近的：LoopCTR（04-21，没写平台，公开数据集加一个工业数据集，0.62）；MSN（02-09，抖音搜索部署、KDD，线上没有数字，0.66）；MixFormer（02-16，抖音和抖音极速版的线上 A/B、KDD，没有数字，0.72）；同一条研究线、写了平台和数字的 TokenMixer-Large（02-06，0.80）。本篇比 MSN、MixFormer 少平台名和会议，分数也低 0.06–0.12，和证据一致。
  - 出处：摘要把 TokenMixer 当作要推广的对象。TokenMixer 来自字节的 RankMixer / TokenMixer-Large 这条线，我推测本篇出自同一条研究线，依据只有这一点，作者组入库时看不到。这和 HyFormer 一样（基线名指向字节，`affiliation` 按规则为空），基线名没有被当作出处线索（原因 5）。
  - S12：没有具名平台，也没有在摘要里给出缩放规律，不命中；去掉「具名大平台」条件也不命中（没有线上指标）。
- **对比**：
  - 2602.06563 TokenMixer-Large（2026-02-06，F，0.80）：同一条研究线，字节具名、有线上数字。
  - 2602.14110 MixFormer（2026-02-16，F，0.72，KDD 2026）：同为「统一序列建模和特征交互」以便共同缩放的架构，写了抖音的线上 A/B，没有数字，高 0.12。
  - 2604.19550 LoopCTR（2026-04-21，F，0.62）：同为缩放架构，没有平台和线上，高 0.02。
- **建议**：不改规则。本篇在两种口径下都入选，够不上 ⭐ 提名是摘要证据的问题；⭐ 标准的「industrial validation」要看全文有没有线上数字。

### 2604.14878 GenRec: A Preference-Oriented Generative Framework for Large-Scale Recommendation（批次 2026-04-16）——打分正确

- **标签**：F，score 0.78，`star_candidate` true，star_why「京东生产部署，月度 A/B 点击成交双提升」。cats 为 cs.IR（主）、cs.AI；comment「SIGIR 2026 Camera-Ready version」；没有代码。`affiliation`「JD App」。summary_zh 写了平台和两个线上数字。规则版本：新规则（search-rec v7，#220）。
- **排名**：打了标签 23 篇，相关 22 篇，本篇第 1，也是本批唯一的 `star_candidate`；15 个不同分数。04-16 是周四，04-17 没有论文池，日常运行中单独成一期，仍是第 1。历史批次，没有热度数据。
- **诊断**：摘要写了具名平台的部署（「deployed on the JD App」）、一个月的线上 A/B 和两个数字（「In month-long online A/B tests serving production traffic, GenRec achieves 9.5% improvement in click count and 8.7% in transaction count」）、三处具体的设计（Page-wise NTP、Token Merger 把输入缩短约 2 倍、GRPO-SR）和 SIGIR 录用，对上 0.70–0.84 档的上部，0.78 合理。同为京东、两个线上数字更大的 OCP（03-19，0.66，5 页的 embedding 投影方法）低 0.12，和 GLIDE 对 Cold-Starting Podcast Ads 是同一种情况，见「Search & Rec 清单批次的误伤检查」。

### 2605.25330 Faithful Evaluation of Semantic-ID Tokenizers for Generative Recommendation（批次 2026-05-25）——第 12（5 篇 0.64 里排最后），打低了：摘要有具体数字、4 个数据集 × 5 个分词器、代码和 CIKM 录用，字面上就是 0.70–0.84 档的「a rigorous study that contradicts a common practice, with code」，但这一句在 search-rec 实际没有放进过任何一篇

- **标签**：F（推荐系统），score 0.64，`star_candidate` false。cats 只有 cs.IR；comment「Accepted at CIKM 2026 (Full Research Paper). Code: https://github.com/Nishikata97/CollisionGenRec」（回顾入库拿到的是最新版本，当天的 v1 不一定有录用信息）；`code` 字段有 github 链接。`affiliation` 为空。summary_zh「发现语义ID碰撞使SID级Hit@10最多虚高103.36%，提出碰撞修正评测与零碰撞重分配」，写了关键数字，没写「排名会翻转」。
- **规则版本**：新规则（search-rec v7，#158）。
- **排名**：打了标签 52 篇，相关 43 篇，本篇第 12；0.64 有 5 篇（PIMCQG、Selective Test-Time Compute Scaling、Unveil、QGS in Quark、本篇），同分按池子顺序本篇在第 921 位，排最后，但切线是 0.52，不影响入选。本批 13 个不同分数。各方向最高分：F 0.72（10 篇）、C 0.68（3 篇）、A / B / D 0.66、G 0.64、H 0.62、E 0.55。本批没有 `star_candidate`，最高 0.72（Context Features Are Cheap），`star hints` 为空。
- **热度**：历史批次，`src` 只有 `arxiv`，没有热度数据。
- **诊断**：
  - 摘要能计分的：一个影响整条研究线的评测问题，带具体数字（「collision rates reach 30.52%, and SID-level Hit@10 is inflated by up to 103.36% relative to item-level Hit@10」）；规模是「four datasets and five representative SID tokenizers」；结论直接否定已发表的比较（「large enough to flip pairwise tokenizer comparisons … calls into question the reliability of SID-level rankings reported in prior work」）；修正方法（CCE、ZCR）；代码；CIKM 录用（评分表权重项里明写「strong venue acceptance in comment」）。
  - 对照评分表：0.70–0.84 档的第二种 Typical paper 是「a rigorous study that contradicts a common practice, with code or models released」，本篇每一项都对得上；权重项「findings that change common beliefs」「strong venue acceptance」也都有。按字面应该在 0.70 以上，0.64 偏低。
  - 跨批次看，这一句在 search-rec 没有被执行过：48 个现行规则池子里，按关键词粗筛再人工挑出以评测、复现或分析为主要贡献、结论和通行做法或已发表结果相反的 search-rec 论文 12 篇，分数全在 0.60–0.66，没有一篇到 0.70：
    - 0.66：Revisiting RaBitQ and TurboQuant（「several reported runtime and recall results in the TurboQuant paper could not be reproduced」）、On the Robustness of LLM-Based Dense Retrievers、Rethinking Agentic Search with Pi-Serini、Revisiting Text Ranking in Deep Research（SIGIR 2026）；
    - 0.64：本篇、How Well Does Generative Recommendation Generalize?；
    - 0.62：Are LLM-Based Retrievers Worth Their Cost?（SIGIR 2026，有代码）；
    - 0.60：Do Reasoning Models Enhance Embedding Models?、Training-Induced Bias Toward LLM-Generated Content（ECIR 2026）、Benchmark Leakage Trap（有代码）、Retrieval or Representation?、Lost in Decoding?（SIGIR 2026 复现）。
    - 同一时期方法论文过 0.70 的很多（48 个池子 ≥0.70 的 search-rec 论文 42 篇），分析论文 0 篇。这和原因 10 在 LLM 看到的情况一样：0.70–0.84 档写了「推翻通行看法的严谨研究」，agent 实际只按方法论文的证据（线上、规模、榜单名次）给高分。
- **对比**：
  - 2605.27450 Context Features Are Cheap（同批，F，0.72，本批第 1）：生产排序模型上的数字（「increases per-pod throughput by 87.5% (a 47% reduction in peak pod count)」），没有平台名、没有代码、没有会议，高本篇 0.08。
  - 2605.25749 DeGRe（同批，C，0.68）：「Accepted to KDD 2026 ADS Track (Oral). Best Paper Award Honorable Mention」，部署在 Taobao Flash Shopping，但没有线上数字（「significantly improving online recommendations」）。会议信息比本篇强，只高 0.04，说明录用信息在 search-rec 也没有起多大作用。
  - 2604.19528 Revisiting RaBitQ and TurboQuant（2026-04-21，G，0.66）：同为否定已发表结果的评测，没有数字和代码，比本篇还高 0.02。
- **建议**：
  1. （可选，S13）search-rec 的 0.70–0.84 档把「a rigorous study that contradicts a common practice」写具体：「以评测、复现或分析为主要贡献的研究，用具体数字说明一种通行的评测方式或已发表的结论不成立（如指标虚高、方法排名翻转、结果无法复现），覆盖 3 个以上数据集或 3 个以上代表方法，并发布代码：0.72–0.78」。
     - 误伤检查（48 个现行规则池子，上面 12 篇分析论文）：命中本篇（四个条件都有）；Pi-Serini 算边缘命中（有数字和代码，结论是 BM25 够用，但只有一个榜单，「outperforming released search agents」没说几个）。其余 10 篇不命中：How Well Does GR Generalize、Do Reasoning Models Enhance、Training-Induced Bias、Retrieval or Representation、Revisiting Text Ranking 没有数字也没有代码；Revisiting RaBitQ、Lost in Decoding 没写代码；Robustness、Are LLM-Based Retrievers Worth Their Cost、Benchmark Leakage Trap 有代码但摘要没有一个能说明「通行做法有误」的数字。所以这条规则改变 1–2 篇的分数：本篇从第 12 升到第 1 或第 2（本批最高 0.72），Pi-Serini 在 2026-05-13 从第 4 升到第 1（本批最高 0.68）。两篇本来都在前 20，入选名单不变，只多出 `star hints`。
     - 价值有限：读者更看重工业论文，这类评测论文进了刊之后主会话可以按 ⭐ 标准选（前提满足；「reproducible or open-source」和「a finding that changes common beliefs」两条都有）。优先级低于修订 S12。
  2. 不改分数也可以：本篇在前 20 里，主会话可以直接按 ⭐ 标准选它。

### 2606.00422 UniPinRec: Unifying Generative Retrieval and Ranking at Pinterest Scale（批次 2026-06-01）——打分正确

- **标签**：F（推荐系统），score 0.80，`star_candidate` true，star_why「Pinterest 上线，检索排序统一，线上有提升」。cats 为 cs.IR（主）、cs.LG；comment 为空；没有代码；`affiliation` 为「Pinterest」。summary_zh 写全了三个线上数字。
- **排名**：打了 search-rec 标签 59 篇，相关 54 篇，本篇第 1，0.80 只有它一篇，也是本批唯一的 `star_candidate`；第 2 名是 2606.01396 Quantizing Intent（0.70）。14 个不同分数，切线 0.52。日常运行中 06-01（周一）会和同一周的其他批次合成一期，那些批次没有论文池，无法核对，但 0.80 在已分析的 search-rec 池子里都是第 1 的水平。
- **摘要写了哪几项**（检验原因 1 的 search-rec 一条）：具名平台（「deployed in the Pinterest core surfaces」，标题里也有 Pinterest）；线上数字（「approximately +1% online engagement lift while cutting end-to-end serving latency by 11.1% and lifting QPS by 63.6%」）。没有参数量，没有用户规模，没有代码，没有会议。
- **对比**（同批的工业论文）：
  - 2606.01396 Quantizing Intent（F，0.70）：只有离线 AUC 数字和「a large-scale industrial ads ranking system」，平台没具名，没有线上 A/B。
  - 2606.01111 LeAP（F，0.55）：「deployed in a large-scale industrial search ranking model with over a billion daily requests and a 2TB model parameter scale」，用户规模和参数规模都写了，平台没具名，没有线上指标，0.55。
  - 2606.00282 SCALR（F，0.52）：「statistically significant improvements in online A/B tests on an industrial recommendation platform」，平台没具名，没有数字。

### 2606.25147 TokenMinds: Pretrained User Tokens and Embeddings for User Understanding in Large Recommender Systems（批次 2026-06-24）——打分正确

- **标签**：F，score 0.78，`star_candidate` true，star_why「YouTube 十亿用户线上 A/B，SID 用户 token」。cats 为 cs.IR（主）、cs.AI、cs.LG；comment 为空；没有代码；`affiliation` 为「YouTube」。summary_zh「编码器输出用户 embedding，解码器生成 SID 用户 token，YouTube 线上 A/B 验证」，没写 50% / 31% 的算力节省。
- **排名**：打了标签 29 篇，相关 27 篇，本篇第 1；第 2 名 2606.25496 Recommendation as Generation（0.77）也是 `star_candidate`。13 个不同分数，切线 0.50。日常运行中 06-24（周三）和同一周较早的批次合成一期，那些批次没有论文池。
- **摘要写了哪几项**：具名平台（「live A/B experiments across YouTube's primary ranking surfaces」）；用户规模（「serving billions of users」）；效率数字（「cutting upstream training and serving compute by 50% and 31%」）。线上效果没有数字，只有「together outperform the previous-generation, non-LLM user model in production」。没有参数量，没有代码，没有会议。摘要里的「extends the PLUM framework」也能让人认出出处。
- **对比**：
  - 2606.25496 Recommendation as Generation（同批，F，0.77）：平台没具名，写了用户规模（「over 400 million daily active users」）和线上数字（「up to 1.87% ad revenue improvement」）。和本篇几乎同分，两篇的证据组合正好互补：本篇有具名平台、没有线上数字，它有线上数字、没有具名平台。
  - 2606.25237 Extreme Meta-Classification（同批，B，0.67）：「on an online A/B test in a large-scale ad retrieval task in a major search engine, IRENE improved the ad click-through rate by 4.2%」，有代码，comment 写着 KDD 2024。平台没具名；我推测「KDD 2024」让 agent 把它看成两年前的旧论文，依据是同样有线上数字和代码的方法论文在 search-rec 通常在 0.70 以上，但这一点无法从数据确认。

### 2606.31031 GenPage: Towards End-to-End Generative Homepage Construction at Netflix（批次 2026-06-30）——打分正确

- **标签**：F，score 0.82，`star_candidate` true，star_why「Netflix线上A/B验证的端到端生成式首页」。cats 只有 cs.IR；comment「Another version of the paper with a different author list was accepted at ACM RecSys 2026」（回顾入库拿到的是最新版本）；没有代码；`affiliation` 为「Netflix」。summary_zh 写了 20% 的延迟下降。
- **排名**：打了标签 20 篇，相关 20 篇，全部入选；本篇第 1，也是唯一的 `star_candidate`，第 2 名 GR2 Technical Report 只有 0.66。日常运行中 06-30（周二）和 06-29 合成一期（07-01 没有论文池）：合并后相关 53 篇，本篇仍是第 1，第 2 名是 06-29 的 POEM（0.66）。
- **摘要写了哪几项**：具名平台（标题和摘要都是 Netflix）；线上 A/B，但效果没有数字（「delivered a substantial lift on the core user engagement metric we use for launch decisions」），只有延迟数字（「reducing end-to-end serving latency by 20%」）；可复用的做法（预训练加 WBC / RL 后训练，冷启动、新鲜度、业务规则、服务效率的工程处理）；两个发现（「enriching the prompt yields a larger improvement than scaling model capacity」「RL post-training increases homepage diversity」）；comment 里的 RecSys 2026。没有参数量，没有用户规模，没有代码。
- **对比**：2606.31984 GR2 Technical Report（同批，F，0.66）：有离线数字（「+18.7% R@1, +7.1% R@3, and +9.6% N@3 over legacy baselines on industrial-scale traffic」）和一个反常识发现（SFT「collapses at industrial scale」），但平台没具名、没有线上 A/B。summary_zh「面向工业推荐重排阶段，用强化学习增强的 LLM 做重排」漏掉了全部数字和发现。

**3 篇高分论文对原因 1 的检验**：

| 论文 | 分数 | 参数量 | 用户规模 | 具名平台 | 线上效果数字 | 其他 |
|---|---|---|---|---|---|---|
| GenPage | 0.82 | 无 | 无 | Netflix | 无（只有延迟 −20%） | RecSys 2026 |
| UniPinRec | 0.80 | 无 | 无 | Pinterest | +1% 互动（另有延迟、QPS） | |
| TokenMinds | 0.78 | 无 | 数十亿用户 | YouTube | 无（只有算力 −50% / −31%） | |

三篇都没写参数量；分数最高的 GenPage 和第三的 TokenMinds 都没有线上效果的数字。三篇共有的只有「具名平台」和「线上 A/B 或主力场景部署」。但这两项也不够：同在这 4 个池子里，

- 2611.22597 COTTI（11-17，F，0.55）：「On Fliggy data」「A ten-day online experiment against the serving HDR model yields relative gains of 3.14% in conversion rate and 2.68% in revenue per mille」，具名平台加线上数字，0.55。它的 `affiliation` 为空，离线 AUC 只比基线高 0.0004（0.8127 对 0.8123）。我推测 agent 没把飞猪当作大平台，又按离线增益很小判成增量工作，依据是 Kunlun 一节看到的同一现象（`affiliation` 为空的论文，部署没有被当作证据）。
- 2611.22503 Yuanbao Search（11-17，A，0.74）：具名平台（`affiliation`「腾讯元宝」）、线上数字（「improves end to end answer quality by 8.52% over the online production baseline」）、KDD 2027，差 0.01 没到 0.75。
- 2606.01111 LeAP（06-01，F，0.55）：2TB 参数、十亿级日请求，平台没具名，0.55。

所以这 3 篇支持原因 1 的 search-rec 一条：参数量、用户规模、具名平台、线上数字单独都不能保证过 0.75。新增的一点是：本批 4 个池子里 ≥0.75 的 4 篇（含 Recommendation as Generation）都写了「具名的全球性平台」或「数亿级用户规模」之一，再加上线上 A/B；我推测平台的知名度在 agent 的判断里分量最大，但 SORT（AliExpress）0.74、GenFacet（京东）0.68、LLaTTE（Meta）0.72 是反例，下不了结论。

### 2611.22838 Better Rankers, Worse Retrievers: The Hidden Cost of RL Post-Training in Generative Recommendation（批次 2026-11-17）——第 2（2 篇 0.66 里靠池子顺序排前），按规则打分正确：摘要推翻了一种通行做法、覆盖 5 个数据集，但没有一个数字、没写代码；S13 救不了它

- **标签**：F（推荐系统），score 0.66，`star_candidate` false。cats 为 cs.IR（主）、cs.AI；comment 为空，没有录用信息；没有代码；`affiliation` 为空。summary_zh「发现 RL 后训练提升 top-K 准确率却降低召回，并用 rollout 外锚定损失修复」，写对了结论和修法，没写「五个数据集都如此」和原因（RL 把同类用户的下一个物品当负例）。
- **规则版本**：search-rec v7（#170，2026-12-01 08:47 UTC 合并，在 #82 之后）。11-17 是回顾批次，不是定时入库（`start_date` 是 11-23），拿到的是论文的最新版本，comment 仍为空。
- **排名**：打了标签 33 篇，相关 31 篇，12 个不同分数，切线 0.50。本批最高是 2611.22503 Yuanbao Search（A，0.74，不是 `star_candidate`），本批没有 `star_candidate`，`star hints` 为空。0.66 有两篇：本篇（池子第 130 位）和 2611.22788 IntentGR（B，第 531 位），同分按池子顺序本篇第 2。各方向最高分：A 0.74（1 篇）、B 0.66（4 篇）、F 0.66（8 篇，就是本篇）、E 0.58、H 0.58、G 0.56、C 0.55、D 0.50。本篇是 F 方向第一，靠方向名额也必然入选。日常运行中 11-17（周二）会和同一周的其他批次合成一期，那些批次没有论文池，无法核对。
- **热度**：热度快照从 11-26 开始，里面没有本篇，看不到它在 HF、HN 上的热度。
- **诊断**：
  - 摘要能计分的：一个针对通行做法的发现（「post-training them with reinforcement learning (RL) after supervised fine-tuning (SFT) has become standard practice」「RL post-training has a hidden cost: it improves accuracy at the top of the list … but, on all five datasets we study, lowers the recall of the candidate list」）；对原因的定位（「only one next item is logged per user, so RL treats every other candidate as wrong」）；一个简单的修法（「out-of-rollout anchoring, a single additional loss term」），并说在其他 RL 配置下也有效；还指出通行的评测只报前十个结果（「The gains are mostly reported on the first ten results, yet in deployment such models hand hundreds of candidates」）。
  - 缺的：没有一个数字（召回降多少、修法恢复多少都只写成「restores recall to the SFT level」）；没有数据集名；没有代码；没有会议；没有工业数据或线上验证。
  - 对照评分表：0.70–0.84 档的第二种 Typical paper 是「a rigorous study that contradicts a common practice, with code or models released」。本篇满足「contradicts a common practice」，但摘要没写代码；「rigorous」能依据的只有「five datasets」「controlled experiments」，没有数字。按「Score from what the abstract and comment actually state; evidence that is not stated (scale, baselines, release) counts as absent」，它落在 0.55–0.69 档，0.66 在这一档的顶部，**是规则的正确执行**。
  - 跨批次看，它和原因 10 记下的 search-rec 分析论文是同一类：48 个池子里 12 篇结论和通行做法相反的分析论文全在 0.60–0.66。新增的 4 个池子里同类论文 8 篇（本篇 0.66、NONSENSE 0.64、Masking Stale Observations 0.62、RAG in a Trenchcoat 0.58、Errpedia 0.52、Recall Before Rerank 0.52、Is GraphRAG Needed? 0.52、Thinking Harder 0.46），也没有一篇到 0.70，本篇是其中最高的。
  - 读者看重它，我推测是因为生成式推荐里 RL 后训练正在成为标配，本篇给出了一个所有人都会踩到的代价和一个一行损失的修法；这个判断要读全文才能确认，摘要里的证据只够 0.66。
- **对比**：
  - 2611.22353 NONSENSE（同批，B，0.64，「Accepted at EACL 2027」）：同为推翻一个通行假设（相似度高就是语义相关），覆盖「seven retrieval datasets and five single-vector retrievers」，同样没有数字和代码。有会议，分数低 0.02。
  - 2611.22788 IntentGR（同批，B，0.66，WSDM 2027 Findings，`affiliation`「AliExpress」）：方法论文，有数字（「improves Recall@10 by 8.11% and 11.96% over the strongest baseline」）和工业数据集，和本篇同分。
  - 2605.25330 SID 分词器评测（2026-05-25，F，0.64）：同为生成式推荐的评测问题，有具体数字、4 个数据集 × 5 个分词器、代码和 CIKM 录用，证据比本篇全，分数反而低 0.02。两篇的差距在打分的正常波动内，说明这一类论文在 search-rec 停在 0.60–0.66，和证据多少关系不大。
- **S13 能不能救回**：不能。S13 的四个条件是「以评测、复现或分析为主要贡献」「用具体数字说明通行评测方式或已发表结论不成立」「覆盖 3 个以上数据集或代表方法」「发布代码」。本篇满足第一、三条（5 个数据集），第二条只有定性说法、没有数字，第四条摘要没写。如果作者在摘要里写出召回下降的幅度并附上代码，它正是 S13 要的那类论文。
  - 要救回它得把 S13 的「具体数字」和「代码」两条都去掉。在这 4 个池子里，这样改会多出 NONSENSE、Masking Stale Observations、Recall Before Rerank、Thinking Harder、Is GraphRAG Needed?、RAG in a Trenchcoat、Chunking Methods 等 7 篇以上，其中 5 篇原分 0.46–0.58，会被抬到 0.72 以上、排进各自批次的前几名。我不建议这样放宽。
- **误伤检查（这 4 个池子）**：
  - **S13**：没有干净的命中，有两篇边缘命中，都是误报的风险：
    - 2611.22474 Errpedia（11-17，G，0.52，有代码）：「We evaluate 20 widely used library and database configurations and find that every tested configuration returns mathematically incorrect top-10 result sets on at least 1 applicable query」。是评测、覆盖 20 个配置、有数字、有代码，结论也针对一种通行做法（把精确 k-NN 当作评测 ANN 的 ground truth）。但数字只说明在专门构造的 1,616 个查询上错误存在，没有说明对 ANN 评测结论有多大影响。按 S13 的字面会从 0.52 升到 0.72 以上，成为本批第 2 或第 3。
    - 2611.23127 The Illusion of Grounding（11-17，search-rec E 0.48，vlm H 0.60，有代码）：4 个开源 VLM、有数字（「between 34.8% and 71.4% of the clean answers that are correct are abandoned when the document lies」），结论是干净输入上的准确率高估了 grounding。研究对象是 VLM 怎样权衡检索文本和图像，不是检索本身，search-rec 只给了 0.48。按 S13 的字面也会升到 0.72 以上。
    - 不命中：Masking Stale Observations（有代码、多个模型和检索器，但没有数字）、Recall Before Rerank（有代码，没有数字）、NONSENSE（没有数字和代码）、When Is 0.1% Enough?（有数字，没有代码，结论也不和通行做法相反）、RAG in a Trenchcoat（有数字，没写代码）、Thinking Harder、Is GraphRAG Needed?、Chunking Methods、Cited Web Sources audit、How Web Research Agents Interpret User Priorities（缺数字或代码）。
    - 4 个池子以外：06-29 的 2606.29947 Diagnosing and Mitigating Retrieval Bottlenecks in LLM-Based Cold-Start Recommendation（F，0.63）是干净的命中（检验「LLM 重排器能帮冷启动」这一假设，5 个领域，「standard single retrievers place the gold item in a 200-item pool only 4.6-22.9% of the time」，发布代码和数据）；它和 GenPage 在同一期，会从合并后的第 6 升到第 2。这不是误报。
    - 建议给 S13 加两处限定，挡掉上面两篇边缘命中：研究对象是检索、排序或推荐本身（⭐ 标准的前提也是这一条）；数字要说明对已发表结论或常用评测结果的影响大小（如指标虚高多少、排名是否翻转），只说明错误存在不算。这两处不影响 SID 分词器评测（「SID-level Hit@10 is inflated by up to 103.36%」「large enough to flip pairwise tokenizer comparisons」）和 2606.29947 的命中。
  - **S12（修订后）**：4 个池子里 search-rec 相关论文的摘要没有一篇提到「scaling law」「power-law」或测出推荐模型的缩放规律（整池按「recommend / retriev / search / rank」加缩放规律字样查，只命中 5 篇 LLM 或不相关的论文）。GenPage 写的是「enriching the prompt yields a larger improvement than scaling model capacity」，不是缩放规律，不命中。原版和修订版的 S12 在这 4 个池子都是 0 命中，不改变任何分数。
- **建议**：不改规则。本篇在日常运行中必然入选（第 2，F 方向第一）。按 ⭐ 标准，前提（核心推荐问题）满足，「a finding that changes common beliefs」满足，「complete, reproducible or open-source method」要读全文看有没有代码，主会话可以直接选它；本批 `star hints` 为空，按 CLAUDE.md 这时通常最多给 1 篇 ⭐，选了要在 PR 描述里说明它凭什么够格。入库层面这类论文靠回顾刊的 `--must` 和读者 boost。

### 2607.15591 RecGPT-V3 Technical Report（批次 2026-07-17）——打分正确

- **标签**：search-rec F（推荐系统），score 0.80，`star_candidate` true，star_why「淘宝线上A/B验证的LLM推荐生产系统报告」。只有 search-rec 标签，没有 llm 标签。cats 只有 cs.IR；comment「Technique Report」；`code` 为空；`affiliation` 为「淘宝」。summary_zh「淘宝有状态混合模态推荐器，记忆中枢省55.8%用户建模计算，线上GMV提升3.97%」，写了结论和关键数字。
- **规则版本**：search-rec v7（#202）。
- **排名**：search-rec 标签 12 篇、相关 9 篇，第 1（单独 0.80），本批唯一的 `star_candidate`；第 2 名是 2607.15730 RECAP（F，0.70）。search-rec 周三、周日出刊，07-17（周五）和 07-16 合成一期，两个池子相关共 21 篇，上限 20，本篇仍是第 1。
- **热度**：历史批次，`src` 只有 `arxiv`。
- **摘要写了哪几项**（检验原因 1 的 search-rec 一条）：具名平台和线上 A/B 数字（「Deployed in Taobao's "Guess What You Like" feed, RecGPT-V3 achieves consistent gains in large-scale online A/B tests: IPV +1.28%, CTR +1.00%, TC +1.97%, GMV +3.97%」），系统一侧的数字（「cutting user-modeling computation by 55.8%」「lowering output token cost by 200x」「cutting end-to-end serving resource consumption by 52.4%」），系列来历（「RecGPT-V1 pioneered this paradigm on Taobao … both are deployed in production」）。没有参数量、用户规模、代码和会议。对上 0.70–0.84 档的「online A/B or real-log validation at scale」，接近 0.85 档的「A production system at a major platform with online A/B results」，但没有「enough detail to reproduce」。
- **对比**（07-16、07-17 合成一期里的工业论文）：
  - 2607.14331 Long-History User Transformers for Real-Time Ad Ranking（07-16，F，0.70，`affiliation` Yandex）：「In production A/B experiments, the system improves the primary ranking metric by +2.77% in search advertising and +2.1% on the Yandex Advertising Network」。具名平台加线上数字，0.70。
  - 2607.15730 RECAP（07-17，F，0.70，RecSys 2026，`affiliation` 快手）：「A seven-day online A/B test further shows a statistically significant 0.139% improvement in average application usage time per user」。具名平台、线上数字和会议，0.70。
  - 三篇都是具名平台加线上数字，分数 0.70–0.80。原因 1 的「能不能过 0.75 不由某一项证据决定」仍然成立；本篇多出来的是四个线上指标、三个系统一侧的数字和已部署的前两代，我推测系列来历起了作用，依据是 star_why 用了「生产系统报告」的说法。
- **S3**：本篇是部署在具名大规模产品里的 LLM 推荐模型，有随机线上 A/B 数字，形式上接近 llm 的 S3。但 llm.md 的相关性定义把「merely *use* an LLM as a tool for a domain application」划为 FALSE，本篇的贡献在推荐系统，不打 llm 标签合乎规则，S3 不适用。
- **建议**：不改。

## VLM（`vlm`）

本期相关论文 142 篇（打了 vlm 标签的 326 篇）。分数分布：0.65 两篇、0.60 五篇、0.55 十九篇、0.50 七十三篇、0.45 四十三篇。按分数排第 20 名是 0.55，0.55 的 19 篇占第 8–26 名，切线落在这 19 篇中间。除 A 以外各方向最高 0.65（B）。

### 2611.34813 Solve Vision with Code（批次 2026-11-25）——研究对象跨在 VLM 和 Diffusion 之间，结论没被当成发现计分；热度晚到一天，没赶上出刊

- **标签**：只有 vlm，B（多模态推理），score 0.50，`star_candidate` false。cats 为 cs.CV、cs.AI、cs.LG、cs.MM，comment 为空，没有代码链接，`affiliation` 为空（精读时从 PDF 读出 UCL、NTU、CMU、Berkeley 等 8 家，摘要里没有）。没有 diffusion 和 llm 标签。
- **排名**：相关 142 篇中第 83（按分数：26 篇高于 0.50；0.50 有 73 篇并列，它排第 56）。切线 0.55，差一档。B 方向 24 篇里有 6 篇高于它。
- **热度**：出刊用的快照（11-26）里没有它。HF Daily 上它的日期是 11-27，11-27 快照 31 赞，11-29 快照 71 赞，11-30 快照 73 赞（窗口内 495 篇 HF 论文里第 19）。热点榜：11-27 HF 榜第 5（+31），保送 `shown`；11-29 HF 榜第 1（+40），被选为当天 HF 榜的 ⭐，保送成 ⭐。这是本次五篇里热度最实在的一篇：两次快照都在涨，总数在前 4%。
- **诊断**：
  - 摘要的主要结论是一个和流行看法相反的对照实验：「Whether this native route is in fact the more reliable path to visual reasoning has not been tested against a symbolic alternative under the same conditions」，在相同输入、相同评测器下，「Three closed-model agents … score 0.923, 0.894 and 0.893, each more than 0.22 above the strongest video model」，并覆盖「23 runnable open-weight models」。结论写得很直接：「program synthesis is currently a substantially more reliable route to visual reasoning than video generation」。v1 的权重项里有「belief-changing findings」，但 0.50 说明它没被计分。
  - 我推测原因是研究对象不在 VLM 的核心：被比较的两方是**视频生成模型**和**编码 Agent**，都不是 VLM。VLM scope 写的是「models that understand vision … together with language」，这篇在 vlm 里只能算边缘，于是落到 v1 的「solid ≈0.5–0.7」最低一端。真正以视频生成模型为评测对象的是 Diffusion 主题（scope：「evaluation and safety of generation」），但它没有打 diffusion 标签。同批次的 2611.26389 ViDecide（教视频扩散模型做逐步推理）就打了 diffusion B 0.55，没有 vlm 标签。两篇研究的是同一个问题（视频模型当推理器），一篇只进 vlm、一篇只进 diffusion。
  - summary_zh 只写了「对比视频生成模型与编码 Agent 在视觉推理任务上的表现」，没有写结论和数字。我推测打标签的 agent 把它读成了一个对比评测，而没有注意到结论本身，依据是同批次分数高的论文 summary_zh 都写了具体发现（见下面的对比）。2608.09867 的 summary_zh 也漏掉了最强的证据，这是第二次看到这个现象。
  - 按现行分档表重打，我估计也很难超过 0.69：VLM 0.85 一档要求「a diagnosis of how VLMs fail」并「comes with released data and code」，这篇的对象不是 VLM，也没写发布；0.45–0.54 一档的「a single-dataset … tweak」会被套到「只在 VBVR-Pro-Bench 一个基准上」。现行表衡量证据的广度看基准个数，不看被测模型个数（这篇测了 3 个闭源 Agent、23 个开源模型和多个视频模型）。
- **对比（同期排在它前面的）**：
  - 2611.28665 Seeing Right, Writing Wrong（B，0.65，本期最高分之一）：同是「诊断模型哪里出错」的分析论文。「Studying 15 open VLMs (2B-38B) and six frontier closed models」「We open-sourced all our datasets and code」，comment 写「46 pages, 7 figures, 46 tables」。研究对象正是 VLM，又有发布，所以 v1 下给到 0.65。summary_zh 写出了发现（「答案随所写关系而非图像」）。
  - 2611.28684 Rethinking Visual Token Retention（B，0.55）：注意力分析加因果干预，「remove up to 59% of tokens … while incurring only a very small performance drop」。没有代码、模型规模只写「multiple model scales」，证据比 2611.34813 少，但对象是 VLM 的视觉 token，高一档。
  - 2611.30193 Visual-RFT++（B，0.55）：一个训练框架，comment 里有代码链接，给了一串提升数字（「+24.3 percentage points」等）。属于评分表默认看重的「方法 + 开源」。
- **如果出刊晚一天**：用 11-27 快照（31 赞）重算，它的热度加分是 0.114，排名升到第 13，会直接进 `shown`；用 11-29 快照会排第 11。11-25 这一期的出刊在 11-27 凌晨，而 11-25 批次的论文在 HF Daily 上的日期是 11-27（感恩节前后，11-27 当天 HF 只有 22 篇），热度晚于出刊。热点保送把它补了回来，这个机制起了作用。
- **建议**：
  1. 在 `prompts/classify.md` 加一句：「论文的主要实验以某个主题的模型为评测对象（例如把视频生成模型当视觉推理器来评测），也给那个主题打标签」。
     - 误伤检查（11-23 至 11-25 三个池子）：摘要提到视频 / 图像生成模型（video generator、Veo、Sora、text-to-image model 等）却没有 diffusion 标签的论文有 11 篇。其中把生成模型当工具或组件用的有 10 篇（Wrist-Camera Video Diffusion、SANA-Robot、G0.7 等机器人策略，StudioBench 评测的是 MLLM Agent，Plausible Is Not Proven 里的「VEO」是作者自己的系统名），按「以生成模型为评测对象」只有本篇命中。这条规则在这一期只多打 1 个标签。
  2. 在 summary_zh 的要求里加一句「有结论的论文写结论和关键数字，不只写做了什么」。这一条不改分数，但我推测能让 agent 在写摘要时注意到结论，再据此打分。这是推测，没有数据验证。

## Diffusion（`diffusion`）

本期相关论文 143 篇（打了 diffusion 标签的 281 篇）。分数分布：0.70 一篇、0.65 三篇、0.62 一篇、0.60 十四篇、0.55 二十九篇、0.50 五十二篇、0.45 四十三篇。按分数排第 20 名是 0.55（0.55 的第一篇）。G（评测与安全）方向 13 篇相关，最高 0.55；B（视频生成）29 篇相关，最高 0.60。

### 2611.34457 ProxyGenBench（批次 2026-11-25）——打分符合规则，摘要没有给出能计分的证据

- **标签**：diffusion G（评测与安全），score 0.45，`star_candidate` false。cats 为 cs.CV、cs.AI，comment 为空，没有代码链接，`affiliation` 为空。
- **排名**：相关 143 篇中第 130（100 篇高于 0.45；0.45 有 43 篇并列，它排第 30）。切线 0.55，差两档。
- **热度**：出刊时没有。HF Daily 日期 11-27，三次快照 36、37、37 赞，之后基本不涨。11-27 HF 榜第 4（+36），保送 `shown`。37 赞在窗口内 495 篇里排第 60（中位数 8 赞，第 75 百分位 19 赞），属于中等偏上，只在一天里有关注。
- **诊断**：
  - 摘要的规模是「312 evaluation cases from 60 scenes across three scene tasks」，评测「five video generators」，没有写发布基准或代码。结论都是定性的：「proxies improve spatiotemporal control, but greater proxy detail can coincide with poorer completion, while strong structural adherence does not ensure correct binding」，没有一个数字。
  - v1 的权重项是「Rigour and scale, open release, major-lab model reports, strong human/automatic evaluation, belief-changing findings」，这篇只有「verified, case-specific checklists」算得上评测设计，其他各项都没有。现行表的「evidence that is not stated (scale, baselines, release) counts as absent」和 0.45–0.54 一档的「small-scale or single-dataset evaluation」也给出同样的位置。0.45 是规则的正确执行。
- **对比（同期排在它前面的同方向论文）**：
  - 2611.32431 NRG-Twins（G，0.55，G 方向最高）：用真实片段和生成片段配对得到逐像素的刚性违例标签，comment 写「35 pages … 15 figures, 32 tables」，摘要说明了数据从哪里来、能做奖励和引导。
  - 2611.29184 PhyCoVE（G，0.50，靠方向名额加热度加分 0.08 进了 `shown`）：同是视频基准，规模更大（「533 cases on 110 source videos」「seven open-source and commercial video editing models」），还验证了指标和人类偏好一致（「ranks them nearly as human preference does」），并给出量化结论「even the best model reproduces only about one seventh of the physical change」。比 ProxyGenBench 多出的正是数字和指标验证，高 0.05。
- **建议**：不改打分规则。它的问题是摘要没有写出证据，按现行规则仍是 0.45–0.54。即使出刊时已有 11-27 的热度（36 赞，加分 0.121，排名 0.571），重算后也只排第 28，进不了前 20。

### 2611.34290 StateWeaver（批次 2026-11-25）——打分符合规则，摘要里没有一个数字

- **标签**：diffusion B（视频生成），score 0.45，`star_candidate` false。cats 为 cs.CV、cs.AI，comment 为空，没有代码链接，`affiliation` 为空。
- **排名**：相关 143 篇中第 132（0.45 的 43 篇里排第 32）。切线 0.55，差两档。
- **热度**：出刊时没有。HF Daily 日期 11-27，三次快照 24、29、30 赞（窗口内第 75）。11-27 HF 榜第 6（+24），保送 `shown`。
- **诊断**：
  - 摘要描述了机制（「Active States and Hierarchical Collaboration」），结果只有一句「Across multiple benchmarks, StateWeaver outperforms existing methods」：没有写哪些基准、比哪些方法、提升多少，底层用的是哪个生成模型也没写。按「Score from what the abstract and comment actually state」，规模、基线、发布都算没有。
  - 它属于「在现成视频生成模型外面加 Agent 工作流」这一类。同期这一类论文的分数是 0.35–0.50：ReVAgent 0.35、PoVi 0.40、Loupe 0.40、CineAct 0.50、PSC-Gen 0.50。agent 对这一类的打分是一致的，StateWeaver 在其中不算被压低。
- **对比（同期排在它前面的）**：
  - 2611.34907 Agentic LongLive（B，0.55，NVIDIA）：同样是用 Agent 记忆保持长视频一致，摘要给了新基准的规模（「25 stories (857 shots)」）、相对基座的提升（「persistent-state accuracy … by 26.3 points, protagonist identity by 44.9」）和开销（「about 1% extra generation time on H100」「34.3 FPS」）。同一个问题，证据写全了，高 0.10。
  - 2611.31239 Lyris（B，0.60，NVIDIA）：长视频生成，「walkthroughs of over three minutes and 50 meters from a single photo」，「reducing camera error by 3.8x and improving consistency upon return by 22%」，四个数据集。
- **建议**：不改打分规则。用 11-27 或 11-29 的热度重算，排名 0.551–0.561，排第 32，仍进不了前 20。

## Embodied AI（`embodied`）

本期相关论文 211 篇（打了 embodied 标签的 379 篇）。分数分布：0.80 一篇、0.65 四篇、0.60 十六篇、0.55 四十八篇、0.50 九十九篇、0.45 四十三篇；低于 `min_score` 的 0.40 有 67 篇。按分数排第 20 名是 0.60，0.60 的 16 篇占第 6–21 名。三个主题里这一期切线最高。

### 2611.32238 Boundary-Aware Policy Learning（批次 2026-11-24）——打分符合规则；HF +7 不足以说明重要，是保送门槛的问题

- **标签**：embodied B（操作），score 0.45，`star_candidate` false。cats 为 cs.RO、cs.AI，comment 为空，没有代码链接，`affiliation` 为空。
- **排名**：相关 211 篇中第 192（168 篇高于 0.45；0.45 的 43 篇里排第 24）。切线 0.60，差三档。
- **热度**：出刊时没有。HF Daily 日期 11-27，三次快照 7、8、8 赞。8 赞是窗口内 HF 论文的中位数（495 篇里排第 237，有 19 篇同为 8 赞）。11-27 HF 榜第 10（+7），保送 `shown`。
- **诊断**：
  - 评测只在「RoboTwin 2.0 and RoboDojo」上做。RoboTwin 2.0 是仿真基准；RoboDojo 在同批次 2611.30101 的摘要里写作「RoboDojo-Sim」，我推测这里也是仿真。摘要里没有真机实验，也没有发布。
  - v1 的打分说明写的是「Simulation-only narrow tweaks ≈0.2–0.4」，现行表 0.45–0.54 一档的 Typical paper 是「Simulation only, one or two tasks, or weak baselines」。0.45 已经在 v1 区间之上，按现行表也在本档。数字本身不弱（「outperforms the strongest baseline by over 26 percentage points, reaching 98.4% success」），但评分表把真机放在第一位，仿真结果再高也上不去。
  - 同类的「Agent 编排策略」论文分数相近：2611.30111 RoboThink（A，0.40，主要结果在 LIBERO 仿真上，用 Claude Opus 5.5 当 Agent）、2611.31201 Embo-Harness（A，0.45）、2611.32016 RoboHarness-RL（B，0.55，同样只在 RoboTwin 2.0 和 LIBERO-Pro 上，但给了具体模型 Qwen3.5-9B 和泛化到未见场景的结果）。这一类的打分是一致的。
- **对比（同期排在它前面的同方向论文）**：
  - 2611.33144 PyRUA-Dex（B，0.55，加热度 0.13 后排第 5）：仿真 SOTA 之外有真机（「a bimanual platform with two 22-DoF hands … play piano, write calligraphy」）。
  - 2611.30495 DexDuet（B，0.55）：「four benchmarks spanning three simulators and five robot embodiments」，并发布代码。
  - 2611.31079 Wrist-Camera Video Diffusion as Generalizable Robot Policies（B，0.60）：B 方向最高分之一。
- **热度够不够说明重要**：不够。7 赞是 HF 上一篇普通论文的量。它能上榜是因为 11-27 这块榜的条件很弱：快照间隔只有 9.6 小时（11-27 01:43 到 11:19 ET），当天 HF Daily 只有 22 篇（其他日子 40–73 篇），榜上第 9、10 名都只有 +7。`hot.py` 对 HF 榜的最低新增是 1（`board("hf", snaps, cfg, 1)`），而 HN 有 `hn_min_points` 10，所以 HF 榜前 10 总能凑满，排在后面的就是这种量级。这是保送规则的问题，不是打分的问题，见文末。
- **建议**：不改打分规则。

### 2611.29897 Motion Mamba 2.0（批次 2026-11-23，11-25 池子里有一份 HF 补充）——0.40 低于 `min_score`；它是窗口内 HF 点赞最多的论文，但热度加分只给相关论文，且上限 0.15 抬不过切线

- **标签**：两份记录都是 embodied G（人形与全身控制），score 0.40，`star_candidate` false。11-23 池子里 `src` 是 `arxiv`，11-25 池子里 `src` 是 `hf`（HF 热门补充），两次是分开打的标签，分数相同。cats 为 cs.RO、cs.CV，comment 有代码和主页链接（「Code: https://github.com/AIGeeksGroup/MotionMamba2.0」），`affiliation` 为空。没有 diffusion 标签。
- **排名**：0.40 低于 `min_score` 0.45，不算相关，放在「未收录」。本期打了 embodied 标签、分数 0.40 的有 67 篇。
- **热度**：HF Daily 日期 11-24。出刊用的 11-26 快照里已经有 224 赞，之后 226、231、232，**在四次快照里都是全部 HF 论文的第 1**（11-26 快照第 2 名是 168）。所以出刊时信号已经在，而且很强。热点榜看的是新增：11-27 榜它只 +2（第 16）；11-29 榜 +5，排第 10，保送 `shown`；11-30 榜它 +1，因为连续三次快照都有新增、累计最高，成为连续上榜的那一行（`reign`，「连续 4 天」）排在第 1，并被记为当天 HF 榜的 ⭐（`picked.hf`）。这次 ⭐ 保送还没有执行（`data/boosts.jsonl` 里没有），按 `hot.py` 的代码，下次保送任务会以「HF +1」把它升为 ⭐。
- **诊断**：
  - 摘要的开头把它放在动画和机器人之间：「Long-horizon, real-time controllable motion generation is essential for interactive animation and humanoid robotics」。主要的定量评测都在动作生成的数据集上（「retargeted HiPHI」「BONES Seed and retargeted HumanML3D」），第二个贡献是推理工程（「CUDA Graph replay, fused kernels」「from 1685.35 to 276.14 ms」）。真机部分是「extensive real-world evaluation on the Unitree G1, demonstrating sequential text-guided action composition, expressive motion, and interactive locomotion」，用的词是「demonstrating」，没有成功率、没有对比基线。
  - embodied v1 的权重项是「Real-robot experiments at meaningful scale, many tasks, strong baselines, open models/data/hardware」。它有代码，有真机，但真机没有量化结果和基线，主要证据在动画数据集上。我推测 agent 把它看成「动作生成论文顺带上了机器人」，依据是两份 summary_zh 都只写动作生成（「基于 Mamba 的根-躯干扩散架构，实现长程实时可控动作生成」），没有提 G1。
  - 相关性也在两个主题之间：同期的文本生成动作论文（MotionODE、MMotion、Back to Raw Motion 等）大多打的是 diffusion C 0.30–0.38，或者不打标签；这篇打了 embodied 没打 diffusion。动作生成既不完全是 Diffusion 的「visual generative modelling」，也不完全是 Embodied 的「learning-based embodied agents」，两边都给低分。
  - 按现行表重打，我估计在 0.45–0.54：它够不上 0.55–0.69 一档的「real-robot results on a handful of tasks」（没有量化的真机结果），但也不是「Simulation only」。即使到 0.50，也离切线 0.60 很远。
- **为什么热度没有救它**：
  - `select.py` 先按 `score ≥ min_score` 过滤，再给剩下的论文加热度，0.40 的论文拿不到加分。
  - 即使改成先加热度再过滤，224 赞的加分按公式是 0.22，被上限截到 0.15，排名 0.55；而这一期按排名补名额的论文都在 0.60 以上，它仍然进不了前 20（我按 11-26 快照重算过）。热度加分的上限设计成「小的加分」，对窗口内最热的论文也只值一档。
  - 热点榜按新增排，它的热度在第一次快照（11-26）之前就已经涨完，所以在榜上只表现为 +2、+5、+1。它被保送的理由（「HF +5」「HF +1」）都不是它真正热的证据，真正的证据是累计 232 赞。
- **对比（同期排在它前面的同方向论文）**：
  - 2611.29277 ζ0（G，0.55）：人形控制，真机结果是量化的（「On six real-world tasks, it reaches 78.3% and 85.0%, gains of 16.7 and 10.0 points」），基于 GR00T N1.7 和 Ψ0 有强基线，comment 写「Code & Data」。
  - 2611.30449 CHAMP（G，0.55）：人形移动操作，有真机。
  - 2611.30077 PushMimic（G，0.45）：人形推箱子，有真机，没有代码。比 Motion Mamba 高一档，我推测是因为它的研究对象明确是机器人技能，而不是动作生成。
- **建议**：打分规则不改，这篇按现行表也不会进前 20。要让它这类论文进刊，需要改出刊的热度规则，而不是改分数。
  - 在 `select.py` 里加一条：出刊时本主题有标签（不论分数）且 HF 累计点赞 ≥ 100 的本批 arXiv 论文直接进 `shown`，和 `--must` 一样处理。
  - 误伤检查（三期，按出刊时的 11-26 快照）：HF ≥ 100 且有这三个主题标签的论文有 5 篇。vlm 的 2611.28947 Don't Sleep, Keep Watch（103 赞）本来就在 `shown`；diffusion 没有；embodied 会多进 4 篇：本篇（224）、2611.30989 WorldLeague（137，H 0.45，60 个仿真任务的基准）、2611.34849 Real2SimLab（108，D 0.40，Real-to-Sim 统一平台）、2611.31201 Embo-Harness（106，A 0.45，前沿模型当策略的 harness 研究）。后三篇在热点榜上从没进过前 10（它们的热度同样在第一次快照前就涨完了），读者也没有保送过，所以无法判断读者是否认为它们重要。这条规则会挤掉 embodied 当期 4 篇 0.60 左右的论文，代价不小；如果只想救 Motion Mamba 这种量级，可以把门槛提到 200 赞，三期只命中本篇。

## 热点保送的门槛（`hot.py`，和打分分开）

- **热度量级**：五篇的 HF 累计赞数是 232、73、37、30、8（11-30 快照，窗口内 495 篇 HF 论文的中位数 8、第 75 百分位 19，每天 HF Daily 约 40–70 篇）。73 和 232 是明确的关注；37、30 是中等；8 是一篇普通论文的量。保送时引用的新增 +5（Motion Mamba）和 +7（Boundary-Aware）都不能说明重要；Motion Mamba 真正的信号在累计数里，榜单看不到。
- **问题一：HF 榜没有最低新增。** HN 榜要求新增 ≥ 10（`heat.hn_min_points`），HF 榜是 1，所以前 10 总会凑满；快照间隔短（11-26 到 11-27 只有 9.6 小时）或当天 HF Daily 论文少（11-27 只有 22 篇）时，前 10 的后几名只有 +5、+7。建议给 HF 也加一个最低新增，例如 `heat.hf_min_upvotes` = 15，凑不满就少显示，和 HN 一样。
  - 误伤检查（11-27、11-29、11-30 三块 HF 榜）：已执行的 HF 保送有 7 个（34051 ⭐ +124、34457 +36、34813 +31、34290 +24、32238 +7、34813 ⭐ +40、29897 +5），加上待执行的 29897 ⭐（+1）。门槛 15 去掉的正好是 +7、+5、+1 三个，其余 5 个保留；门槛提到 25 会多去掉 StateWeaver（+24）。上榜的行数：11-27 榜剩 8 行，11-29 榜剩 4 行，11-30 榜只少了 `reign` 那一行。
- **问题二：连续上榜的那一行可以拿 ⭐。** `reign` 只要求最近 3 次快照都有新增，+1 也算；它排在第 1 行，于是在 11-30 拿到了当天 HF 榜的 ⭐，理由是「HF +1」。建议 ⭐ 只从按新增排的行里选，`reign` 行不参与（它仍然可以显示）。按 `place()` 的结果，11-30 榜去掉 `reign` 后 ⭐ 会落到 2611.32172 MediaStormBench-CameraLog（vlm，+50）；如果同时加上门槛 15，`reign` 行本身就不会出现（新增 +1 不够），结果相同。
- **问题三：在第一次快照之前就涨完的论文，榜上永远看不到。** Motion Mamba（224）、WorldLeague（137）、Real2SimLab（108）、Embo-Harness（106）在 11-26 快照里已经是累计前 10，之后新增都很小。热度快照是从 11-26 才开始存的，我推测这是起步阶段才有的问题，以后每天都有快照，新论文的第一天涨幅会被记成新增；但出刊时 `select.py` 的加分上限仍然救不了 0.45 以下的论文（见汇总的原因 8）。
