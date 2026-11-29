# Codebook v0 — Issue taxonomy for Spotify app reviews

> Version **v0** · Created 2026-11-29 (Day 1) · Status: **to be validated in the first annotation round (Day 5)**
> Change history: `codebook_changelog.md`. Scope and locked decisions: `PROJECT_CONTEXT.md`.

## 0. Who reads this

One set of labels serves three consumers, so every definition has to be short enough to fit in a prompt and precise enough for a human to apply:

1. **The model** — from Day 2, sections §1–§3 are concatenated into the extraction prompt.
2. **The human coder (me)** — Day 5–6 I label 50 gold reviews with the same rules, otherwise RQ1 compares the model against an inconsistent standard.
3. **Readers (instructor / interviewer)** — the report must be able to state in one sentence what "crash" means and what "performance" means.

**One primary label per review** (see R1). Unit of analysis = one review; aggregation = category × version window.

## 1. Label space

| Level | Values | Used for |
|---|---|---|
| `category` (required) | `stability` / `usability` / `function_content` / `monetisation` / `service_governance` / `none` | RQ1 is evaluated at this level (5 issue categories + the `none` bucket) |
| `subtype` (optional) | the 10 subtypes in §2 | error analysis only (`eval/ERRORS.md`), **not** part of RQ1 |
| `funnel_stage` | `acquisition` / `activation` / `retention` / `monetisation` | the "affected stage" column of the Fix List |
| `severity` | integer 1–5 | priority ranking (share × mean severity) |
| `confidence` | 0.0–1.0 | rows below 0.6 get human review; also reported as the "unreliable zone" |
| `evidence` | verbatim quote, ≤ 25 words | proves the label is not invented |

**On `none`:** it is not a sixth issue type, it is the "**no actionable issue**" bucket. Without it, a pure-praise 5★ review is forced into an issue category, and the false-positive rate of RQ1 stops being measurable. Evaluation reports P/R/F1 for each of the 5 categories and reports `none` separately (§7 lists what is still open).

## 2. Five categories / ten subtypes

Each entry has a **definition**, a **positive** example (this really is the category) and a **negative** example (looks similar, belongs elsewhere — this is what reduces mislabelling).

### 1. `stability` — the app itself does not run

#### 1.1 `crash`
**Definition:** the app terminates abnormally, force-closes, freezes without responding, or dies on launch. The test is that **the app is gone or hung**, not that "playback stopped".
- Positive (`10_41`, 1★): `Crashes, none stop.`
- Negative (`10_11`, 1★): `It keeps stopping midway through my songs` → playback interrupted, app still alive → `playback_offline`.

#### 1.2 `performance`
**Definition:** slow, laggy, long loading, delayed response to taps, high memory use. The test is **works, but slowly**.
- Positive (`10_16`, 1★): `sometimes it takes up to 30 seconds to even begin`
- Negative (`10_92`, 1★): `it closes randomly` → outright exit is `crash`, not slowness.

#### 1.3 `playback_offline`
**Definition:** playback behaviour itself is wrong — skips, restarts, does not continue to the next track, no audio, downloaded music will not play offline, wrong progress.
- Positive (`10_10`, 2★): `Offline playlists have a hard time playing offline`
- Negative (`10_74`, 2★): `4 ads for every 3 songs is too much` → advertising, not playback.

### 2. `usability` — usable, but awkward

#### 2.1 `navigation`
**Definition:** cannot find things, too many levels, not intuitive after a redesign, home screen is disorganised, extra taps, demands to roll back to the previous layout.
- Positive (`10_1`, 2★): `it is just a long line of playlists and podcasts with no organization` / `significantly harder to navigate`
- Negative (`10_13`, 4★): `you can't create folders for your playlists` → a missing capability → `missing_feature`.

#### 2.2 `notifications`
**Definition:** problems with notifications and pushes themselves — lock-screen / notification-bar playback controls that stop working, too many pushes, missing notifications.
- Positive (`10_95`, 2★): `When I show notifications it removes the feature to play the song completely when it stops`
- Negative (`10_8`, 3★): `you have to listen to ads every few songs` → in-app advertising → `ads`.

### 3. `function_content`

#### 3.1 `missing_feature`
**Definition:** a capability the user wants does not exist, or a specific feature is explicitly asked to be brought back (folders, sleep timer, lyrics, home-screen widget, an opt-out of the new design).
- Positive (`10_13`, 4★): `On the app, you can't create folders for your playlists.`
- Negative (`10_216`, 2★): `I am no longer able to quickly find the music and artists` → "cannot find" → `navigation`.

#### 3.2 `content_recommendation`
**Definition:** recommendation / algorithm quality is poor (repetitive, recommending what the user skips, inserting unwanted tracks into playlists), shuffle plays the same few songs, catalogue gaps, bad search matching.
- Positive (`10_52`, 4★): `the shuffle plays the same handful of songs every time`
- Negative (`10_202`, 1★): `they need to bring back the previous version` → about the redesign → `navigation`.

### 4. `monetisation`

#### 4.1 `ads`
**Definition:** the amount, frequency, timing or placement of ads is annoying; the free tier is unusable because of ads; ads or sponsored cards persist after paying.
- Positive (`10_74`, 2★): `There is too many ads... 4 ads for every 3 songs is too much`
- Negative (`10_111`, 2★): `Takes my money for minimal work` → money vs value → `pricing_subscription`.

