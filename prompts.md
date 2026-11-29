# prompts.md — the prompts that actually moved the project

Two kinds of prompts live here:

1. **Dev prompts** — what I asked the coding agent while building the project (this is what the course means by "prompts").
2. **Product prompt** — the prompt the pipeline sends to the model at runtime. Kept separately, because it is *code*, not conversation.

Conventions: newest at the bottom, quoted **verbatim**, each with what it produced and whether I kept, edited or threw away the result.

---

## Dev prompts

### P-01 · 2026-11-29 · session kickoff

> This is my course final project, context is in PROJECT_CONTEXT.md, proposal and data are in C:\Users\bamboo\Desktop\Term3\5120\final.
> Work according to what's in there, don't overturn the locked decisions. Today is 11.29, the goal is [today's task].
> When done please: ① update devlog.md; ② write agent_logs/today's date.md (record the key interactions of this session).
> I'm a programming beginner, go step by step, and for every step tell me what command to run and what I should expect to see.

**Produced:** the Day 1 scaffold (directories, `requirements.txt`, venv), `data/spotify.csv`, `data/gold_50.csv`, `data/samples/demo_5.csv`, `codebook.md` v0, `devlog.md`, `agent_logs/2026-11-29.md`.
**Verdict:** kept. The "context file + locked decisions" framing worked well enough that I will reuse it every day — it stopped the agent from re-litigating scope.

### P-02 · 2026-11-29 · pushing back on a wrong diagnosis

> I've installed git before, I verified it in PowerShell. Can't we use the API key that's in use now, why create a new one? Can you briefly tell me what you did today and what comes each day, based on the context? Besides running code, do we also need to hand-encode our data?

**Produced:** a correction. "No git installed" was wrong (stale `PATH` in the agent's shell); the mis-diagnosis was fixed in `devlog.md` and the agent log, and Day 1 was committed. Also clarified that the harness login token is not an API key.
**Verdict:** kept as a reminder — **challenge a diagnosis that contradicts my own experience**. The agent's "not installed" conclusion came from one failed command, not from checking the install path.

### P-03 · 2026-11-29 · language requirement

> Everything we produce in the end must be English, including the logs.

**Produced:** `README.md`, `codebook.md`, `codebook_changelog.md`, `devlog.md`, `agent_logs/2026-11-29.md` rewritten in English; committed separately so the change is visible in the history.
**Verdict:** kept as a standing rule, now written into `CLAUDE.md` so no future session has to be told again.

---

## Product prompt (runtime)

> **Not written yet — Day 2.** It will be built from `codebook.md` §1–§3 plus the output contract in §6, and stored as a template in `src/extract.py`. This section will hold the exact text that is sent to the model, so that the report can quote it.

## Anti-patterns worth remembering

- "Make the code better" → useless. Every useful prompt in this file names a file, a failure, or a decision.
- Asking for 1,000 reviews in one call → not a prompt problem, a pipeline problem (Day 3 handles batching).
