export const meta = {
  name: 'issue-abstracts-and-reads',
  description: 'Translate the shown papers\' abstracts (Sonnet) and write the full reads of the starred papers (Opus)',
  phases: [
    { title: 'Abstracts', detail: 'one Sonnet agent per 10 papers', model: 'sonnet' },
    { title: 'Read', detail: 'one Opus agent per starred paper', model: 'opus' },
  ],
}
const { work, topic, chunks, stars, repo } = args
const abs = Array.from({ length: chunks }, (_, i) => () => agent(
  `Translate paper abstracts into Chinese for the dailypapers issue (repository at ${repo}; do not modify the repository).
Read ${repo}/prompts/abstract.md and follow it exactly. Input: ${work}/abs/in${i}.json (array of {id, title, abstract}). Write ${work}/abs/out${i}.json: a JSON array of {"id", "abstract_zh"} in the same order. Translate every abstract completely yourself; do not summarise. Validate with python that the file parses, has the same ids in the same order, and every abstract_zh is non-empty; fix until it passes. Reply with one line: how many written.`,
  { label: `abstracts ${i}`, phase: 'Abstracts', model: 'sonnet' }))
const reads = stars.map(id => () => agent(
  `Write the full-read card (精读) of one ⭐ paper for the dailypapers ${topic} issue. Repository: ${repo} (read-only for you: do not modify anything in it). Work directory: ${work}/star.

1. Read ${repo}/prompts/writing.md in full (writing rules: reader, order of telling, terms and numbers, length, inline markup, figures, banned expressions, glossary) and ${repo}/prompts/scope/${topic}.md (the "⭐" section says what makes a paper star-worthy). Read ${work}/star/${id}.in.json: the paper's metadata, the topic direction, and \`headline\` (true → headline length 1,000–1,300 字 in 5–6 paragraphs; false → 600–800 字 in 3–4 paragraphs). If it has a non-empty \`reader_note\`, the write-up must answer the question it raises.
2. Download the PDF: mkdir -p ${work}/star/pdf_${id} && curl -sL -o ${work}/star/pdf_${id}/paper.pdf https://arxiv.org/pdf/${id} ; then pdftotext -layout paper.pdf paper.txt and READ THE WHOLE TEXT (including appendix tables you cite). The write-up must be based on the full paper, not the abstract.
3. Figures: fetch https://arxiv.org/html/${id}v1 (try the latest version if v1 has no HTML) and pick figures as the "配图" section of writing.md says (<img src> and <object data=…svg> files, or inline svg ids). Confirm each image URL returns 200 with curl before using it. If there is no HTML version, use "figures": [].
4. Glossary: read the existing term ids in ${repo}/site/data/glossary.json (python: print id and term only). Use [[id]] / [[id|text]] only for ids that exist there or that you add in glossary_new. Add to glossary_new only terms a reader needs for this card that are not in the glossary yet, in the same object format as the existing entries (copy the keys of an existing entry exactly).
5. Write ${work}/star/${id}.out.json with exactly these keys:
   {"id", "title_zh", "analysis": ["段落", …], "abstract_zh", "affiliation", "code", "star_reasons": ["…"], "glossary_new": [...], "figures": [...]}
   - title_zh: per the "标题" rule (one sentence with the main finding, ≤35 字, not a literal translation).
   - analysis: paragraphs in the order writing.md prescribes (问题 → 证据或做法 → 进一步的发现 → 保留意见 → 对读者的含义). Every number checked against the paper's own table/experiment group. Your own inferences marked in first person (「我怀疑」「我觉得」「按表里的数字算」) with the basis. State the paper's weaknesses plainly in the 保留意见 paragraph.
   - abstract_zh: a complete faithful Chinese translation of the English abstract with the inline markup of ${repo}/prompts/abstract.md.
   - affiliation: the authors' institutions from the PDF's first page (Chinese names for Chinese institutions where standard). code: repository/weights URL stated in the paper, else null.
   - star_reasons: 2–4 concrete reasons, each tied to a ⭐ criterion of the scope file and to evidence in the paper (numbers, scale, what is released). Only reasons the paper's own evidence supports; do not write a reason that carries its own objection.
6. Validate with python: JSON parses; keys present; count the length of analysis by the rule in writing.md and make sure it is within the range for this card; every [[id]] used exists in the glossary or glossary_new; no banned expression from writing.md appears. Fix until it passes.

Reply with: the title_zh, the character count, the figure count, the new glossary ids, and 2–3 sentences on the weakest points of the paper or anything you could not verify.`,
  { label: `read ${id}`, phase: 'Read', model: 'opus' }))
const res = await parallel([...abs, ...reads])
return res.map((r, i) => (i < chunks ? `abstracts ${i}: ` : `read ${stars[i - chunks]}: `) + (r === null ? 'FAILED' : String(r).slice(0, 1200)))
