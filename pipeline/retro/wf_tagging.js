export const meta = {
  name: 'ingest-tagging',
  description: 'Tag every paper of one arXiv batch for all topics (one Sonnet agent per 64 papers)',
  phases: [{ title: 'Tag', detail: 'one agent per batch file', model: 'sonnet' }],
}
const { work, n, repo } = args
phase('Tag')
const idx = Array.from({ length: n }, (_, i) => i)
const res = await parallel(idx.map(i => () => agent(
  `Tag one batch of arXiv papers for the dailypapers paper pool (repository at ${repo}; do not modify anything in the repository).

1. Read ${repo}/prompts/classify.md and every scope file in ${repo}/prompts/scope/ (ai-infra.md, diffusion.md, embodied.md, llm.md, search-rec.md, vlm.md). Follow them exactly.
2. Read the input ${work}/batches/b${i}.json: a JSON array of papers {id, title, cat, cats, comment, abstract}. Read it in full; every paper must be tagged.
3. Write ${work}/out/b${i}.json: one JSON array, one object per input paper, in input order, with fields {id, title_zh, summary_zh, affiliation, tags} as classify.md defines (tags is an object keyed by topic id; {} when the paper belongs to no topic). Judge each paper yourself from its title, abstract and comment; do not write a script that assigns tags by keyword.
4. Validate with python: the file parses as JSON, is a list with exactly the same ids in the same order as the input, every item has non-empty title_zh and summary_zh, every tag has direction, score (number 0-1), star_candidate (bool), star_why. Fix and re-validate until it passes.

Reply with one line: the number of papers written and the number tagged per topic.`,
  { label: `tag b${i}`, phase: 'Tag', model: 'sonnet' })))
return res.map((r, i) => `b${i}: ${r === null ? 'FAILED' : String(r).slice(0, 160)}`)
