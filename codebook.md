# Codebook v0.2 — Issue taxonomy for Spotify app reviews

> Version **v0.2** · Created 2026-11-29 (Day 1), revised twice on 2026-11-29 after a 25-item pilot round
> Change history: `codebook_changelog.md`. Scope and locked decisions: `PROJECT_CONTEXT.md`.

## 0. Who reads this

One set of labels serves three consumers, so every definition has to be short enough to fit in a prompt and precise enough for a human to apply:

1. **The model** — from Day 2, §1–§3 are concatenated into the extraction prompt.
2. **The human coder (me)** — I label the 50 gold reviews with the same rules, otherwise RQ1 compares the model against an inconsistent standard.
3. **Readers (instructor / interviewer)** — the report must be able to state in one sentence what "stability" means and what "monetisation" means.

**One primary category per review** (see R1). Unit of analysis = one review; aggregation = category × version window.

## 1. Label space

| Field | Values | Used for |
|---|---|---|
| `category` (required) | `stability` / `usability` / `function_content` / `monetisation` / `service_governance` / `none` | RQ1 (per-category P/R/F1), RQ2 (priority ranking), and the Fix List |
| `funnel_stage` | `acquisition` / `activation` / `retention` / `monetisation` | the "affected stage" column of the Fix List |
| `severity` | integer 1–5 | priority ranking (share × mean severity) — **half of RQ2**, see §4 |
| `confidence` | 0.0–1.0 | rows below 0.6 get human review; also reported as the "unreliable zone" |
| `evidence` | verbatim quote, ≤ 25 words | proves the label is not invented |

**On `none`:** it is not a sixth issue type, it is the "**no actionable issue**" bucket. Without it, a pure-praise 5★ review is forced into an issue category, and the false-positive rate of RQ1 stops being measurable. **The pilot settled the open question**: 4 of 25 sampled reviews were `none`, all of them 4–5★, which projects to roughly 8% of the 1,000 — so `none` enters the confusion matrix as an extra row, and the 5-category metrics stay 5-category.

### Why five categories and not ten

v0 had five categories **over** ten subtypes, and `subtype` was a second field to fill. The pilot killed that design:

1. **Two levels invite the wrong one.** 5 of 5 labels came back as subtype names instead of category names. A label space that invites the wrong answer is a defect, not user error.
2. **Fifty gold reviews cannot support ten classes.** RQ1 computes P/R/F1 *per class*: ten classes over 50 items averages five per class, and with realistic skew several classes hold 0–2 items, where one error swings F1 by 0.3.
3. **The subtypes were never evaluated.** RQ1, RQ2 and the Fix List all operate on the five categories.

So the ten subtype names survive as **descriptions** in §2 but are **not a recorded field**. If the gold set were ever enlarged to ~200 items, finer categories would become defensible; at 50 they are not.

## 2. Five categories

Each entry has a **definition**, the **typical manifestations** that v0 recorded as subtypes (useful while deciding, never recorded), a **positive** example, and a **negative** example (looks similar, belongs elsewhere — this is what reduces mislabelling).

### 1. `stability` — the app does not do its own job

**Definition:** the app's own operation fails. It terminates, hangs, runs slowly, plays audio wrongly, **or a control / function stops responding or disappears**. The failure is in *how the app runs* — not in what it offers, how it is laid out, or what it costs.

**Typical manifestations** (all the same category — they differ in `severity` and `funnel_stage`, not in label):
- *crash* — the app disappears or hangs: `Crashes, none stop.`
- *performance* — works, but slowly: `sometimes it takes up to 30 seconds to even begin`
- *playback / output* — skips, restarts, no audio, offline downloads that will not play, wrong progress, sound that degrades while the track plays (choppy, muffled, low bitrate)
- *dead control* — a button or function stops responding or vanishes: a search bar that does nothing, repeat/rewind buttons that are replaced or missing, a filter that shows a spurious warning every time

- Positive, crash (`10_41`, 1★): `Crashes, none stop.`
- Positive, dead control (`10_722`, 4★): `The repeat option is replaced by the hide button and the rewind button is unavailable.`
- Negative (`10_1`, 2★): `it is just a long line of playlists and podcasts with no organization` → the app runs; the layout is the problem → `usability`
- Negative (`10_13`, 4★): `you can't create folders for your playlists` → the capability never existed → `function_content`

### 2. `usability` — the app works, but is awkward

**Definition:** the user cannot find things, needs extra steps, or the layout / notification behaviour gets in the way. Something is there and works, it just does not work smoothly.

**Typical manifestations:**
- *navigation* — cannot find things, too many levels, not intuitive after a redesign, home screen disorganised, extra taps, demands to roll back to the previous layout
- *notifications* — lock-screen / notification-bar playback controls that stop working, too many pushes, missing notifications

