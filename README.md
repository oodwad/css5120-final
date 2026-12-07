# Spotify reviews → fix priority list (CSS 5120 Final Project)

Turn 1,000 Spotify app-store reviews into a ranked "what to fix in the next release" list, and put the measure of how far that list can be trusted on the same page: **label reliability** (50 hand-labelled reviews, per-category P/R/F1 + a confusion matrix) and **ranking agreement** (Spearman).

The result, measured on 50 hand-labelled reviews: the labels agree on **38 of the 44** issue-bearing reviews (86.4%, macro F1 0.90), and the two priority orders agree at **ρ = 0.80** with the same category first in both. A second set of **15 held-out reviews, never used to shape the codebook**, agrees at **12/14 = 85.7%** — so 86.4% is not an artefact of tuning on the gold. The fix list carries a precision column (stability 0.86, product_experience 0.92) so each row shows how far to trust it. `eval/RESULTS.md` is the evidence; §7 there states what it supports and what it does not.

- Student: ZHOU Yuzhu (225030222) · Group 7
- Presentation: 2026-12-10 · Submission: 2026-12-17

## What is in this repository

Seven groups of files, and nothing else:

| Group | Files | What it answers |
|---|---|---|
| **The product** | `app.py`, `out/fix_list.csv`, `out/windows.csv`, `out/rows.csv` | the four-tab web app, and the ranked table + labels it shows |
| **The evidence** | `eval/RESULTS.md`, `eval/ERRORS.md`, `eval/run_eval.py`, `eval/holdout_15.csv`, `eval/run_holdout.py` | RQ1 and RQ2, the disagreement list, and the out-of-sample check — all computed from CSVs, no API calls except the held-out run |
| **The rules** | `codebook.md`, `codebook_changelog.md` | what a label means; and why the rules changed, one row per change |
| **The pipeline** | `src/schema.py`, `extract.py`, `run.py`, `version.py`, `fixlist.py` | corpus → validated labels → version windows → ranking |
| **The extension** | `subagents/label-auditor.md` (+ its recorded run), `skill/SKILL.md`, `mcp_server.py`, `.mcp.json` | the course's Coding Agent extensions, written here rather than installed |
| **The process record** | `prompts.md`, `agent_logs/` | the two files the course asks for: prompts that changed a deliverable, and one curated session per day |
| **The data** | `UserFeedbackData.csv`, `data/build_datasets.py`→`spotify.csv`/`gold_50.csv` | the 15,000-review source, and the two subsets derived from it by a fixed seed |

## Where the project stands

Day 5–7 and the extension are done (2026-12-05): RQ1 and RQ2 are measured, the 12 builds are grouped into 5 windows, and the ranked table exists. What is left is the app and the slides.

The labels agree with the coder on **38 of the 44** issue-bearing gold reviews (86.4%), and the two priority orders agree at **ρ = 0.80** with `product_experience` first in both. The fix list carries a precision column (stability 0.86, product_experience 0.92, monetisation 0.89) that tells the reader which rows to trust. The taxonomy is four issue categories plus `none`: `product_experience` folds together "awkward to use" and "a feature is missing or was removed", because single reviews could not separate the two reliably.

| Milestone | Date | Status |
|---|---|---|
| Foundations: data + codebook + environment | 11/29 | ✅ |
| Single-review extraction | 11/30 | ✅ |
| Batch + validation/retry (`out/rows.csv`) | 12/1 | ✅ 1,000 rows, 0 failures |
| Label 50 gold reviews | 11/30–12/2 | ✅ 50/50, 10 per star |
| Evaluation (RQ1/RQ2) | 12/3–12/7 | ✅ 38/44, ρ 0.80, codebook v0.7 |
| Priority + version windows | 12/5 | ✅ 5 windows, `out/fix_list.csv` |
| MCP server | 12/5 | ✅ 3 read-only tools |
| Skill + ablation | 12/5 | ✅ `skill/SKILL.md`; examples within noise |
| Web app v1 | 12/6 | ⬜ |
| Slides + script | 12/9 | ⬜ |

## Layout

