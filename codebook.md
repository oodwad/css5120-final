# Codebook v0.3 — Issue taxonomy for Spotify app reviews

> Version **v0.3** · Created 2026-11-29 · Change history: `codebook_changelog.md` · Scope and locked decisions: `PROJECT_CONTEXT.md`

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
| `severity` | integer 1–5 | priority ranking (share × mean severity) — **half of RQ2**, see §4 |
| `confidence` | 0.0–1.0 | rows below 0.6 get human review; also reported as the "unreliable zone" |
| `evidence` | verbatim quote, ≤ 25 words | proves the label is not invented |

**On `none`:** it is not a sixth issue type, it is the "**no actionable issue**" bucket. Without it, a pure-praise 5★ review is forced into an issue category, and the false-positive rate of RQ1 stops being measurable. It is also not a marginal case: about 8% of this corpus falls there, almost all of it in the 4–5★ range, so `none` is reported as an extra row of the confusion matrix while the five category metrics stay five-category.

### Why five categories, and only one level

The label space is deliberately flat and coarse, for three reasons:

1. **A second level doubles the decision and invites contradiction.** If a review carries both a fine label and its parent, the two can disagree, and the annotator makes the same judgement twice. One label, one decision.
2. **Fifty gold reviews cannot support ten classes.** RQ1 computes P/R/F1 *per class*: ten classes over 50 items averages five per class, and with realistic skew several classes hold 0–2 items, where a single error swings F1 by 0.3. At five categories the same 50 items average ten per class, which is the thinnest slice that can still be reported with an honest `n`.
3. **Nothing downstream consumes finer labels.** RQ1, RQ2 and the Fix List all operate on the five categories.

The finer distinctions survive as **descriptions** in §2 — they make a category concrete for the model and for the annotator — but they are **not a recorded field**. If the gold set were ever enlarged to ~200 items, finer categories would become defensible; at 50 they are not.

## 2. Five categories

Each entry has a **definition**, its **typical manifestations** (useful while deciding, never recorded as a field), a **positive** example, and a **negative** example (looks similar, belongs elsewhere — this is what reduces mislabelling).

### 1. `stability` — the app does not do its own job

**Definition:** the app's own operation fails. It terminates, hangs, runs slowly, plays audio wrongly, **or a control / function stops responding or disappears**. The failure is in *how the app runs* — not in what it offers, how it is laid out, or what it costs.

**Typical manifestations** (all the same category — they differ in `severity`, not in label):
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
- Negative (`10_24`, 1★): `Ads everywhere, I played one song, and had 3 30 second ads` → still `monetisation`: ads and price share the category, so this is not a boundary case, only a different manifestation.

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

The nine rules are three kinds, not nine separate opinions: **R1–R4 are procedures** (how one review becomes one label), **R5–R8 are boundaries** (the four confusions this corpus keeps producing), and **R9 governs evidence**. Each boundary rule carries its own test, which is why they are not collapsed into a single principle.

| # | Rule |
|---|---|
| **R1** | One review = one `category`. Multi-issue reviews are not split, to avoid double counting. |
| **R2** | When several issues appear, label the one that would make the user uninstall or drop a star; if tied, the one with the most text; if still tied, the one mentioned first. |
| **R3** | **The star rating does not decide the label.** A 5★ review can contain a complaint (label the complaint); a 1★ review can be pure emotion (label `none`). |
| **R4** | Label only actionable issues. Pure venting, pure description, pure recommendation → `none`. **A complaint used rhetorically to praise the present — past friction, resolved or traded away ("I used to ration my skips, now I pay") — is not an issue.** |
| **R5** | **A basic control moved behind the paid tier** (shuffle-off, the queue, a skip limit) is `monetisation`, not `function_content` — even when the review phrases it as "bring the feature back". The capability exists; what changed is who may use it. |
| **R6** | Reserve `monetisation` for the price and the ad load itself. A complaint about how the app communicates (pushes, notifications) is `usability`; a complaint about access — signing in, a payment method that will not bind, support — is `service_governance`. |
| **R7** | **The test is "is the result wrong, or is the entry missing?"** A search that returns a playlist instead of the track, or a filter that returns the wrong items → `function_content`. A feature you cannot locate or that needs extra taps → `usability`. A capability that never existed → `function_content`. |
| **R8** | A crash, slowness, wrong playback and a dead or vanished control are **one** label (`stability`) — they differ only in `severity` (§4). Do not move a symptom into `usability` just because it surfaced as a button. |
| **R9** | `evidence` must be copied verbatim from the review — truncation is fine, `...` may join fragments, but never paraphrase or stitch. A label with no verbatim quote is capped at `confidence` 0.4. When a review genuinely fits two categories, apply R2 and record the conflict in `notes`. `confidence` is the **model's** self-report; the human coder does not score it. |

## 4. `severity` — a ladder, not an anchor table (1–5)

An anchor table — one example per level — is the obvious way to write this, and it fails quietly: the examples end up drawn from one category, so a review from any other category has nothing to compare against and drifts to the middle of the scale. The ladder asks one question per level instead, so it reads the same whichever category is being scored:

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

**Calibration:** score the consequence, not the code. A vanished control scores by what the user can no longer do, not by how hard it would be to repair — repair difficulty is the product team's estimate, and folding it in would turn `severity` into a second, informal guess at effort.

> Ranking uses `share × mean severity`, and **RQ2 compares the resulting priority order against one built from human labels**, so `severity` is a research variable, not decoration.

## 5. Output contract (the model must return exactly one JSON object)

```json
{
  "category": "stability",
  "severity": 4,
  "confidence": 0.86,
  "evidence": "Crashes, none stop.",
  "is_new": null
}
```

- `category` must be one of the 6 values in §1. The manifestations in §2 are routes to a category, not additional fields.
- `is_new` is always `null` at extraction time: it is a **version-level** property (new in this release vs already present), computed on Day 8 from coarsened version windows, never from a single review.
- Unparseable output → retry; if it still fails, record `category = "parse_error"` and append to `logs/repair.log` (excluded from statistics).

## 7. Known limitations and open questions

1. **One primary label per review** systematically under-counts total volume: "it crashes and the ads are awful" is recorded as a crash only. This belongs in the report's limitations section.
2. **`shuffle` sits on a category boundary.** It is filed under `function_content` because the complaint is about the selection logic; a complaint about playback order itself is `stability`. Judge by what the user is complaining about.
3. **`none` is not a failure to decide.** When nothing actionable can be found, `none` is the answer: record in `notes` what made it borderline, rather than guessing an issue to avoid the bucket.
4. **Evidence is a substring, and the model may paraphrase.** The extraction step has to verify the quote against the review text rather than trust the prompt; when no verbatim quote exists, `confidence` is capped at 0.4 (R9).
5. **A lock-screen control sits on two rules.** R6 sends notification behaviour to `usability`, R8 sends any control that stops responding to `stability`. A playback control in the notification shade that stops working matches both. Working assumption: it is a control first, so `stability`.
6. **`confidence` is unvalidated until a calibration table exists.** The field is the model's self-report and nothing downstream depends on it yet. The check is cheap and uses no new labels: bucket the 50 gold items by reported confidence and compare accuracy across buckets. **If accuracy does not rise with confidence, the field leaves the schema** rather than being displayed unmeasured.
