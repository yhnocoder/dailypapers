# 价值样本

用来评估打分规则能不能把「领域内普遍关心」的论文排在前面。标签来自事后的结果信号，不来自模型判断。设计见 stage 划分文档「打分规则怎么迭代」一节。

## 文件

- `data/eval/paper_signals.json`：2026 年 1–6 月论文池里判为相关的论文（任一 topic 分数 ≥ 0.45）的 OpenAlex 被引数和 HF Daily 最高点赞数。`pipeline/eval/fetch_signals.py` 生成。
- `data/eval/value_sample.json`：每行一个 `(topic, batch, id)`，`label` 为 `important` 或 `unimportant`，`why` 说明来源。`pipeline/eval/build_value_sample.py` 生成，只读论文池、`data/retro_plan.json`、`site/data/` 和信号文件，不联网。
- `pipeline/eval/pairwise.py`：每个批次内，分数把 `important` 排在 `unimportant` 前面的两两正确率（并列记 0.5），按 topic 汇总。默认用论文池里的分数；传一个 `{"<topic>/<batch>/<id>": 分数}` 的 JSON 文件可以评别的规则。

## 标签规则

- 范围：LLM、AI Infra、Search & Rec、VLM、Diffusion。Embodied 不在新规则里，不收。
- 同一 topic、同一个月内，被引数和 HF 点赞各算一个百分位，取较高者为 `signal`，前 5% 记 `important`。
- 点名（`retro_plan.json` 的 `must`）、⭐、boost 过的论文一律 `important`。
- 被引 ≤ 1 且没上过 HF Daily 记 `unimportant`。
- 中间的论文不进样本。OpenAlex 查不到的论文（8 篇）只可能因为点名、⭐、boost 进 `important`。

## 抓取要点

- OpenAlex 用 `filter=doi:10.48550/arxiv.<id>|…` 每次查 50 篇。约 26% 的论文被合并到会议版本，返回的 `doi` 不是 arXiv 的，要在返回记录的 `ids`、`locations` 里找 arXiv 编号对回去。
- HF 用 `api/daily_papers?date=YYYY-MM-DD` 按天取，范围 1 月 1 日到 7 月 31 日。
- 全程约 600 次请求，没有遇到限流。

## 已知局限

- 被引偏向大厂和热门方向，与「领域内普遍关心」一致。benchmark 和垂直领域应用的论文被引往往较高，用户不一定关心。
- 小 topic 里 HF 点赞二三十个就能进前 5%。
- 旧论文池没有 Agent topic，Agent 论文还在 LLM 里。新规则重判 1–6 月后，用新的 topic 标签重跑 `build_value_sample.py`，信号文件不用重抓。
- ⭐ 当时参考了分数，⭐ 论文的两两正确率偏高。

## 用户抽查（2026-12-03）

从 6 个 topic 各抽若干，「重要」「不重要」各 25 篇打乱盲测，删去 Embodied 后剩 44 篇。用户快速扫过（没读论文）选了 10 篇重要：8 篇在 `important` 里；`unimportant` 的 22 篇里只选了 2 篇。`important` 里用户没选的 14 篇多是 benchmark、垂直领域应用和用户不熟的方向。结论：按现有规则定稿。

## 现有分数的基线（v0 样本，论文池分数）

| topic | 两两正确率 | 对数 |
|---|---|---|
| LLM | 0.817 | 15,795 |
| AI Infra | 0.657 | 1,327 |
| Search & Rec | 0.817 | 1,733 |
| VLM | 0.868 | 2,140 |
| Diffusion | 0.892 | 1,331 |
