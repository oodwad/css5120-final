# prompts.md — prompts that changed the deliverable

Only prompts that shaped something we submit: the codebook, the pipeline, the datasets, the app.
Housekeeping exchanges (repo boundaries, log formatting, tooling questions) are **not** logged here; they live in `agent_logs/`.

| # | Prompt (verbatim, excerpt) | What it changed |
|---|---|---|
| P-01 | "This is my course final project, context is in PROJECT_CONTEXT.md... Today is 11.29, the goal is [today's task]. When done: ① update devlog.md; ② write agent_logs/<date>.md. I'm a beginner — go step by step..." | Produced the Day 1 artifacts: the 1,000-review Spotify subset, the 50-item gold split (10 per star, seed 42), and codebook v0. Also the reusable opening for every working day |
| P-02 | "我还是没理解干嘛要分大类和子类，干脆都分成子类不行吗…回答RQ根本用不着看子类" | Deleted the two-level label space (codebook **v0.1**). The subtype→category map is fixed, so recording both costs a second decision and invites contradiction — and 5 of 5 pilot labels had come back as subtype names while the human wrote the category |
| P-03 | "有没有觉得severity划分的也标准也不是很好？到现在没有4-5分的，都集中在2-3" | Replaced the severity anchor table with a five-step ladder (codebook **v0.2** §4). Evidence: 0 of 20 items scored above 3, and every 4-point anchor example was `stability`. After the re-score, 8 of 20 moved up and all five levels are in use |
| P-04 | "锚点表改成决策阶梯需不需要重新判断前20条的严重程度？" | Decided the re-score is a definition change, not a wording change, so it applies to every item; the old scores were kept in `my_severity` and the new ones written to `sev_v2`, which turns the old→new delta into evidence instead of overwriting the trail |

## What these three have in common

P-02, P-03 and P-04 were not requests to *write* something — they were the student noticing that a number or a category did not behave the way the design assumed, and asking why. Each one removed a field or a rule that the pilot had shown to be unusable.

## Product prompt (runtime)

Not written yet. From Day 2 this section holds the exact text `src/extract.py` sends to the model (codebook §1–§3 plus the output contract in §6), so the report can quote it.

## Rule

If a prompt does not change a file we submit, it does not belong in this file.