- Positive (`10_1`, 2★): `it is just a long line of playlists and podcasts with no organization` / `significantly harder to navigate`
- Negative (`10_722`, 4★): `the rewind button is unavailable` → the control is gone, that is not a layout problem → `stability`
- Negative (`10_8`, 3★): `you have to listen to ads every few songs` → in-app advertising → `monetisation`

### 3. `function_content` — what the app offers or recommends

**Definition:** a capability the user wants **never existed or was removed**, or the quality of what the app recommends / searches / shuffles is poor. A capability that exists but is locked behind the paid tier is **not** this category (see R5).

**Typical manifestations:**
- *missing_feature* — folders, sleep timer, lyrics, home-screen widget, an opt-out of the new design
- *content_recommendation* — repetitive recommendations, shuffle plays the same few songs, unwanted tracks inserted into playlists, catalogue gaps, bad search matching

- Positive (`10_13`, 4★): `On the app, you can't create folders for your playlists.`
- Positive (`10_52`, 4★): `the shuffle plays the same handful of songs every time`
- Negative (`10_177`, 2★): `when I try to search up a song it just shows me a playlist` → the search exists and runs, it returns the wrong thing → **still `function_content`** (bad matching), see R7
- Negative (`10_429`, 2★): `make it compulsory to get premium just to turn off shuffle` → the capability exists, it is paywalled → `monetisation`

### 4. `monetisation` — advertising, money, and what the paid tier gatekeeps

**Definition:** the ad experience, the price, the terms of the paid tier are the complaint, **or** a basic control has been moved behind the paid tier.

**Typical manifestations:**
- *ads* — amount, frequency, timing or placement of ads; the free tier unusable because of ads; ads or sponsored cards persisting after paying
- *pricing_subscription* — price, value for money, free/paid differences, trial and cancellation, unclear subscription terms
- *paywalled control* — shuffle-off, the queue, a skip limit: the control exists but only for subscribers

- Positive, ads (`10_74`, 2★): `There is too many ads... 4 ads for every 3 songs is too much`
- Positive, paywalled control (`10_746`, 4★): `is it really necessary to make the queue and the option to turn off the shuffle a premium feature`
- Negative (`10_24`, 1★): `Ads everywhere, I played one song, and had 3 30 second ads` → same category, different manifestation — see R5

### 5. `service_governance` — accounts and support

**Definition:** the relationship with Spotify as a service fails: access, identity, payment binding, or support.

**Typical manifestations:**
- *support_account* — sign-in / sign-out, account sync, switching devices, a payment method that will not bind, account downgraded or banned, support that does not respond or passes the blame around

- Positive (`10_152`, 1★): `tried updating payment information, but Spotify's barely functional software wouldn't accept the new payment method`
- Negative (`10_41`, 1★): `Crashes, none stop.` → `stability`

### 6. `none` — no actionable issue

**Definition:** pure praise, a usage scenario with no complaint, or pure emotion with no identifiable object.

- Positive (`10_162`, 5★): `I've been using Spotify for a year now and I love it.`
- Positive, rhetorical complaint (`10_576`, 5★): `id have to question wether I should waste my precious few skips` → past friction used to praise the present, closing with `It's a good app` → no current request → `none` (R4)
- Negative (`10_37`, **5★**): `I don't like the recent updates. I can't access my stations from the homepage now!` → high rating but a concrete complaint → `usability`. **The star rating is not the label (R3).**

## 3. Decision rules

| # | Rule |
|---|---|
| **R1** | One review = one `category`. Multi-issue reviews are not split, to avoid double counting. |
| **R2** | When several issues appear, label the one that would make the user uninstall or drop a star; if tied, the one with the most text; if still tied, the one mentioned first. |
| **R3** | **The star rating does not decide the label.** A 5★ review can contain a complaint (label the complaint); a 1★ review can be pure emotion (label `none`). |
| **R4** | Label only actionable issues. Pure venting, pure description, pure recommendation → `none`. **A complaint used rhetorically to praise the present — past friction, resolved or traded away ("I used to ration my skips, now I pay") — is not an issue.** |
| **R5** | Ad annoyance and "is it worth the money" are both `monetisation`, as is **a basic control moved behind the paid tier** (shuffle-off, queue, skip limit) — even when the review phrases it as "bring the feature back". The distinction between them only matters for `severity` and the Fix List wording. |
| **R6** | Notification and push behaviour → `usability`; in-app ad placements → `monetisation`. |
| **R7** | **The test is "is the result wrong, or is the entry missing?"** A search that returns a playlist instead of the track, or a filter that returns the wrong items → `function_content`. A feature you cannot locate or that needs extra taps → `usability`. A capability that never existed → `function_content`. |
| **R8** | **Anything malfunctioning in the app's own operation is `stability`**: a crash, slowness, wrong playback, or **a control that stops responding or disappears**. The distinctions among them only change `severity` (§4). |
| **R9** | Account access, a payment method that will not bind, support → `service_governance`; price and subscription terms → `monetisation`. |
| **R10** | `evidence` must be copied verbatim from the review (may be truncated, `...` joins fragments, never paraphrased or stitched together). If no verbatim evidence exists, set `confidence` ≤ 0.4. |
| **R11** | When unsure: apply R2, then set `confidence` < 0.6 and record the reason in the `notes` column of the gold CSV. |