```
final/
├── README.md
├── requirements.txt
├── UserFeedbackData.csv    # the 15,000-review source, unmodified (CC BY 4.0)
├── codebook.md             # ★ v0.7: 4 categories, 8 rules by kind, severity ladder
├── codebook_changelog.md   # one row per change: what, why, what it affected
├── prompts.md              # prompts that changed a deliverable
├── agent_logs/             # one curated session per day (2026-11-29 … 12-05)
├── data/
│   ├── spotify.csv         # 1,000 Spotify reviews, 12 builds — the project's scope
│   └── gold_50.csv         # 50 hand-labelled reviews, 10 per star — the measuring stick
├── src/
│   ├── schema.py           # what a valid record is: 5 fields, strict
│   ├── extract.py          # codebook §1–§5 → prompt; one review in, one record out
│   ├── run.py              # the batch: corpus → out/rows.csv, resumable, append-only
│   ├── version.py          # 12 builds → 5 windows, checked against the data
│   ├── fixlist.py          # share × mean severity, per category and per window
│   └── build_datasets.py   # the three data files above, from the raw source, seed 42
├── eval/
│   ├── run_eval.py         # ★ RQ1 + RQ2 → RESULTS.md and ERRORS.md, no API calls
│   ├── RESULTS.md          # the numbers, and what they do and do not support
│   ├── ERRORS.md           # the reviews where the two label sets disagree
│   ├── holdout_15.csv      # ★ 15 hand-labelled reviews that never shaped the codebook
│   ├── run_holdout.py      # score the shipped codebook on them (15 calls)
│   ├── holdout_results.csv # the per-review result of that run
│   └── ablation.py         # do the codebook's worked examples earn their place?
├── out/                    # ★ rows.csv (labels) · fix_list.csv, windows.csv (the product)
├── mcp_server.py           # ★ self-written read-only MCP server, 3 tools, no dependencies
├── .mcp.json               # how a client connects to it (project scope)
├── skill/SKILL.md          # ★ the pipeline as a reusable procedure
├── subagents/              # ★ label-auditor.md (failure-mode analysis) + its recorded run
├── logs/repair.log         # every retry and final failure — NOT the course agent logs
├── app.py                  # Streamlit entry point — four tabs, Mode 1 read-only + Mode 2 reusable
├── feedback.md             # feedback from the 12/10 presentation (12/17)
└── demo/                   # script.md (MCP demo) · mcp_client_check.py · slides (12/9)
```

## How to run (Windows)

Activate the virtual environment first (the prompt shows `(.venv)` once it worked):

```bat
cd C:\Users\bamboo\Desktop\Term3\5120\final
.venv\Scripts\activate
```

Check the environment (the Day 1 acceptance step):

```bat
streamlit hello
```

Expected: the browser opens `http://localhost:8501` and shows Streamlit's sample gallery. Press `Ctrl+C` to stop it.

Run the app:

```bat
streamlit run app.py
```

Expected: four tabs. Overview / Fix List / Eval read only the committed CSVs — no API, no key, so they always work. "Run your own" labels a handful of reviews with your own key (pre-filled from `.env` locally), shows the labels with an "unvalidated" banner, and builds a stratified gold sample — a ranking is never shown without a measured number next to it.

Deploy: push this repo to GitHub and point Streamlit Community Cloud at it (`requirements.txt` is already in place). The deployed page serves the first three tabs with zero cost; the fourth needs a visitor-supplied key.

Rebuild the three data files from the raw source (usually unnecessary; use it to verify reproducibility):

```bat
python src\build_datasets.py
```

Expected: `OK`, and the 50 `review_id`s in `gold_50.csv` are identical to the previous run (seed fixed at 42). It refuses to overwrite `gold_50.csv` once the hand labels are in it.

Extract one review (calls the API, so `.env` must hold `DEEPSEEK_API_KEY`):

```bat
python -m src.extract --review-id 10_41
```

Expected: a `[record]` line with five fields, and `[stats]` showing about 2,850 input tokens in one call.

Label the whole corpus (1,000 reviews, about 11 minutes and $0.15):

```bat
python -m src.run
```

Expected: one line per review, then `[verify] ok: 1000 rows, ids match the corpus, ...`. Reviews already in `out/rows.csv` are skipped, so re-running resumes instead of repeating. Deleting that file starts over — a deliberate act, because a second full run would put a second set of numbers in circulation.

Measure the labels against the gold set (no API calls, about a second):

```bat
python eval\run_eval.py
```

Expected: `category correct: 38/44`, and `eval\RESULTS.md` + `eval\ERRORS.md` rewritten. `python eval\ablation.py` reruns the examples experiment for $0.09 (100 calls); its result is section 8 of the report.

Build the fix list and query it through the extension:

```bat
python -m src.fixlist
python mcp_server.py --selftest
```

Expected: `out\fix_list.csv` and `out\windows.csv` are written, the console prints the four categories in priority order starting with `product_experience` at 58.6% of the corpus, and the self-test answers `initialize`, `tools/list` and one call per tool. A `tools/call` with an unknown category comes back as `isError`, not as a crash.

## Data

- Source: Zenodo `10204232`, *User Feedback Dataset from the Top 15 Downloaded Mobile Applications*, **CC BY 4.0**
- Raw file: `UserFeedbackData.csv` (15,000 rows / 15 apps / exactly 1,000 each) — shipped unmodified so the subset can be rebuilt and checked
- This project uses the **Spotify** subset only: 1,000 reviews, 12 builds, no nulls; stars 1★451 / 2★197 / 3★164 / 4★104 / 5★84
- **No date field**, so no time series: incremented version numbers stand in for time, and 12 builds are grouped into 5 windows of at least 100 reviews each (`src/version.py`)
- Each app contributes a fixed sample of 1,000 → report **shares**, never raw mention counts

## Licence and attribution

The data is CC BY 4.0; the report and this README must credit the source (Zenodo record 10204232).
