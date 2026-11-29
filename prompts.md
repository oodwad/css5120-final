# prompts.md — prompts that changed the deliverable

Only prompts that shaped something we submit: the codebook, the pipeline, the datasets, the app.
Housekeeping exchanges (repo boundaries, log formatting, tooling questions) are **not** logged here; they live in `agent_logs/`.

The entries below are translated from the messages as sent (the working language of the session was Chinese). Two of them are challenges to a design rather than requests to build something — a context, an observation, and a demand for justification, which is what made them usable: each one forced a claim to be defended or dropped.

| # | Prompt | What it changed |
|---|---|---|
| P-01 | "This is my course final project, context is in PROJECT_CONTEXT.md... Today is 11.29, the goal is [today's task]. When done: ① update devlog.md; ② write agent_logs/<date>.md. I'm a beginner — go step by step, tell me what to run and what to expect." | Produced the Day 1 artifacts: the 1,000-review Spotify subset, the 50-item gold split (10 per star, seed 42), and the first codebook. Also the reusable opening for every working day. |
| P-02 | "I still don't understand why we need both categories and subtypes. Why not use subtypes only — or, since neither RQ looks at subtypes, make the categories finer and drop the two-level split altogether? Give me one reason this has to be split." | Codebook v0.1 — the label space lost its second level. The justification did not survive: nothing downstream read the subtypes, and a second level made the annotator decide the same thing twice while leaving two fields free to disagree. |
| P-03 | "Don't you think the severity scale isn't working either? Nothing has scored 4 or 5 so far — everything lands on 2 and 3." | Codebook v0.2 §4 — `severity` became a five-step ladder instead of an anchor table. The measurement was the argument: a scale whose top never gets used cannot rank anything, and `severity` is half of RQ2's priority order. |

## Product prompt (runtime)

Not written yet. From Day 2 this section holds the exact text `src/extract.py` sends to the model (codebook §1–§3 plus the output contract in §5), so the report can quote it.

## Rule

If a prompt does not change a file we submit, it does not belong in this file.
