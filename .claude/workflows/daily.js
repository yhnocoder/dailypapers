export const meta = {
  name: 'daily',
  description: 'Run one model step of the daily issue: one agent per job from `daily jobs <step>`',
  whenToUse: 'Daily issue steps tier, card, final, star, review, abstract. Pass the JSON printed by `daily jobs` unchanged as args.',
  phases: [{ title: 'Run' }],
}

const STEPS = {
  tier: { model: 'sonnet', prompt: 'prompts/rank/tier.md' },
  card: { model: 'sonnet', prompt: 'prompts/rank/card.md' },
  final: { model: 'opus', prompt: 'prompts/rank/final.md' },
  star: { model: 'opus', prompt: 'prompts/rank/star.md' },
  review: { model: 'opus', prompt: 'prompts/rank/review.md' },
  abstract: { model: 'sonnet', prompt: 'prompts/rank/abstract.md' },
}

const RESULT = {
  type: 'object',
  properties: {
    done: { type: 'boolean', description: 'true only if every output file named in the task was written and checked' },
    summary: { type: 'string', description: 'the one-line reply the instructions ask for, or what went wrong' },
  },
  required: ['done', 'summary'],
}

const step = STEPS[args && args.step]
if (!step) throw new Error(`unknown step ${args && args.step}; pass the JSON from \`daily jobs\` as args`)
if (!Array.isArray(args.jobs) || args.jobs.length === 0) throw new Error('no jobs')

phase('Run')
const results = await parallel(args.jobs.map(job => () =>
  agent(
    `读仓库里的 ${step.prompt}，按其中的要求完成下面这个任务。路径都写在任务说明里，不要改动任务说明之外的文件。\n\n任务说明：${job.task}`,
    { label: job.label, phase: 'Run', model: step.model, schema: RESULT },
  ).then(r => ({ label: job.label, ...(r || { done: false, summary: 'agent stopped or was refused' }) }))
))
const failed = results.filter(r => !r || !r.done)
log(`${args.step}: ${results.length - failed.length}/${results.length} agents reported done`)
return { step: args.step, results }
