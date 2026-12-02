# ai-infra — AI Infra (systems side of AI)

Relevant when the research object is making models train, serve or run faster, cheaper, more reliably or at larger scale.
- training systems: parallelism, training memory, fault tolerance and checkpointing, RL training systems (rollout engines, async RL)
- serving: scheduling, batching, SLOs, routing; PD disaggregation; KV cache management; speculative decoding; long-context serving
- efficiency methods: quantization, pruning, sparsity, sparse/linear attention for speed, token compression, generative model acceleration (accepted with or without measured speed-ups; the credibility fields record that)
- kernels, ML compilers, communication and networking for AI, accelerators and memory hierarchy, edge inference, cluster scheduling, energy, performance characterisation
- agent infrastructure: runtimes, sandboxes, tool execution, serving and caching of agent workloads

Not ai-infra: model accuracy or capability work with no efficiency or systems contribution; pure ML algorithms; general distributed systems or databases unrelated to AI workloads; papers that only run on a GPU.
