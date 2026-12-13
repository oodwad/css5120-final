# Codebook — the label space, v0 → v0.7

## 1 · v0 → v0.3: the label space

- **Asked:** does the codebook hold on real reviews? — 25 reviews hand-labelled, five per star, seed 7.
- **Changed:** the two-level space was dropped: `subtype` stopped being a field and the ten subtype names became prose "typical manifestations" inside each category, so one review carries one label. `none` was added for praise. R7 gained a test — "is the result wrong, or is the entry missing?". Paywalled basic controls (shuffle-off, queue, skip limit) moved to `monetisation`; a dead or vanished control moved to `stability`. The severity anchor table was replaced by a five-step ladder.
- **Got:** v0.3. The pilot had returned 5 of 5 labels as subtype names and 0 of 20 severities above 3; after the ladder, 8 of 20 moved up and all five levels were in use.

## 2 · The codebook becomes the prompt

- **Asked:** can `codebook.md` be the prompt, with no second file?
- **Changed:** measured §1–§5 at 11,061 characters and moved out the four passages that are not about judging one review — the `Used for` column, the `none` corpus share, the ranking formula and the parse-failure procedure. §0 now states that §1–§5 are the prompt.
- **Got:** one file serving as the instructions; the class prior and the ranking motive stay outside it.

## 3 · v0.4: the quote rule

- **Asked:** is the 25-word cap a labelling rule or a layout rule — and does the code check the quote at all?
- **Changed:** the cap became a target for choosing the span rather than a length the pipeline enforces: the file stores the model's quote whole and the interface truncates it. Every `...`-separated fragment must now appear in the review text; a failure is retried once, then the record is kept with `confidence` capped at 0.4.
- **Got:** retries fell from 9% to 0.7% of reviews; 370 of the 1,000 stored quotes run past 25 words and are kept verbatim.

## 4 · v0.5: a contradiction

- **Asked:** RQ1 on the 50 gold reviews — where is the error concentrated?
- **Changed:** a capability that an update removed became `function_content`; `stability` kept what is still on screen and does not respond; R5 outranks both when the loss is a paywall. A 50-review pilot then decided whether the 1,000 were worth re-labelling.
- **Got:** 23/44 → 25/44 on the pilot, two reviews fixed and none broken; the corpus regenerated rather than mixed with rows from the previous text.

## 5 · v0.6: two categories merged

- **Asked:** are the categories themselves the problem?
- **Changed:** `usability` and `function_content` became `product_experience` — "awkward to use" and "a feature is missing or was removed" are one label. The boundary rule between them was removed, the rules renumbered 1–8, and the labels renamed in place in the gold set and in the rows; no re-run, no re-labelling.
- **Got:** 26/44 → 33/44, macro F1 0.82, and ρ from 0.05 to 0.80.

## 6 · v0.7: stability narrowed

- **Asked:** why did a fresh run of the v0.6 text score 30/44 when the renamed labels scored 33/44?
- **Changed:** `stability` now means the app stops working; a feature that misbehaves while the app still runs — a wrong value, a misdetected device, a misbehaving volume, one control that does not respond — is `product_experience`. §2.1, §2.2, R7 and §6 follow. The pattern behind the change came from the sub-agent in `06-extensions.md`.
- **Got:** 38/44 = 86.4%, ρ 0.80, `stability` precision 0.50 → 0.86, disagreements 14 → 6.
