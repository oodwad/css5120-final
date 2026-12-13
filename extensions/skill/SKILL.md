---
name: reviews-to-fix-list
description: Turn a CSV of app-store reviews into a ranked "what to fix in the next release" list, with a measured reliability number next to it. Use when asked to triage user feedback, decide what a release should fix first, or reproduce this project's label-reliability and ranking-agreement checks.
---

# Reviews → fix list

Five steps, four output files, and one number that has to survive a question.
The order is not negotiable: the expensive step (labelling 1,000 reviews) comes
after the cheap one (agreeing what the labels mean), and both come before the
app that displays them.

| # | Step | Command | What it buys |
|---|---|---|---|
| 1 | Write the codebook | edit `codebook/codebook.md` | the rule set, stated so two people can apply it |
| 2 | Hand-label a gold set | `data/sample/gold_50.csv` | the measuring stick, frozen before the model runs |
| 3 | Label the corpus | `python analysis/src/run.py` | one row per review, validated, retried, resumable |
| 4 | Measure it | `python analysis/eval/run_eval.py` | RQ1 per-category P/R/F1, RQ2 Spearman |
| 5 | Rank and window | `python analysis/src/fixlist.py` | `data/sample/fix_list.csv`, `data/sample/windows.csv` |

Step 4 is also importable, so a product can run the same measurement on labels it just produced:

```python
from run_eval import build_report, compare, items_from_records

items = items_from_records(gold_rows, model_rows)   # both: list[dict] with review_id/category/severity
markdown = build_report(compare(items), {"corpus": "…", "gold": "…", "codebook": "…"})
```

The app does exactly this after its own gold step and offers the result as `evalresults.md`.

## The contract of one record

```json
{"category": "stability", "severity": 4, "confidence": 0.82,
 "evidence": "Crashes, none stop.", "is_new": null}
```

`is_new` is always `null` when the model is asked: it is a property of the
release history, computed later from version windows. A model that can see the
version will explain the label with it.

## Rules that must not be skipped

1. **The codebook is the prompt.** §1–§5 of `codebook/codebook.md` are sent verbatim, so
   editing one of them *is* changing the model's instructions. Anything outside
   those sections (this file, the limitations section) is free to change.
2. **One label per review.** "It crashes and the ads are awful" is one record.
   Report the under-count as a limitation rather than splitting the row.
3. **The quote is checked, not trusted.** Every `...`-separated fragment must
   appear in the review. A failure costs `confidence` (capped at 0.4), not the
   record: the category is still usable, the evidence is weak.
4. **`parse_error` is not a category.** A record that cannot be parsed is
   written as `parse_error`, excluded from every share, and its count is printed
   in the report. Hiding it converts a pipeline bug into a fake class.
5. **Gold first, model second.** Label the gold set before looking at model
   output, and stratify it by star rating: a gold sample drawn at random from a
   1★-heavy corpus contains almost no pure praise, and then `none` has no test.
6. **Shares, never counts.** The corpus is a fixed sample of 1,000 per app, so a
   count says more about the sampler than about the app.
7. **`none` is an answer.** "No actionable issue" is a real label, not a failure
   to decide. It belongs in the confusion matrix and never in the ranking.
8. **Windows are declared, then checked.** Group builds into windows by hand and
   let `analysis/src/version.py` refuse to run if a build is unassigned, out of order, or
   leaves a window too small to carry a percentage.

## Where it breaks (all of these happened here)

- **A BOM in the corpus CSV** turns `review_id` into `\ufeffreview_id` and every
  join returns nothing. Read with `encoding="utf-8-sig"`.
- **`temperature=0` is not reproducible bit for bit.** Pin the output file, and
  regenerate it only for a deliberate contract change, not to "clean it up".
- **Two rules can contradict each other and the model will pick one silently.**
  A boundary stated two ways in the codebook — "a capability that was removed"
  versus "a control that vanished" — is resolved the same way every time, and no
  amount of model tuning fixes it. The evaluation is what catches the
  contradiction, not a careful reading of the codebook.
- **A per-cell `n` under 10 is not a percentage.** Print `unreadable` and leave
  the rank empty instead of ranking noise.
- **A 271-review build cannot be split** to make windows even. Declare the
  windows around it and say why in the report.

## What the report has to say

Three sentences, none optional:

- **What the accuracy is, and where it is unreadable.** A category with `n=1` in
  the gold set gets a row labelled "unreadable", not a number.
- **What the ranking agreement is, and that four categories is a coarse
  statistic.** Report top-1 and top-3 overlap beside Spearman; with four items a
  single swap moves the coefficient a lot.
- **What the label cannot see.** One label per review under-counts multi-issue
  reviews; the star rating is not the label; the model never saw the version.
