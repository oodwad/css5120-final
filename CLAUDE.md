# CLAUDE.md — project rules

Operating rules for any agent (or future me) working in this repo. Read this first, then `codebook.md`.

## Read order

1. `PROJECT_CONTEXT.md` — scope, locked decisions, timeline
2. `codebook.md` — the label definitions; the single source of truth for what a label means
3. `devlog.md` — what happened yesterday, what is blocked
4. `GUIDE_final_project_11days.md` — the day-by-day plan

## Locked decisions — do not overturn

1. One app only (Spotify), not all 15.
2. 50 gold reviews, stratified 10 per star level.
3. Evaluation granularity = **5 categories** (not the 10 subtypes); report `n` per category.
4. Report **shares**, never raw mention counts (each app is a fixed 1,000-review sample).
5. Coarsen versions into windows *before* computing new/recurring.
6. The deployed app never calls an API; it reads precomputed `out/rows.csv`.
7. Extension = MCP (primary) + Skill (secondary). Nothing else.

If a task seems to require changing one of these, stop and ask instead of changing it.

## Language

**All deliverables are in English**: code, comments, docstrings, commit messages, README, codebook, devlog, agent logs, prompts file, slides, report.
Chat with the student may be in Chinese; the artifacts may not.

## Data dictionary

`data/spotify.csv` (1,000 rows, unchanged columns from the source export):

| Column | Type | Notes |
|---|---|---|
| `review_id` | string | stable key, format `<app_no>_<row>`; never renumber |
| `content` | string | review text, 232–500 chars, 99.9% English |
| `score` | int | star rating 1–5; 451/197/164/104/84 |
| `TU_count` | int | source field, unused |
| `app_id` / `app_name` | string | always Spotify |
| `RC_ver` | string | version, 12 distinct values; 1 to 271 reviews each |

`data/gold_50.csv` (50 rows): same four columns plus empty label columns `category`, `subtype`, `severity`, `notes`. `category` is the only required one; labels are filled **by hand** on Day 5–6.

## Conventions

- **Seeds are frozen.** `build_datasets.py` uses `SEED_GOLD = 42`. Changing it silently changes the gold set and invalidates every RQ1 number.
- **Evidence is verbatim.** Any quote that goes into the codebook or report must be substring-checked against `data/spotify.csv` (see codebook R10).
- **No secrets in the repo.** `.env` holds the API key and is gitignored; `.env.example` documents the variable names.
- **The deployed app is read-only.** Anything that needs the network belongs in the offline pipeline (`src/run.py`), not in `app.py`.
- Prefer a new file per day's script over editing yesterday's outputs; `out/rows.csv` is a build artifact and may be regenerated.

## Commands

```bat
.venv\Scripts\activate
streamlit hello                  :: environment check
python src\build_datasets.py     :: rebuild datasets (idempotent)
git add -A && git commit -m "day N: ..."
```

Note: if `git` is not on `PATH` in your shell, call `"C:\Program Files\Git\cmd\git.exe"` directly.

## Definition of done for a day

1. The day's checklist item from the guide is genuinely runnable (not just written).
2. `devlog.md` gets three lines: did / stuck / first thing tomorrow.
3. `agent_logs/YYYY-MM-DD.md` gets one key interaction: the prompt, the decision or bug, the outcome.
4. One commit: `day N: <what changed>`.
