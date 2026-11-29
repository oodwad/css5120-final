# prompts.md — prompts that changed the deliverable

Only prompts that shaped something we submit: the codebook, the pipeline, the datasets, the app.
Housekeeping exchanges (repo boundaries, log formatting, tooling questions) are **not** logged here; they live in `agent_logs/`.
Entries marked *instruction form* began as a review question and are recorded as the instruction they turned into.

| # | Prompt | What it changed |
|---|---|---|
| P-01 | "This is my course final project, context is in PROJECT_CONTEXT.md... Today is 11.29, the goal is [today's task]. When done: ① update devlog.md; ② write agent_logs/<date>.md. I'm a beginner — go step by step, tell me what to run and what to expect." | Produced the Day 1 artifacts: the 1,000-review Spotify subset, the 50-item gold split (10 per star, seed 42), and the first codebook. Also the reusable opening for every working day. |
| P-02 | *Instruction form.* "Rebuild the codebook as a flat, one-level label space: five categories, no `subtype` field. Keep the subtype names only as descriptions inside each category, and add a section that explains why the space is five categories and not ten." | Codebook v0.1 — the label space lost its second level. Nothing downstream consumed it (RQ1, RQ2 and the Fix List all read the five categories), while a second level made the annotator decide the same thing twice and gave two fields room to disagree, which is exactly what happened: 5 of 5 pilot labels were written at the subtype level. |
| P-03 | *Instruction form.* "Replace the severity anchor table with a ladder: one question per level, and at least one example from two different categories at each level, so a category with no example does not drift to the middle of the scale." | Codebook v0.2 §4 — `severity` became a five-step ladder. The scale now uses all five levels and differs by category (monetisation 3.40, function_content 2.50), which is what stops the priority order from collapsing into the share order that RQ1 already covers. |

## Product prompt (runtime)

Not written yet. From Day 2 this section holds the exact text `src/extract.py` sends to the model (codebook §1–§3 plus the output contract in §6), so the report can quote it.

## Rule

If a prompt does not change a file we submit, it does not belong in this file.
