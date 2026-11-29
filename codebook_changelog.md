# Codebook changelog

One row per change, and **why** matters more than what: the report has to show that the annotation standard was iterated, not invented once.

| Date | Version | Change | Reason | Effect |
|---|---|---|---|---|
| 2026-11-29 | v0 | Created 5 categories / 10 subtypes; added the `none` bucket; fixed severity anchors 1–5 and the funnel-stage decision order; `evidence` must be verbatim | Day 1: the codebook is the shared basis for both the extraction prompt and the hand annotation | To be validated on the 50 gold reviews; whether `none` enters the confusion matrix is open |
| 2026-11-29 | v0.1 | **Removed the two-level label space.** `subtype` is no longer a field; the 10 subtype names become prose "typical manifestations" inside the 5 categories. R5 and R8 rewritten as "same category, the distinction only affects severity and funnel_stage". Added §1 *Why five categories and not ten*. | Pilot round: **5 of 5 labels came back as subtype names** instead of categories — two levels invite the wrong one. And 50 gold items cannot support per-class P/R/F1 over 10 classes. RQ1, RQ2 and the Fix List never used the subtypes. | Extraction prompt, `gold_50.csv` columns and the Day 2 schema all carry the 5-category space; the rest of the pilot was labelled under v0.1. |
| 2026-11-29 | v0.2 | **R7** gained a test ("is the result wrong, or is the entry missing?"). **R5** now names paywalled basic controls (shuffle-off, queue, skip limit) as `monetisation`. **R8** places a dead or vanished control in `stability`. **R4** excludes complaints used rhetorically to praise the present. **§4** replaced the anchor table with a five-step ladder. §7 rewritten: four questions settled, three left open. | Pilot completed (25/25): 4 hits on the usability/function_content boundary, 3 paywalled-control reviews, 4 dead-control reviews, **0 of 25 items scored above 3** so the top of the scale was unreachable, and one review (`10_576`) whose only "complaint" existed to praise the present. | Two pilot items changed category under R8 (`10_233`, `10_722` → `stability`) and one under R4 (`10_576` → `none`). Every severity was re-scored against the ladder: **8 of 20 moved up, two of them by three points, and all five levels are now in use** — so the five-point scale stays. |
| 2026-11-29 | v0.3 | **Removed `funnel_stage`.** The output contract is five fields: category, severity, confidence, evidence, is_new. | It entered neither research question, it never touched the ranking, and it has no validation path inside the annotation budget: deciding "at which stage would this issue make the user leave" from one review cannot be checked with 50 items. Displaying it would have meant shipping an unmeasured claim. The proposal lists it (item 17), so the report discloses the removal. | Extraction prompt, `gold_50.csv` and the Fix List each lose one column; §5 and §6 renumbered from §6 and §7. The rules table was also cleaned up, 11 to 9: the ads-versus-price half of R5 stopped deciding a category once both sit in `monetisation`; R11 merged into the evidence rule; and R6 and R9 restated what section 2 already defines, so they became one tie-break rule (money versus the channel it arrives through) and section 3 now holds procedures and boundaries only. R9 also says who owns `confidence` -- the model, not the annotator, because the gold CSV carries no such column -- and section 6 pre-commits to removing the field if the Day 7 calibration table shows accuracy does not rise with it. |

## Assumptions set on Day 1, revisited

- [x] ~~10 subtypes are enough: does any review fail to fit any of them?~~ **Withdrawn in v0.1.** The question dissolved when the subtypes stopped being a field.
- [x] Real share of `none`: **4 of 25** sampled reviews were `none`, all 4–5★ → projected ≈8% of the 1,000. The "pure praise" bucket is load-bearing, not decorative.
- [x] Does `playback_offline` need splitting? **Moot in v0.1** — it is a description now, not a class.
- [x] Can severity 3 and 4 be told apart? **The blurred boundary was 2 versus 3**, and 4 was never used at all. §4 now uses a ladder; whether the 1–5 scale survives depends on the re-score.

## Pilot evidence, by number

- 25 labelled, 5 per star level, drawn from the 945 reviews that are not in the gold set (seed 7, disjoint by assertion).
- Category spread: function_content 7 / usability 6 / monetisation 6 / none 4 / stability 2. No category exceeded 28%, so no category is a dumping ground.
- 7 of 25 flagged `hard`; 22 of 25 carry an annotator's note.
- Severity used only 1, 2, 3 (1×, 11×, 9×); it tracked the star rating monotonically (1★ 2.80 → 4★ 1.75), so the scores are not noise — the scale's top was simply unreachable.

## Still open

- [x] ~~**Severity scale width.** Cut 1–5 to 1–3 if the re-score produces no 4 or 5.~~ The ladder re-score used all five levels (1×1, 4×2, 8×3, 5×4, 2×5), so the scale stays at five. Mean severity now differs by category (monetisation 3.40, usability 3.40, stability 3.25, function_content 2.67), which is what keeps the priority order from collapsing into the share order.
- [ ] **Shuffle placement.** `function_content` (selection logic) rather than `stability` (playback behaviour). Watch the gold set for disagreement.
- [ ] **Unvalidated priority formula.** `share × mean severity` drives the Fix List and RQ2. If severity carries no variance, the priority order collapses into the share order and RQ2 stops being independent of RQ1.