## 4. `severity` — a ladder, not an anchor table (1–5)

v0.1 used an anchor table whose 4-point examples were all `stability`, and in the pilot **not one of 25 items scored above 3**. The scale was being read as "how broken is the code" rather than "how much does this cost the user". The fix is a ladder with one question per step:

> **Can the user still do the thing they came to do?**

| Score | Answer | Examples (deliberately from different categories) |
|---|---|---|
| **5** | The whole app is out; money or data is lost; **or the review says the user uninstalled or switched** — churn is lost revenue, which is why it sits at 5 and not 4 | cannot sign in at all; no audio ever; double charged; paying for premium and still shown ads; `I moved over to Tidal` |
| **4** | No — and there is no way around it, so that use is given up | rewind/fast-forward gone (`stability`); a filter that breaks on every use (`stability`); can't remove an unwanted show, so you stop trying new ones (`function_content`) |
| **3** | No — but a detour gets it done | queue paywalled, so you add songs to a playlist first (`monetisation`); home screen unusable, so you always go through search (`usability`); re-queueing a played song takes "gymnastics" (`usability`) |
| **2** | Yes — it just annoys | more ads than before; repetitive recommendations; lag; too many pushes |
| **1** | Yes, and the only problem is how it looks | ugly icon; harsh dark mode; machine-translated strings |

**Feature requests** (a capability that never existed) go through the same ladder with a different question — **does its absence change what the user does?**

- a wish only → **2**
- the task is degraded, or needs a detour → **3**
- the user has stopped doing something they used to do because of it → **4**
- **never 5**: a missing capability cannot take the whole app out

The test is always evidence from the text. `10_475` asks for three options and never says it changed anything, so it scores 3; `10_65` says `I don't try out new shows as often`, which is the behaviour-change test met, so it scores 4.

**Calibration note:** after the ladder replaced the anchor table, **8 of the 20 scored items moved up, two of them by three points** (`10_220` 3→5, `10_934` 2→5), and the scale finally used all five levels. The fallback to a three-level scale was therefore dropped: the top of the scale had been unreachable because the anchors were written in `stability` terms, not because the data lacked severe cases.

> Ranking uses `share × mean severity`, and **RQ2 compares the resulting priority order against one built from human labels**, so `severity` is a research variable, not decoration.

## 5. `funnel_stage`

| Value | Meaning | Cue |
|---|---|---|
| `acquisition` | lost before installing / while deciding | "heard about it", "friend recommended", "compared with other apps and did not try" |
| `activation` | installed, never got it working | crash on first open, sign-up or playlist import fails, cannot find the entry point |
| `retention` | eroded during daily use | "used it for X years, but lately", "every time" |
| `monetisation` | affects paying, renewing or cancelling | mentions premium, price, cancelling, free-tier limits |

Decision order: **at which stage would this issue make the user leave**. A crash on first open = `activation`; the same crash in daily use = `retention`. `monetisation` and ad complaints default to `monetisation`, unless the review explicitly says "because of the ads I did not install it" → `acquisition`.

## 6. Output contract (the model must return exactly one JSON object)

```json
{
  "category": "stability",
  "funnel_stage": "retention",
  "severity": 4,
  "confidence": 0.86,
  "evidence": "Crashes, none stop.",
  "is_new": null
}
```

- `category` must be one of the 6 values in §1. There is no `subtype` field: the manifestations in §2 are ways to reach the category, not labels to record.
- `is_new` is always `null` at extraction time: it is a **version-level** property (new in this release vs already present), computed on Day 8 from coarsened version windows, never from a single review.
- Unparseable output → retry; if it still fails, record `category = "parse_error"` and append to `logs/repair.log` (excluded from statistics).

## 7. Open questions after the pilot

**Settled by the 25-item pilot:**

1. ~~Does `none` belong in the confusion matrix?~~ **Yes.** 4 of 25 were `none`, all 4–5★; projected ≈8% of the 1,000, so the gold set should contain 8–9 of them.
2. ~~Does `playback_offline` need splitting?~~ Moot — it is a description, not a class.
3. ~~Can severity 3 and 4 be told apart?~~ The blurred boundary was **2 versus 3**; §4 now uses a ladder.
4. ~~Where do broken controls go?~~ **`stability`** (R8).

**Still open:**

5. **One primary label per review** systematically under-counts total volume ("it crashes and the ads are awful" is recorded as a crash only). Report it as a limitation.
6. **Shuffle** is filed under `function_content` (selection logic) rather than `stability` (playback behaviour). Judge by "what the user is complaining about: the selection logic". Watch whether gold disagrees.
7. **`none` vs low confidence** can be confused: label `none` with low confidence rather than guessing an issue.
