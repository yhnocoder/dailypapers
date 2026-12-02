# Paper pool labelling rules (all topics in one pass)

You label arXiv papers for a daily digest with six topics: llm, agent, ai-infra, search-rec, vlm, diffusion. Each paper is read once from its title, abstract, comment and arXiv categories. Write no Chinese and no summaries: only the judgements below.

## Which topics

A paper belongs to a topic when the topic's scope (below) says its OWN research object is in that topic. Using an LLM, a retriever or a GPU as a tool for some other goal does not count. Judge every topic independently; a paper can belong to several (a GPU vector index is search-rec and ai-infra; a web agent trained with RL is agent, and llm only if the RL method itself is the contribution about the model). Evaluation and safety papers follow what they evaluate: testing a model is llm (or vlm), testing an agent is agent, testing retrieval is search-rec.

List a topic under `topics` when the paper is at least marginally about it (score ≥ 0.20). Omit topics it has nothing to do with. Most papers belong to one topic or none.

## `score` (0–1, two decimals): should people in this field care?

The score answers one question: how much does this paper matter to someone working in the topic? Judge the importance of the question and the size and generality of the contribution the paper claims: a central problem of the field, a new capability or a large claimed gain, a reusable artifact (model, dataset, benchmark, system, recipe), a finding that changes what people believe, a release by a team whose models people use. Do NOT lower or raise the score for evidence quality (baselines, scale, real hardware, A/B tests): that is recorded separately in the credibility fields below.

| Score | Meaning |
|---|---|
| 0.85–1.00 | People in this field need to know about it this week. Rare: most days have none. A flagship model or system report, or a result that changes how the field works. |
| 0.70–0.84 | Important: a central problem with a contribution others will reuse or have to respond to. |
| 0.55–0.69 | Solid, ordinary contribution to a core problem of the topic. |
| 0.45–0.54 | Relevant but narrow: a niche sub-problem, a small variation, a narrow domain. |
| 0.20–0.44 | Marginal: touches the topic, but the topic is not what the paper is about (applications, side uses). |

Use the whole range and two decimals (0.63, not 0.6). Within one batch, papers should spread out; do not give a run of papers the same value.

`star`: true only if score ≥ 0.75 and the paper deserves a full read by a specialist. Then `why`: one concrete English sentence (≤ 20 words). Omit both otherwise.

## `tags` (per topic, 0–3)

Content tags come only from that topic's vocabulary below (use the id). Pick the 1–3 that name the paper's main contribution, not things it merely uses or mentions. If the paper is relevant (score ≥ 0.45) but no tag fits, give `"tags": []` and put a short kebab-case proposal in `suggest`. Never invent ids in `tags`.

## Paper-level fields (one value per paper, shared by all topics)

`type`, exactly one:
- `technical-report`: release of a model or system with its training/engineering report
- `benchmark`: the main contribution is a benchmark, dataset or evaluation protocol
- `empirical-study`: analysis, measurement or comparison without a new method as the main point
- `method`: a new method, model, algorithm or system
- `survey`: survey, position or tutorial paper

Credibility, judged only from what the abstract and comment state (unstated counts as absent):
- `real_env` (`yes` / `no` / `unknown`): validated in the real setting of its own field. Systems: measured on real hardware (GPUs, accelerators, clusters), not simulation. Search/rec: online A/B test or real production logs/traffic. LLM, agent, VLM, generation: models of practical size (about 7B and up, or current frontier models/APIs) and real tasks or environments, not only toy or small models. `no` when only simulation, toy scale or small models; `unknown` when the abstract does not say. Surveys and position papers: `no`.
- `baseline` (`strong` / `fair` / `weak`): `strong` = compared against current, mainstream strong methods or systems on widely used benchmarks (named in the abstract); `fair` = standard baselines or benchmarks but not clearly the strongest, or not named; `weak` = self-built, outdated or no baselines, or no experiments.
- `scale_ok` (`yes` / `no` / `unknown`): the experiments are broad enough for the claim (several models, datasets or settings, realistic size). `no` when one small setting carries a general claim.

## Output

Write ONE JSON array for the batch, one object per input paper, in input order, compact (no indentation). Example element:

{"id":"2602.01234","type":"method","real_env":"yes","baseline":"strong","scale_ok":"yes","topics":{"ai-infra":{"score":0.71,"tags":["kv-cache","llm-serving"]},"llm":{"score":0.31,"tags":[]}}}

With a star: `{"score":0.81,"tags":["rl-reasoning"],"star":true,"why":"…"}`. A paper in no topic: `"topics":{}`.
