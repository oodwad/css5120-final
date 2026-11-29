# prompts.md — prompts that changed the deliverable

Only prompts that shaped something we submit: the codebook, the pipeline, the datasets, the app.
Housekeeping exchanges (repo boundaries, log formatting, tooling questions) are **not** logged here; they live in `agent_logs/`.

| # | Prompt (verbatim, excerpt) | What it changed |
|---|---|---|
| P-01 | "This is my course final project, context is in PROJECT_CONTEXT.md... Today is 11.29, the goal is [today's task]. When done: ① update devlog.md; ② write agent_logs/<date>.md. I'm a beginner — go step by step..." | Produced the Day 1 artifacts: the 1,000-review Spotify subset, the 50-item gold split (10 per star, seed 42), and codebook v0. Also the reusable opening for every working day |

## Product prompt (runtime)

Not written yet. From Day 2 this section holds the exact text `src/extract.py` sends to the model (codebook §1–§3 plus the output contract in §6), so the report can quote it.

## Rule

If a prompt does not change a file we submit, it does not belong in this file.
