# dailypapers

arXiv Daily：每天一份日报，把当天 arXiv 批次里 LLM、Agent、AI Infra、Multimodal、Diffusion、Search & Rec 六个方向的论文混在一起，挑出值得看的，按读者偏好排序，给其中几篇写精读。页面在 https://yhnocoder.github.io/dailypapers/ 。

- `catalog/`：arXiv 元数据库（R2 上的 Parquet），每天由 GitHub Actions 从 OAI-PMH 增量入库
- `daily/`：日报流程的脚本（取批次、Jev 筛选、去重拆份、各步检查、组装页面数据）
- `topics/`：`_daily.json`（日报参数）、`jev_questions.json`（Jev 题目）、`_ingest.json`（目标分类和不公布的日子）
- `prompts/`：分档、卡片、终选、精读、审阅、摘要的说明（`rank/`）和写作规则（`writing.md`）
- `data/daily/<batch>/`：每天各步的结果，用来复盘
- `site/`：页面（`index.html`）和数据（`data/daily/`）；`archive.html` 是旧版按主题的日报，只读

流程和规则见 `CLAUDE.md`。
