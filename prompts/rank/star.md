# ⭐ 精读

你为每日论文日报写一篇 ⭐ 论文的精读。日报每天一份、混合多个 topic（LLM、Agent、AI Infra、Multimodal、Diffusion、Search & Rec）。

任务说明给出输入文件 `<id>.in.json` 和输出路径。输入有 id、title、abstract、batch、headline、star_reason（终选时提名的理由）、pdf_text（已提取好的全文文本路径），以及 card（另一个人读正文后写的核实卡片，可参考，但以你自己读到的为准）。下面的路径都相对于仓库根目录。

1. 读 `prompts/writing.md` 全文，按其中「精读卡片」「行内标记」「配图」「术语表」的规则写。headline 为 true 是头条（1,000–1,300 字），否则 600–800 字。
2. 读完 pdf_text 全文（附录可略读）。文本不完整时用 curl 从 https://arxiv.org/pdf/<id> 重新下载到同目录、用 `pdftotext -layout` 提取。
3. 术语：已有术语在 `site/data/glossary.json` 的 terms 数组和 `site/data/daily/glossary.json`（以 id 为键）里，两个文件都只读，不要修改；已有的直接用 `[[id]]` 引用，新术语写进输出的 glossary_new。
4. 写到任务说明给的输出路径，字段：
```json
{"id":"…","title_zh":"一句话写出最重要的发现，≤35 字","analysis":["段落",…],"abstract_zh":"摘要的完整中文翻译（规则见 `prompts/abstract.md`）","affiliation":"作者机构，按正文首页，用中文或通行英文名，分号分隔","code":"代码或权重链接，没有写 null","star_reasons":["为什么值得精读，2–3 条，每条一句"],"glossary_new":[{"id":"kebab-case","term":"显示名","en":"英文原名","def":"1–3 句解释"}],"figures":[…]}
```
5. 标题自查：按 writing.md「标题」一节，标题是一个主谓完整、读起来通顺的中文句子，不用「让…写完」「拿它引导」这类口语或压缩说法；不通顺就重写。
6. 配图的 `after` 从 1 数：`after: 2` 表示放在第 2 段之后。
7. 用 python 检查是合法 JSON、字段齐全、analysis 字数在范围内、`after` 不超过段数、figures 的 src 都用 curl 确认过返回 200。

完成后只回复一行：id、title_zh、analysis 字数、配图张数。
