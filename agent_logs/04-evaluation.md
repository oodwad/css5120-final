# Evaluation — RQ1, RQ2, ablation, held-out check

## 1 · The measurement, and its limits

- **Asked:** how good are the labels, and does the ranking agree — and which claims can the metrics support?
- **Changed:** `run_eval.py` computes per-class precision, recall and F1 plus a confusion matrix against the 50 gold reviews, and Spearman between the order built from model labels and the order built from hand labels; everything reads CSVs, no API calls. §7 of `Sample_Results.md` fixes what the numbers cannot say: the largest error cell is named, `service_governance` is printed as unreadable rather than ranked at n=1, ρ is reported as a coarse statistic over four categories with top-1 and top-3 overlap beside it, and the gold set is stated to be 50 reviews, not the corpus.
- **Got:** the first run, under **v0.4**, scored 23/44 with 21 disagreements, 11 of them in one direction; ρ was 0.05. The two numbers are one failure — the model calls `stability` on 14 of the 50 where the coder calls it on 7 — and that is what the v0.5 entry in `02-codebook.md` carries forward.

## 2 · Ablation

- **Asked:** do the codebook's worked examples earn their place in the prompt?
- **Changed:** a throwaway `ablation.py` (not shipped) deletes every `- Positive` / `- Negative` line from the prompt and reruns the same 50 reviews.
- **Got:** 65.9% against 56.8%. Not adopted — the comparison is on the same 50 items, and the prompt moves by one review between two identical runs.

## 3 · v0.7 and the held-out check

- **Asked:** is the narrowed rule real, or fitted to the gold it was scored on?
- **Changed:** everything downstream was re-measured under v0.7, then 15 reviews were drawn at random — three per star, excluding the 50 gold ids and the 17 ids quoted in the codebook — and hand-labelled once with no model output seen.
- **Got:** 38/44 = 86.4%, ρ 0.80, `stability` precision 0.86, six disagreements; held-out 12/14 = 85.7% against 86.4%.

## 4 · The evaluator became a module

- **Asked:** could the same measurement serve the script, the app and the Skill, instead of each one re-implementing it?
- **Changed:** `run_eval.py` was split into `items_from_records` (join two label sets and check the join), `compare` (every metric) and `build_report` (markdown from metrics plus a small description of the source); `main()` became a thin CLI over the three. The app calls the same three functions after its own gold step and offers the result as `evalresults.md`; `SKILL.md` documents the import. `by_star` now skips an empty star bucket, which only a small hand-labelled sample can produce.
- **Got:** the shipped `Sample_Results.md` is byte-identical after the split, and the report the app builds from the sample labels reproduces 38/44 = 86.4%. One definition of "evaluation" now serves the script, the product and the recipe.
