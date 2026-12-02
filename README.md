# Spotify reviews → fix priority list (CSS 5120 Final Project)

Turn 1,000 Spotify app-store reviews into a ranked "what to fix in the next release" list, and prove on the page that the ranking is trustworthy:
**label reliability** (50 hand-labelled gold reviews, per-category P/R/F1 + confusion matrix) and **ranking agreement** (Spearman).

- Student: ZHOU Yuzhu (225030222) · Group 7
- Presentation: 2026-12-10 · Submission: 2026-12-17

## Where the project stands

**Day 4 (2026-12-02) done: the gold set.** All 50 gold reviews are hand-labelled, 10 per star; `data/gold_50.csv` is complete and stays frozen. The app moved to 12/6: the analysis comes first, because the Eval tab has nothing to show until RQ1 and RQ2 exist.
Testable today: `python -m src.extract --review-id 10_41` (one review, a fraction of a cent).

| Milestone | Date | Status |
|---|---|---|
| Foundations: data + codebook + environment | 11/29 | ✅ |
| Single-review extraction | 11/30 | ✅ |
| Batch + validation/retry (`out/rows.csv`) | 12/1 | ✅ 1,000 rows, 0 failures |
| Label 50 gold reviews | 11/30–12/2 | ✅ 50/50, 10 per star |
| Evaluation (RQ1/RQ2) | 12/3–12/4 | ⬜ |
| Priority + version windows (new/recurring) | 12/5 | ⬜ |
| Web app v1 | 12/6 | ⬜ |
| MCP server | 12/7 | ⬜ |
| Skill + ablation | 12/8 | ⬜ |
| Slides + script | 12/9 | ⬜ |

## Layout

```
final/
├── app.py                  # Streamlit entry point (Day 4)
├── codebook.md             # ★ codebook v0.4: 5 categories, 9 rules by kind, severity ladder
├── codebook_changelog.md   # why the codebook changed, not just what
├── prompts.md              # key prompts used during development
├── feedback.md             # feedback from the 12/10 presentation (Day 12)
├── requirements.txt
├── data/
│   ├── spotify.csv         # 1,000 Spotify reviews (12 versions)
│   ├── gold_50.csv         # 50 reviews to be hand-labelled (10 per star level, labels empty)
│   └── samples/demo_5.csv  # 5 reviews for the live demo (no overlap with gold)
├── src/
│   ├── schema.py           # what a valid record is: 5 fields, strict
│   ├── extract.py          # codebook §1–§5 → prompt; one review in, one record out
│   ├── run.py              # the batch: corpus → out/rows.csv, resumable, append-only
│   └── build_datasets.py   # reproducible data split (fixed seed)
├── eval/                   # Day 5–7
├── out/                    # ★ rows.csv: 1,000 labelled reviews, one row each
├── logs/                   # repair.log: every retry and final failure — NOT the course agent logs
├── agent_logs/             # course deliverable: one curated interaction per session
├── skill/                  # SKILL.md (Day 10)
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

## Data

- Source: Zenodo `10204232`, *User Feedback Dataset from the Top 15 Downloaded Mobile Applications*, **CC BY 4.0**
- Raw file: `UserFeedbackData.csv` (15,000 rows / 15 apps / exactly 1,000 each)
- This project uses the **Spotify** subset only: 1,000 reviews, 12 versions, no nulls; stars 1★451 / 2★197 / 3★164 / 4★104 / 5★84
- **No date field**, so no time series: incremented version numbers stand in for time, and versions must be coarsened into 5–6 windows (Day 8)
- Each app contributes a fixed sample of 1,000 → report **shares**, never raw mention counts

## Licence and attribution

The data is CC BY 4.0; the report and this README must credit the source (Zenodo record 10204232).
