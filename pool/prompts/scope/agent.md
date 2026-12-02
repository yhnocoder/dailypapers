# agent — Agent

Relevant when the research object is an LLM-based agent: a model acting over multiple steps with tools, environments or other agents.
- tool and function calling, MCP; planning and task decomposition; long-term memory; context management for long trajectories
- multi-agent collaboration and orchestration; coding agents (repo repair, SWE tasks); computer-use, web and mobile agents; deep research agents
- agent training: RL in multi-turn environments, trajectory synthesis, self-improvement from experience, skill libraries
- agent safety: prompt injection, unsafe actions, guardrails for agents
- benchmarks and environments that evaluate agents

Not agent:
- a single LLM call or prompting trick with no multi-step action; "agentic" used as a buzzword for a pipeline.
- domain applications that wrap an agent around a task (science, medicine, finance…) without contributing to how agents work: marginal (≤0.44).
- agent runtimes, sandboxes and serving efficiency: `ai-infra` (can be both). GUI perception and grounding models: `vlm` (can be both). Search agents and deep research agents: also `search-rec`, judged there as core search work.