#### 4.2 `pricing_subscription`
**Definition:** price, value for money, free/paid differences, trial and cancellation, unclear subscription terms.
- Positive (`10_111`, 2★): `Takes my money for minimal work, if it works at all.`
- Negative (`10_24`, 1★): `Ads everywhere, I played one song, and had 3 30 second ads` → `ads`.

### 5. `service_governance`

#### 5.1 `support_account`
**Definition:** sign-in / sign-out, account sync, switching devices, payment method failing to bind, account downgraded or banned, support not responding or passing the blame around.
- Positive (`10_152`, 1★): `tried updating payment information, but Spotify's barely functional software wouldn't accept the new payment method`
- Negative (`10_41`, 1★): `Crashes, none stop.` → `crash`.

### 6. `none`
**Definition:** no actionable issue — pure praise, only describing a usage scenario, or pure emotion with no identifiable object.
- Positive (`10_162`, 5★): `I've been using Spotify for a year now and I love it.`
- Negative (`10_37`, **5★**): `I don't like the recent updates. I can't access my stations from the homepage now!` → high rating, but a concrete complaint → `navigation`. **The star rating is not the label (R3).**

## 3. Decision rules

| # | Rule |
|---|---|
| **R1** | One review = one `category`. Multi-issue reviews are not split, to avoid double counting. |
| **R2** | When several issues appear, label the one that would make the user uninstall or drop a star; if tied, the one with the most text; if still tied, the one mentioned first. |
| **R3** | **The star rating does not decide the label.** A 5★ review can contain a complaint (label the complaint); a 1★ review can be pure emotion (label `none`). |
| **R4** | Label only actionable issues. Pure venting, pure description, pure recommendation → `none`. |
| **R5** | Ad experience → `ads`; price / terms / value for money → `pricing_subscription`. |
| **R6** | Notification and push behaviour → `notifications`; in-app ad placements → `ads`. |
| **R7** | Layout / cannot find / not intuitive / roll back the redesign → `navigation`; a capability does not exist → `missing_feature`. |
| **R8** | Slow or laggy → `performance`; playback goes wrong (skips, stops, no sound, offline fails) → `playback_offline`; app exits or hangs → `crash`. |
| **R9** | Account access, payment method failing to bind, support → `support_account`; price and subscription terms → `pricing_subscription`. |
| **R10** | `evidence` must be copied verbatim from the review (may be truncated, `...` joins fragments, never paraphrased or stitched together). If no verbatim evidence exists, set `confidence` ≤ 0.4. |
| **R11** | When unsure: apply R2, then set `confidence` < 0.6 and record the reason in the `notes` column of the gold CSV. |

## 4. `severity` anchors (1–5)

| Score | Meaning | Example |
|---|---|---|
| 5 | Unusable / data or money lost | cannot sign in, no audio at all, double charged |
| 4 | Core flow broken, only workarounds | every song cuts out halfway, offline downloads will not play |
| 3 | Capability limited, extra steps needed | cannot find a playlist, bad search, broken shuffle |
| 2 | Clear friction, task still achievable | too many ads, annoying pushes |
| 1 | Cosmetic / detail complaint | ugly icon, harsh dark mode, machine-translated strings |

> Ranking uses `share × mean severity` (landed on Day 8), so calibration between items of the same category matters more than absolute precision.

## 5. `funnel_stage`

| Value | Meaning | Cue |
|---|---|---|
| `acquisition` | lost before installing / while deciding | "heard about it", "friend recommended", "compared with other apps and did not try" |
| `activation` | installed, never got it working | crash on first open, sign-up or playlist import fails, cannot find the entry point |
| `retention` | eroded during daily use | "used it for X years, but lately", "every time" |
| `monetisation` | affects paying, renewing or cancelling | mentions premium, price, cancelling, free-tier limits |

Decision order: **at which stage would this issue make the user leave**. A crash on first open = `activation`; the same crash in daily use = `retention`. `pricing_subscription` and `ads` default to `monetisation`, unless the review explicitly says "because of the ads I did not install it" → `acquisition`.

## 6. Output contract (the model must return exactly one JSON object)

```json
{
  "category": "stability",
  "subtype": "crash",
  "funnel_stage": "retention",
  "severity": 4,
  "confidence": 0.86,
  "evidence": "Crashes, none stop.",
  "is_new": null
}
```

- `category` must be one of the 6 values in §1; `subtype` must be one of the 10 subtypes, and **`subtype` is `null` when `category` is `none`**.
- `is_new` is always `null` at extraction time: it is a **version-level** property (new in this release vs already present), computed on Day 8 from coarsened version windows, never from a single review.
- Unparseable output → retry; if it still fails, record `category = "parse_error"` and append to `logs/repair.log` (excluded from statistics).

## 7. Known ambiguities / open questions (revisit after Day 5 annotation)

1. **Does `none` belong in the confusion matrix?** Working assumption: yes, reported as an extra row/column, while the 5-category metrics stay 5-category. Decide after seeing how many `none` items the 50 gold reviews actually contain.
2. **One primary label per review** systematically under-counts total volume (e.g. "it crashes and the ads are awful" is recorded as a crash only). This must appear in the report's limitations.
3. **`playback_offline` merges "playback failure" and "offline download"**, which is coarse. If mislabels concentrate here, split it into two subtypes on Day 6 (same category, so RQ1 is unaffected).
4. **Shuffle is filed under `content_recommendation`** as a compromise: it is both a playback behaviour and a recommendation-quality problem. Judge by "what the user is complaining about: the selection logic".
5. **`none` vs low confidence** can be confused: label `none` with low confidence rather than guessing an issue.
