# 中文摘要和机构

任务说明给出输入文件和输出路径。输入文件是一个 JSON 数组，每篇有 id、title、abstract、pdf（已提取好的论文全文文本路径）。

每篇写：
- `abstract_zh`：按仓库里 `prompts/abstract.md` 的规则翻译摘要（先读这个文件）。
- `affiliation`：读 pdf 文本开头（作者和机构部分，通常在前 80 行内），写作者所属机构，去重，分号分隔；常见机构用通行中文名（如 清华大学、北京大学），公司和外国机构用英文或通行名（如 Google DeepMind、Meta、NVIDIA）。读不出来写空字符串，不要猜。

输出一个 JSON 数组 `[{"id","abstract_zh","affiliation"}]`，顺序同输入，写到任务说明给的路径，然后用 python 检查：合法 JSON、覆盖输入每一篇、字段齐全、中文里没有半角逗号句号。完成后只回复「完成 N 篇」。
