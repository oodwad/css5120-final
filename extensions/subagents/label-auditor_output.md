# label-auditor — recorded run

**What this is.** The output of the `label-auditor` sub-agent
(`subagents/label-auditor.md`) run on the 50 gold reviews. It reads every
model-vs-hand disagreement, groups them into failure modes, and reports the
modes. This file is the evidence that the sub-agent runs and produces a usable
analysis — it is the recorded run, not a hand-written summary.

**Run:** 2026-12-06, on `out/rows.csv` × `data/gold_50.csv` (11 disagreements,
matching `eval/ERRORS.md`).

| mode | hand → model | n | review ids | why the model picked it |
|---|---|---|---|---|
| Feature defect read as a crash-class bug | `product_experience` → `stability` | 6 | 10_7, 10_55, 10_77, 10_304, 10_817, 10_830 | Every quoted evidence line names a concrete malfunction (stutter, wrong playlist duration, earbuds detected as a car, stuck 0.01 timestamp, Bluetooth/Alexa volume glitch), so the model scored the defect itself as `stability` while the hand label keeps these in `product_experience` because the app still plays and the fault is in how a feature behaves. |
| Net-positive review read as complaint-free | `product_experience` → `none` | 2 | 10_285, 10_922 | Both are 5★ reviews whose only gripes are explicitly softened ("these are all minor things", "takes a while to get used to") and the model's evidence is a praise sentence, so it returned `none`, whereas the gold set keeps the residual feature complaint as `product_experience`. |

Three one-offs were excluded as single items: `10_534` monetisation → product_experience,
`10_887` monetisation → stability, `10_917` product_experience → monetisation.

**Summary.** The failure mode that matters most is `product_experience` → `stability`
(6 of 11, 55%), and it points at the codebook rule separating `stability` (the app
crashes or fails to play) from `product_experience` (a working feature's behaviour
or design is wrong), which needs an explicit precedence rule so that a quoted bug
sentence does not automatically become `stability`.
