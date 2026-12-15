# Deciding what to fix with evidence

> Turn app-store reviews into a ranked, validated list of what to fix next — with the precision of every row on the page.

The app works on any CSV of reviews. Upload a file and the model labels every review with a category, a severity, a confidence and a verbatim quote; you hand-label a small sample so those labels are checked against your own judgement; only then does the ranking appear — share × mean severity, with the measured precision beside each row.

A 1,000-review Spotify sample ships with it as a worked example: the labels agree with the hand labels on **86.4%** of the issue-bearing reviews, and the two priority orders agree at **ρ = 0.80**. The full record — the held-out check, and what those numbers do and do not support — is `analysis/eval/Sample_Results.md`, and the app shows the same run on its *Example* page.

- Student: ZHOU Yuzhu (225030222) · Group 7
- Presentation: 2026-12-10 · Submission: 2026-12-17

## The app and the Skill

**[css5120-final-group7.streamlit.app](https://css5120-final-group7.streamlit.app/)** — three pages: a landing page, *Analyse your data* (upload → label → validate → rank), and the worked example of the 1,000-review run.

**The Skill** — `extensions/skill/SKILL.md` — writes the pipeline down as a procedure: when to use it, five steps each with its command, the record contract, eight rules that must not be skipped, and the five ways it broke in this project. It can be downloaded from the landing page.

## How the repository maps to the submission

| Submission item | In this repository | What it is |
|---|---|---|
| **Final Product** | the live app above, `app.py`, `app/` | the deployed three-page application |
| **Source Code** | `app.py`, `app/`, `analysis/`, `codebook/`, `data/`, `requirements.txt`, `.streamlit/` | everything needed to run it: the app, the pipeline, the rules, and the data it reads |
| **Prompts** | `prompts.md` | sixteen prompts that changed a submitted file |
| **Agent Logs** | `agent_logs/` | six task files — data, codebook, pipeline, evaluation, app, extensions — plus `commits.md`, which numbers the ten snapshots of the history and says what each holds |
| **Extension Files** | `extensions/skill/`, `extensions/subagents/` | the Skill and the label-auditor sub-agent, with its recorded run |
| **Feedback and Revisions** | `feedback_and_revisions.md` | the presentation feedback, and what changed in response |
| **Supporting Materials** | `README.md`, `analysis/eval/Sample_Results.md` | this file, and the recorded evaluation of the sample |
| **Presentation Slides** | `slides/slides.pptx` | the 12/10 deck |
| **Final Report** | `report/report.docx` | the 12/17 report |

`data/` sits under Source Code because the app reads those CSVs at runtime: the code finds them by walking up from its own file, so the two have to travel together.

## Layout

```
final/
├── README.md
├── prompts.md                  # prompts that changed a deliverable
├── feedback_and_revisions.md   # the presentation feedback, and what changed
├── requirements.txt
├── .streamlit/config.toml      # theme: one indigo, one grey, no other colour
├── app.py                      # Streamlit entry point — routes the three pages
├── app/                        # ★ the product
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
│       ├── run_eval.py         # ★ RQ1 + RQ2 → Sample_Results.md, no API calls
│       └── Sample_Results.md   # the numbers of one run, and what they do not support
├── data/
│   ├── raw/
│   │   └── UserFeedbackData.csv # the 15,000-review source, unmodified (CC BY 4.0)
│   └── sample/
│       ├── spotify.csv          # 1,000 Spotify reviews, 12 builds — the worked example
│       ├── gold_50.csv          # 50 hand-labelled reviews, 10 per star — the measuring stick
│       ├── rows.csv             # the 1,000 model labels the app reads
│       ├── fix_list.csv         # the ranked table the app reads
│       ├── windows.csv          # the same ranking, per version window
│       ├── holdout_15.csv       # 15 reviews hand-labelled after the codebook was frozen
│       ├── holdout_results.csv  # what the shipped codebook said about them
│       └── demo10.csv           # 10 reviews (2 per star): the demo file used in the report
├── codebook/
│   ├── codebook.md             # ★ v0.7: 4 categories, 8 rules by kind, severity ladder
│   └── codebook_changelog.md   # one row per change: what, why, what it affected
├── extensions/
│   ├── skill/SKILL.md          # ★ the pipeline as a reusable procedure
│   └── subagents/              # ★ label-auditor.md + its recorded run
├── report/
│   ├── report.docx             # ★ the final report
│   └── figures/                # the figures the report includes
├── slides/slides.pptx          # the presentation deck
└── agent_logs/                 # six task files plus commits.md, the snapshot index
```

## Data

- Source: Zenodo `10204232`, *User Feedback Dataset from the Top 15 Downloaded Mobile Applications*, **CC BY 4.0**
- Raw file: `data/raw/UserFeedbackData.csv` (15,000 rows / 15 apps / exactly 1,000 each) — shipped unmodified so the subset can be rebuilt and checked
- This project uses the **Spotify** subset only: 1,000 reviews, 12 builds, no nulls; stars 1★451 / 2★197 / 3★164 / 4★104 / 5★84
- **No date field**, so no time series: incremented version numbers stand in for time, and 12 builds are grouped into 5 windows of at least 100 reviews each (`analysis/src/version.py`)
- Each app contributes a fixed sample of 1,000 → report **shares**, never raw mention counts

## Licence and attribution

The data is CC BY 4.0; the report and this README must credit the source (Zenodo record 10204232).
