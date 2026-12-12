# Spotify reviews → fix priority list (CSS 5120 Final Project)

Turn 1,000 Spotify app-store reviews into a ranked "what to fix in the next release" list, and put the measure of how far that list can be trusted on the same page: **label reliability** (50 hand-labelled reviews, per-category P/R/F1 + a confusion matrix) and **ranking agreement** (Spearman).

The result, measured on 50 hand-labelled reviews: the labels agree on **38 of the 44** issue-bearing reviews (86.4%, macro F1 0.90), and the two priority orders agree at **ρ = 0.80** with the same category first in both. A second set of **15 held-out reviews, never used to shape the codebook**, agrees at **12/14 = 85.7%** — so 86.4% is not an artefact of tuning on the gold. The fix list carries a precision column (stability 0.86, product_experience 0.92) so each row shows how far to trust it. `analysis/eval/RESULTS.md` is the evidence; §7 there states what it supports and what it does not.

- Student: ZHOU Yuzhu (225030222) · Group 7
- Presentation: 2026-12-10 · Submission: 2026-12-17

## What is in this repository

| Group | Files | What it answers |
|---|---|---|
| **The app** | `app/app.py`, `app/screens/`, `app/core.py`, `app/ui.py` | a landing page, the upload-to-ranking tool, and the worked example |
| **The evidence** | `analysis/eval/RESULTS.md`, `ERRORS.md`, `run_eval.py`, `ablation.csv`, `holdout_15.csv`, `holdout_results.csv` | RQ1, RQ2 and the held-out check — re-computable from CSVs, no API calls |
| **The rules** | `codebook/codebook.md`, `codebook_changelog.md` | what a label means; and why the rules changed, one row per change |
| **The pipeline** | `analysis/src/` (six scripts) | corpus → validated labels → version windows → ranking |
| **The data** | `data/UserFeedbackData.csv`, `data/sample/`, `data/output/` | the raw source, the two subsets drawn from it, and the labels + fix list the app reads |
| **The extensions** | `extensions/skill/SKILL.md`, `extensions/subagents/` | the course's Coding Agent extensions, written here rather than installed |
| **The process record** | `prompts.md`, `agent_logs/` | prompts that changed a deliverable, and one curated session per working day |
| **The feedback** | `feedback/README.md` | what the presentation feedback was, and what changed in response |

## Layout

```
final/
├── README.md
├── prompts.md                  # prompts that changed a deliverable
├── requirements.txt
├── .streamlit/config.toml      # theme: one indigo, one grey, no other colour
├── app/                        # ★ the product
│   ├── app.py                  # Streamlit entry point — routes the three pages
│   ├── core.py                 # constants, data access, and the helpers the pages import
│   ├── ui.py                   # the four-step strip, the step headers, the callouts
│   └── screens/
│       ├── home.py             # landing page: the claim, the illustration, the way in
│       ├── analyse.py          # upload → label → validate → rank
│       └── example.py          # the committed 1,000-review Spotify result, read-only
├── analysis/
│   ├── src/
│   │   ├── schema.py           # what a valid record is: 5 fields, strict
│   │   ├── extract.py          # codebook §1–§5 → prompt; one review in, one record out
│   │   ├── run.py              # the batch: corpus → labels, resumable, append-only
│   │   ├── version.py          # 12 builds → 5 windows, checked against the data
│   │   ├── fixlist.py          # share × mean severity, per category and per window
│   │   └── build_datasets.py   # the sample files, from the raw source, seed 42
│   └── eval/
│       ├── RESULTS.md          # the numbers, and what they do and do not support
│       ├── ERRORS.md           # the reviews where the two label sets disagree
│       ├── run_eval.py         # ★ RQ1 + RQ2 → the two files above, no API calls
│       ├── ablation.csv        # do the codebook's worked examples earn their place?
│       ├── holdout_15.csv      # ★ 15 hand-labelled reviews that never shaped the codebook
│       └── holdout_results.csv # the per-review result of that check
├── data/
│   ├── UserFeedbackData.csv    # the 15,000-review source, unmodified (CC BY 4.0)
│   ├── sample/
│   │   ├── spotify.csv         # 1,000 Spotify reviews, 12 builds — the project's scope
│   │   ├── gold_50.csv         # 50 hand-labelled reviews, 10 per star — the measuring stick
│   │   └── demo_10.csv         # 10 reviews for the "try it yourself" download
│   └── output/
│       ├── rows.csv            # the 1,000 labels the app reads
│       └── fix_list.csv        # the ranked table the app reads
├── codebook/
│   ├── codebook.md             # ★ v0.7: 4 categories, 8 rules by kind, severity ladder
│   └── codebook_changelog.md   # one row per change: what, why, what it affected
├── extensions/
│   ├── skill/SKILL.md          # ★ the pipeline as a reusable procedure
│   └── subagents/              # ★ label-auditor.md + its recorded run
├── agent_logs/                 # one curated session per working day
└── feedback/
    └── README.md               # the presentation feedback, and what changed
```

`agent_logs/` and `prompts.md` record the work as it happened, day by day; some paths inside them predate this layout.

## How to run (Windows)
Activate the virtual environment first (the prompt shows `(.venv)` once it worked):

```bat
cd <path to this repo>
.venv\Scripts\activate
pip install -r requirements.txt
```

Run the app:

```bat
streamlit run app\app.py
```

Expected: the landing page opens at `http://localhost:8501`. *Analyse your data* takes a CSV of reviews; *See a worked example* shows the committed 1,000-review run. Labelling needs `DEEPSEEK_API_KEY` in `.env` (local) or in Streamlit secrets (deployed) — the key comes from the environment, so a visitor is never asked for one.

Deploy: point Streamlit Community Cloud at this repo and set **Main file path** to `app/app.py`, then add `DEEPSEEK_API_KEY` under Settings → Secrets.

Recompute the evaluation (no API calls, about a second):

```bat
python analysis\eval\run_eval.py
```

Expected: `category correct: 38/44`, `rho 0.800`, six disagreements, and `analysis\eval\RESULTS.md` + `ERRORS.md` rewritten.

Rebuild the sample files from the raw source (usually unnecessary; seed fixed at 42, and it refuses to overwrite a labelled `gold_50.csv`):

```bat
python analysis\src\build_datasets.py
```

## Data

- Source: Zenodo `10204232`, *User Feedback Dataset from the Top 15 Downloaded Mobile Applications*, **CC BY 4.0**
- Raw file: `data/UserFeedbackData.csv` (15,000 rows / 15 apps / exactly 1,000 each) — shipped unmodified so the subset can be rebuilt and checked
- This project uses the **Spotify** subset only: 1,000 reviews, 12 builds, no nulls; stars 1★451 / 2★197 / 3★164 / 4★104 / 5★84
- **No date field**, so no time series: incremented version numbers stand in for time, and 12 builds are grouped into 5 windows of at least 100 reviews each (`analysis/src/version.py`)
- Each app contributes a fixed sample of 1,000 → report **shares**, never raw mention counts

## Licence and attribution

The data is CC BY 4.0; the report and this README must credit the source (Zenodo record 10204232).
