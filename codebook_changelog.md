# Codebook changelog

One row per change, and **why** matters more than what: the report has to show that the annotation standard was iterated, not invented once.

| Date | Version | Change | Reason | Effect |
|---|---|---|---|---|
| 2026-11-29 | v0 | Created 5 categories / 10 subtypes; added the `none` bucket; fixed severity anchors 1–5 and the funnel-stage decision order; `evidence` must be verbatim | Day 1: the codebook is the shared basis for both the extraction prompt and the hand annotation | To be validated on the 50 gold reviews (Day 5); whether `none` enters the confusion matrix is open, see codebook §7 |

## Assumptions set today, to be checked on Day 5

- [ ] 10 subtypes are enough: does any review in the 50 fail to fit any of them?
- [ ] Real share of `none`: if 5★ reviews rarely turn out to be `none`, the "pure praise" assumption was too optimistic.
- [ ] Does `playback_offline` need splitting into "playback failure" / "offline download"?
- [ ] Can severity 3 and severity 4 be told apart reliably? That is the boundary most likely to blur.
