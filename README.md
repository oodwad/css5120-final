# Spotify reviews → fix priority list (CSS 5120 Final Project)

Turn 1,000 Spotify app-store reviews into a ranked "what to fix in the next release" list, and prove on the page that the ranking is trustworthy:
**label reliability** (50 hand-labelled gold reviews, per-category P/R/F1 + confusion matrix) and **ranking agreement** (Spearman).

- Student: ZHOU Yuzhu (225030222) · Group 7
- Presentation: 2026-12-10 · Submission: 2026-12-17

## Where the project stands

**Day 5–7 and the extension (2026-12-05) done: the numbers exist.** RQ1 and RQ2 are measured on the 50 gold reviews (`eval/RESULTS.md`), the 12 builds are grouped into 5 windows, and `out/fix_list.csv` is the ranked table the app will read. The MCP server and the skill are in place. What is left is the app and the slides.

Two numbers to carry into the report, both uncomfortable on purpose. The labels agree with the coder on **26 of the 44** issue-bearing gold reviews (59.1%), and the two priority orders agree at **ρ = 0.05** — the model's first fix (stability) is the coder's fourth. Those are not two failures: the model calls `stability` on 14 of the 50 reviews where the coder calls it on 7, and that single over-prediction is enough to move a category from last to first.

Measuring it also found a contradiction in the codebook (§2.3 said a *removed* capability is `function_content`, R8 said a *vanishing* control is `stability`), so the codebook went to **v0.5** and the corpus was re-labelled rather than mixed. See `codebook_changelog.md` for the row and `eval/RESULTS.md` §8 for the ablation that followed.
Testable today: `python -m src.extract --review-id 10_41` (one review, a fraction of a cent).

| Milestone | Date | Status |
|---|---|---|
| Foundations: data + codebook + environment | 11/29 | ✅ |
| Single-review extraction | 11/30 | ✅ |
| Batch + validation/retry (`out/rows.csv`) | 12/1 | ✅ 1,000 rows, 0 failures |
| Label 50 gold reviews | 11/30–12/2 | ✅ 50/50, 10 per star |
| Evaluation (RQ1/RQ2) | 12/3–12/5 | ✅ 26/44, ρ 0.05, codebook v0.5 |
| Priority + version windows | 12/5 | ✅ 5 windows, `out/fix_list.csv` |
| MCP server | 12/5 | ✅ 3 read-only tools |
| Skill + ablation | 12/5 | ✅ `skill/SKILL.md`; examples cost 9 points |
| Web app v1 | 12/6 | ⬜ |
| Slides + script | 12/9 | ⬜ |

## Layout

```
final/
├── app.py                  # Streamlit entry point (Day 8)
├── mcp_server.py           # ★ self-written read-only MCP server, 3 tools, no dependencies
├── codebook.md             # ★ codebook v0.5: 5 categories, 9 rules by kind, severity ladder
├── codebook_changelog.md   # why the codebook changed, not just what
├── prompts.md              # key prompts used during development
├── feedback.md             # feedback from the 12/10 presentation (Day 12)
├── requirements.txt
├── data/
│   ├── spotify.csv         # 1,000 Spotify reviews (12 versions)
│   ├── gold_50.csv         # 50 hand-labelled reviews (10 per star) — frozen, the measuring stick
│   └── samples/demo_5.csv  # 5 reviews for the live demo (no overlap with gold)
├── src/
│   ├── schema.py           # what a valid record is: 5 fields, strict
│   ├── extract.py          # codebook §1–§5 → prompt; one review in, one record out
│   ├── run.py              # the batch: corpus → out/rows.csv, resumable, append-only
│   ├── version.py          # 12 builds → 5 windows; is this review from the latest release?
│   ├── fixlist.py          # the ranked table: share × mean severity, per category and window
│   └── build_datasets.py   # reproducible data split (fixed seed)
├── eval/
│   ├── run_eval.py         # ★ RQ1 + RQ2 → RESULTS.md and ERRORS.md, no API calls
│   ├── RESULTS.md          # the numbers, and what they do and do not support
│   ├── ERRORS.md           # every review the two label sets disagree about
│   ├── pilot.py            # 50 reviews in front of a 1,000-review re-run
│   ├── ablation.py         # do the codebook's worked examples earn their place?
│   └── self_consistency.py # the coder re-labels 5 reviews blind
├── skill/SKILL.md          # ★ the pipeline as a reusable procedure
├── out/                    # ★ rows.csv (labels) · fix_list.csv, windows.csv (the product)
├── logs/                   # repair.log: every retry and final failure — NOT the course agent logs
├── agent_logs/             # course deliverable: one curated interaction per session
└── demo/                   # slides + script (Day 11)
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

Rebuild the datasets (usually unnecessary; use it to verify reproducibility):

```bat
python src\build_datasets.py
```

Expected: it ends with `OK`, and the 50 `review_id`s in `gold_50.csv` are identical to the previous run (seed fixed at 42).

Extract one review (calls the API, so `.env` must hold `DEEPSEEK_API_KEY`):

```bat
python -m src.extract --review-id 10_41
```

Expected: a `[record]` line with five fields, and `[stats]` showing about 2,850 input tokens in one call.

Label the whole corpus (1,000 reviews, about 13 minutes and $0.19):

```bat
python -m src.run
```

Expected: one line per review, then `[verify] ok: 1000 rows, ids match the corpus, ...`. Reviews already in `out/rows.csv` are skipped, so re-running resumes instead of repeating. Deleting that file starts over — a deliberate act, because a second full run would put a second set of numbers in circulation.

Measure the labels against the gold set (no API calls, about a second):

```bat
python eval\run_eval.py
```

Expected: `category correct: 26/44` and the rewritten `eval\RESULTS.md` + `eval\ERRORS.md`. The two experiments next to it are `python eval\pilot.py` (50 reviews before paying for a re-run) and `python eval\ablation.py` (the same 50 with and without the codebook's worked examples, 100 calls).

Build the fix list and query it through the extension:

```bat
python -m src.fixlist
python mcp_server.py --selftest
```

Expected: `out\fix_list.csv` and `out\windows.csv` are written, the console prints the five categories in priority order starting with `stability` at 27.0% of the corpus, and the self-test answers `initialize`, `tools/list` and one call per tool. A `tools/call` with an unknown category comes back as `isError`, not as a crash.

## Data

- Source: Zenodo `10204232`, *User Feedback Dataset from the Top 15 Downloaded Mobile Applications*, **CC BY 4.0**
- Raw file: `UserFeedbackData.csv` (15,000 rows / 15 apps / exactly 1,000 each)
- This project uses the **Spotify** subset only: 1,000 reviews, 12 versions, no nulls; stars 1★451 / 2★197 / 3★164 / 4★104 / 5★84
- **No date field**, so no time series: incremented version numbers stand in for time, and 12 builds are grouped into 5 windows of at least 100 reviews each (`src/version.py`)
- Each app contributes a fixed sample of 1,000 → report **shares**, never raw mention counts

## Licence and attribution

The data is CC BY 4.0; the report and this README must credit the source (Zenodo record 10204232).
