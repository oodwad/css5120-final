# Codebook v0.7 — Issue taxonomy for Spotify app reviews

> Version **v0.7** · Created 2026-11-29 · Change history: `codebook_changelog.md`

## 0. Who reads this

1. **The model** — §1–§5 are the extraction prompt, sent verbatim. The only text around it is one line naming the task, because a codebook handed over without one reads as reference material rather than an instruction.
2. **The human coder (me)** — the 50 gold reviews are labelled with the same rules.
3. **Readers (instructor / interviewer)** — the report has to say in one sentence what "stability" means.

**The unit of analysis is one review**: one label per review (R1). Aggregation happens later, by category within a version window.

## 1. Label space

| Field | Values | What it is |
|---|---|---|
| `category` (required) | `stability` / `product_experience` / `monetisation` / `service_governance` / `none` | what the review is about — §2 |
| `severity` | integer 1–5 | what the issue costs the user — §4 |
| `confidence` | 0.0–1.0 | the model's own self-report |
| `evidence` | verbatim quote, one sentence (~25 words) | proves the label is not invented |

`none` is the "**no actionable issue**" bucket, not a fifth issue type. When nothing actionable is present it is the correct answer, not a failure to decide (§2.5).

## 2. Four categories

Each entry has a definition, its typical manifestations (never recorded as a field) and examples.

### 1. `stability` — the app stops working

**Definition:** the app itself stops working — it terminates, hangs, or cannot play at all (no audio, nothing responds). The failure is that the app is not running or not producing sound. A defect in how a feature behaves while the app still runs and still plays — a stutter, a wrong value on screen, a device it misdetects, a volume that misbehaves, one control that has stopped responding — is `product_experience` (§2.2), not `stability`.

**Typical manifestations** (one category; they differ in `severity`, not in label):
- *crash* — the app disappears or hangs: `Crashes, none stop.`
- *no playback* — no audio at all; offline downloads that will not play
- *frozen app* — the screen is black or the whole app is unresponsive

- Positive, crash (`10_41`, 1★): `Crashes, none stop.`
- Positive, dead control (`10_926`, 1★): `The entire screen becomes black and unresponsive`
- Negative (`10_1`, 2★): `it is just a long line of playlists and podcasts with no organization` → the app runs; the layout is the problem → `product_experience`
- Negative (`10_13`, 4★): `you can't create folders for your playlists` → the capability never existed → `product_experience`

### 2. `product_experience` — the app works, but its surface or its offer gets in the way

**Definition:** the app runs — it launches, plays and does not crash — but the user cannot find things, needs extra steps, a capability is missing or was taken away, a feature misbehaves while the app still runs (a wrong value, a misdetected device, a misbehaving volume, one control that does not respond), or what the app recommends, searches or shuffles is poor. Removal belongs here even when the review reports it as a button that vanished: nothing malfunctioned, something was taken away (R7).

**Typical manifestations:**
- *navigation* — cannot find things, too many levels, not intuitive after a redesign, extra taps, demands to roll back the previous layout
- *notifications* — lock-screen or notification-bar playback controls that stop working, too many pushes, missing notifications
- *missing or removed feature* — folders, a sleep timer, lyrics, a home-screen widget, an option an update took away
- *content & recommendation* — repetitive recommendations, shuffle playing the same few songs, unwanted tracks inserted into playlists, catalogue gaps, bad search matching

- Positive, navigation (`10_1`, 2★): `it is just a long line of playlists and podcasts with no organization` / `significantly harder to navigate`
- Positive, missing feature (`10_13`, 4★): `On the app, you can't create folders for your playlists.`
- Positive, removed by an update (`10_722`, 4★): `The repeat option is replaced by the hide button and the rewind button is unavailable.`
- Positive, recommendation (`10_52`, 4★): `the shuffle plays the same handful of songs every time`
- Negative (`10_41`, 1★): `Crashes, none stop.` → the app stops working → `stability`
- Negative (`10_8`, 3★): `you have to listen to ads every few songs` → in-app advertising → `monetisation`
- Negative (`10_429`, 2★): `make it compulsory to get premium just to turn off shuffle` → the capability exists, it is paywalled → `monetisation`

### 3. `monetisation` — advertising, money, and what the paid tier gatekeeps

**Definition:** the ad experience, the price or the terms of the paid tier are the complaint, or a basic control has been moved behind the paid tier.

**Typical manifestations:**
- *ads* — amount, frequency, timing or placement of ads; the free tier unusable because of ads; ads or sponsored cards persisting after paying
- *pricing_subscription* — price, value for money, free/paid differences, trial and cancellation, unclear terms
- *paywalled control* — shuffle-off, the queue, a skip limit: the control exists but only for subscribers

- Positive, ads (`10_74`, 2★): `There is too many ads... 4 ads for every 3 songs is too much`
- Positive, paywalled control (`10_746`, 4★): `is it really necessary to make the queue and the option to turn off the shuffle a premium feature`
- Negative (`10_24`, 1★): `Ads everywhere, I played one song, and had 3 30 second ads` → still `monetisation`: ads and price share the category

### 4. `service_governance` — accounts and support

**Definition:** the relationship with Spotify as a service fails — access, identity, payment binding, or support.

**Typical manifestations:**
- *support_account* — sign-in / sign-out, account sync, switching devices, a payment method that will not bind, account downgraded or banned, support that does not respond or passes the blame around

- Positive (`10_152`, 1★): `tried updating payment information, but Spotify's barely functional software wouldn't accept the new payment method`
- Negative (`10_41`, 1★): `Crashes, none stop.` → `stability`

### 5. `none` — no actionable issue

**Definition:** pure praise, a usage scenario with no complaint, or pure emotion with no identifiable object.

