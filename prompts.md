# prompts.md — prompts that changed the deliverable

Only prompts that shaped something we submit: the codebook, the pipeline, the datasets, the app.
Housekeeping exchanges (repo boundaries, log formatting, tooling questions) are **not** logged here; they live in `agent_logs/`.

Entries are translated from the messages as sent; the working language of the session was Chinese. P-02 and P-03 are challenges to a design rather than requests to build something.

| # | Prompt | What it changed |
|---|---|---|
| P-01 | "This is my course final project, context is in PROJECT_CONTEXT.md... Today is 11.29, the goal is [today's task]. When done: ① update devlog.md; ② write agent_logs/<date>.md. I'm a beginner — go step by step, tell me what to run and what to expect." | Produced the Day 1 artifacts: the 1,000-review Spotify subset, the 50-item gold split (10 per star, seed 42), and the first codebook. Also the reusable opening for every working day. |
| P-02 | "I still don't understand why we need both categories and subtypes. Why not use subtypes only — or, since neither RQ looks at subtypes, make the categories finer and drop the two-level split altogether? Give me one reason this has to be split." | Codebook v0.1 — the label space lost its second level. The justification did not survive: nothing downstream read the subtypes, and a second level made the annotator decide the same thing twice while leaving two fields free to disagree. |
| P-03 | "Don't you think the severity scale isn't working either? Nothing has scored 4 or 5 so far — everything lands on 2 and 3." | Codebook v0.2 §4 — `severity` became a five-step ladder instead of an anchor table. The measurement was the argument: a scale whose top never gets used cannot rank anything, and `severity` is half of RQ2's priority order. |
| P-04 | "Now write `src/schema.py` and `src/extract.py` — tell me what each one is for and how to write it." | `src/schema.py` + `src/extract.py`. The split came out of the explanation: the schema owns *what a valid record is*, the extractor owns *one call* — so the contract is testable with no API call (35 checks, two seconds) and only one file ever touches the network. |
| P-05 | "Now write `src/run.py` from the labelling logic in `src/extract.py` — a script that programmatises the labelling work and calls it." | `src/run.py`. Writing it settled three properties: append-only with the finished ids read back from the file (so a run resumes instead of regenerating numbers already in circulation); two failure kinds kept apart (`parse_error` row vs no row at all); a stop after five consecutive call errors. It also refuses any input file carrying a `category` column, which is what keeps the model blind to the gold labels. 50 reviews in 39 s, $0.0089. |
| P-06 | "The 25-word limit on `evidence` looks like a layout rule rather than a labelling one: it does not interact with any other rule, so a quote that runs long could be kept as written instead of being cut. Is there a reason to shorten it at all? Related question: §6 says the extraction step verifies the quote against the review text. Is that implemented — and if not, I want it required." | Codebook v0.4 and the two code changes behind it. The cap was measured first: it was the only rule the model kept breaking — 8 retries and one discarded record in 88 reviews, never a wrong category — and cutting a quote removed the clause that showed why the label applied. 25 words became the target for *choosing* a span (R9 now says so); the file keeps the quote whole and the interface truncates — the 1,000-row run leaves 370 quotes above 25 words, all verbatim. §6 turned out to describe a check `schema.py` never performed; every fragment (`...` allowed) is now compared with the review text, one retry is given, and a record that still fails keeps its label with `confidence` capped at 0.4. |
| P-07 | "Let's get everything except the app and the slides done today — it's day 7 already, days 5 and 6 never happened." Then, before any file was touched: "First check whether today is feasible and lay out the plan; don't change anything that already works." | `eval/` (RQ1, RQ2, the ablation), codebook v0.5 and the re-run behind it, `src/version.py`, `src/fixlist.py`, `mcp_server.py`, `skill/SKILL.md`. The "check first" half produced two things the plan did not have. It printed the build sizes — 271, 233, 132 … 1 — which killed the even five-way window split the plan had just proposed, because a 271-review build cannot be divided. And it turned the rule fix into a gate: 50 reviews for $0.01 before 1,000 were relabelled for $0.15 and 11 minutes. The evaluation itself then found the codebook contradiction that made the fix necessary, in 11 of 21 disagreements pointing the same way. |

## Product prompt (runtime)

Sent by the product, not by me: `src/extract.py` builds both messages from `codebook.md` and one row of `data/spotify.csv`. There is no person writing them.

| Role | Content |
|---|---|
| `system` | `Label the review below using this codebook. Return exactly one json object.` followed by `codebook.md` §1–§5 verbatim |
| `user` | `Star rating given by the reviewer: {score} / 5.` then `Review:` and the row's `{content}` |

## Rule

If a prompt does not change a file we submit, it does not belong in this file.
