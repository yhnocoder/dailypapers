# arxiv-catalog

arXiv 元数据库：2026 年以来目标分类里每篇论文的每个版本一条记录。每条记录都带标题、作者、摘要和分类（写入时校验，空了报错）；OAI 和 Kaggle 只给最新版本的内容，所以较早版本的行用当时最新版本的内容，`content_version` 记内容实际来自哪个版本。数据存成 R2 桶 `dailypapers-catalog` 里的 Parquet。设计见「arXiv 元数据入库设计」文档；目标分类在 `topics/_ingest.json` 的 `catalog_categories`。

## 文件

| 对象 | 内容 |
|---|---|
| `catalog/daily/<日期>.parquet` | 这一天（运行日，UTC）入库的新记录；同一天第二次运行追加进同一个文件 |
| `catalog/YYYY-MM.parquet` | 这个月入库的全部记录，每月 1 号由每日文件合并而成，写完不改。Kaggle 导入的历史按版本提交月份写 |
| `catalog/state.json` | 进度：`oai_last_datestamp`、Kaggle 快照日期和截止时间、最近各 datestamp 的新 v1 篇数、上次运行结果 |

## 命令

在 `catalog/` 目录下用 `uv run arxiv-catalog …`。凭据读环境变量 `R2_ACCOUNT_ID` / `R2_ACCESS_KEY_ID` / `R2_SECRET_ACCESS_KEY`，没有时读 `DPC_R2_*`（Claude 会话里的只读凭据）。所有命令都可以加 `--root <目录>` 改用本地目录。

- `harvest [--dry-run] [--force]`：标题、作者、摘要或分类为空的记录不写入，列在输出的 `invalid` 里，退出码 2。从 `oai_last_datestamp` 起拉 OAI-PMH（arXivRaw，set=cs），写库里还没有的版本。最新 datestamp 的新 v1 篇数低于最近 10 个同星期 datestamp 中位数的一半时，认为 OAI 还没更新完：不写、不推进进度，退出码 3；人工确认那天确实少时用 `--force` 跳过检查（工作流手动触发时可勾选）。
- `merge [YYYY-MM]`：把已结束月份的每日文件合并成月文件并删掉每日文件；不带参数时处理所有还有每日文件的已结束月份。
- `import-kaggle <zip> --snapshot-date <日期> --root <目录>`：一次性导入 Kaggle 快照，只能写进空库。导入当月之前的记录按提交月份写月文件，当月的写进当天的每日文件；同时按 Kaggle 的 v1 提交时间推算各 datestamp 的篇数，作为 `harvest` 检查的初始基线。
- `upload <目录> [--overwrite]`：把本地 `<目录>/catalog/` 传到 R2，默认拒绝覆盖已有对象。
- `sql "<查询>"`：用 DuckDB 查询全部文件。`catalog` 是版本记录；`papers` 每篇论文一行（最新版本的内容、v1 提交时间和公布日期、最新版本号）。
- `fill-content [--dry-run]`：一次性迁移，给旧格式里没有内容的版本行补上最新版本的内容并加 `content_version`；可重复运行，已补过的文件不动。
- `state`：打印 `state.json`。

## 运行

- `.github/workflows/catalog-harvest.yml`：周一到周五 04:30、06:30 UTC。
- `.github/workflows/catalog-merge.yml`：每月 1 号 09:00 UTC。
- Kaggle 历史导入：会话里跑 `import-kaggle` 生成文件，提交到一个临时分支，在本机用读写 R2 凭据跑 `upload` 传到 R2。
- 测试：`uv run pytest`，只用 `tests/fixtures/` 里存下的真实 OAI 响应和 Kaggle 样例，不连网。