- Positive (`10_162`, 5★): `I've been using Spotify for a year now and I love it.`
- Positive, rhetorical complaint (`10_576`, 5★): `id have to question wether I should waste my precious few skips` → past friction used to praise the present, closing with `It's a good app` → `none`
- Negative (`10_37`, **5★**): `I don't like the recent updates. I can't access my stations from the homepage now!` → a concrete complaint → `product_experience`. **The star rating is not the label (R3).**

## 3. Decision rules

| # | Kind | Rule |
|---|---|---|
| **R1** | procedure | One review = one `category`. Multi-issue reviews are not split. |
| **R2** | procedure | When several issues appear, label the one that would make the user uninstall or drop a star; if tied, the one with the most text; if still tied, the one mentioned first. |
| **R3** | procedure | **The star rating does not decide the label.** A 5★ review can contain a complaint (label the complaint); a 1★ review can be pure emotion (label `none`). |
| **R4** | procedure | Label only actionable issues. Pure venting, pure description, pure recommendation → `none`. A complaint used rhetorically to praise the present — past friction, resolved or traded away — is not an issue. |
| **R5** | boundary | **A basic control moved behind the paid tier** (shuffle-off, the queue, a skip limit) is `monetisation`, not `product_experience`, even when the review phrases it as "bring the feature back". The capability exists; what changed is who may use it. R5 outranks R7 and §2.2: if the review says or hints that the control is now a premium feature, the label is `monetisation` however the loss is worded. |
| **R6** | boundary | `monetisation` covers the price and the ad load itself. A complaint about how the app communicates (pushes, notifications) is `product_experience`; a complaint about access — signing in, a payment method that will not bind, support — is `service_governance`. |
| **R7** | boundary | The app **failing to run or to play at all** is `stability`. A feature that **behaves wrongly while the app still runs** — a stutter, a wrong value, a misdetected device, a misbehaving volume, one control that does not respond — is `product_experience` (§2.2). The line is whether the app works, not whether a sentence mentions a malfunction: a quoted bug sentence does not by itself make the label `stability`. A capability that is gone is `product_experience` as before. |
| **R8** | evidence | `evidence` is the span that best shows why the label applies, copied verbatim from the review: the sentence that states the problem, not the greeting or the closing line. Aim for one sentence, around 25 words - short enough to check at a glance. Truncation is allowed, `...` may join fragments, paraphrase and stitching are not. A label with no verbatim quote is capped at `confidence` 0.4. When a review genuinely fits two categories, apply R2. `confidence` is the model's self-report; the human coder does not score it. |

## 4. `severity` — a five-step ladder (1–5)

> **Can the user still do the thing they came to do?**

| Score | Answer | Examples (from different categories) |
|---|---|---|
| **5** | The whole app is out; money or data is lost; or the review says the user uninstalled or switched | cannot sign in at all; no audio ever; double charged; paying for premium and still shown ads; `I moved over to Tidal` |
| **4** | No — and there is no way around it, so that use is given up | rewind/fast-forward gone (`product_experience`); a filter that breaks on every use (`stability`); cannot remove an unwanted show, so you stop trying new ones (`product_experience`) |
| **3** | No — but a detour gets it done | queue paywalled, so you add songs to a playlist first (`monetisation`); home screen unusable, so you always go through search (`product_experience`); re-queueing a played song takes "gymnastics" (`product_experience`) |
| **2** | Yes — it just annoys | more ads than before; repetitive recommendations; lag; too many pushes |
| **1** | Yes, and the only problem is how it looks | ugly icon; harsh dark mode; machine-translated strings |

**Feature requests** — a capability that never existed — go through the same ladder with a different question: **does its absence change what the user does?**

- a wish only → **2**
- the task is degraded, or needs a detour → **3**
- the user has stopped doing something they used to do because of it → **4**
- never **5**: a missing capability cannot take the whole app out

Score from evidence in the text: `10_475` asks for three options and never says it changed anything, so 3; `10_65` says `I don't try out new shows as often`, so 4.

**Calibration:** score the consequence, not the code — what the user can no longer do, not how hard it would be to repair.

## 5. Output contract (the model returns exactly one JSON object)

```json
{
  "category": "stability",
  "severity": 4,
  "confidence": 0.86,
  "evidence": "Crashes, none stop.",
  "is_new": null
}
```

- `category` is one of the 5 values in §1. The manifestations in §2 are routes to a category, not additional fields.
- `is_new` is always `null` at extraction time: it is a version-level property, computed from coarsened version windows (`src/version.py`), never from a single review.

## 6. Known limitations and open questions

1. **One primary label per review** under-counts total volume: "it crashes and the ads are awful" is recorded as a crash only. Report it as a limitation.
2. **`shuffle` sits on a category boundary.** It is filed under `product_experience`; a complaint about playback order itself is `stability`. Judge by what the user is complaining about.
3. **`none` is not a failure to decide.** When nothing actionable can be found, `none` is the answer; record in `notes` what made it borderline.
4. **A quote is checked, not trusted.** Every fragment (`...` allowed) must appear in the review; otherwise one retry, and a record that still fails keeps its label with `confidence` capped at 0.4 (R8). The check proves the words exist, not that the best span was chosen. Length is not enforced: a long quote is stored as written, and the interface truncates what it shows.
5. **A lock-screen control sits on two rules.** R6 sends notification behaviour to `product_experience`; under R7 a single control that stops responding is a feature defect, so `product_experience`.
6. **`confidence` is uncalibrated.** Before it is displayed, bucket the 50 gold items by reported confidence and compare accuracy across buckets. If accuracy does not rise with confidence, the field leaves the schema.
