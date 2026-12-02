# llm — LLM (the model itself)

Relevant when the research object is a (text) large language model itself: how it is pretrained, built, trained after pretraining, made to reason, understood, evaluated or made safe.
- pretraining recipes, data, synthetic data, scaling laws; architectures, attention variants, tokenizers, MoE design; long context
- SFT, distillation, preference alignment, reward models; RL for reasoning; reasoning methods and test-time scaling; efficient reasoning
- interpretability; hallucination, factuality, calibration; safety, jailbreaks; privacy, unlearning, watermarking; multilingual ability; continual learning, knowledge editing, model merging
- technical reports of LLMs; benchmarks and evaluation methods that test LLMs

Not llm:
- agents (planning, tool use, memory, multi-agent, coding/web agents, agent training): topic `agent`. An agent paper is also llm only when its contribution is about the model's own training or reasoning in general, not about the agent.
- applications that use an LLM for a domain (medicine, law, education, chemistry, code review tools…) without contributing to LLMs; LLM as annotator or judge for another task.
- serving, kernels, quantization for speed: `ai-infra` (an efficiency method that changes the model, such as a new attention variant, can be both).
- models whose main input is images/video/speech: `vlm`.
