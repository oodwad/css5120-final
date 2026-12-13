# Feedback and Revisions

## The feedback

After the 2026-12-10 presentation, one point came back, about the interface rather than the method:

> Improve your user surface.

## How we read it

Three gaps, in the order a visitor meets them:

1. **No way in.** The link opened straight into a four-step tool; a visitor had to infer what the product was for from a file uploader.
2. **The example competed with the user's own data.** The 1,000-review Spotify walkthrough sat at the top of the main screen, so the first thing on screen was a finished result rather than a place to start.
3. **The upload explained nothing.** One small caption, no statement of what the tool needed, and every visitor had to paste their own API key.

## What changed

| Area | Before | After | Files |
|---|---|---|---|
| Structure | one page, four `st.header` steps | three pages routed by `st.navigation`: landing, analysis, worked example | `app.py` (router), `app/screens/` (new), `app/core.py` (helpers split out), `app/ui.py` (new) |
| The example | the 1,000-review walkthrough at the top of the main screen | its own page, reachable from one button | `app/screens/example.py` (new), `app/screens/analyse.py` |
| Getting in | a bare file uploader | each input explains itself — reviews on the left, codebook on the right | `app/screens/analyse.py`, `app/core.py` (`prepare_upload` notes) |
| The key | every visitor pasted their own | the demo carries its own, with a 200-review cap | `app/core.py` (`secret_or_env`), `app/screens/analyse.py` (`MAX_REVIEWS`) |
| Progress | four headings, no state | a four-step strip (done / current / next) and a callout saying what is next | `app/ui.py` (`stepper`, `next_hint`), `app/screens/analyse.py` |
| Palette | four step colours plus a green | one indigo family: pale for done, solid for current, grey for the rest | `app/ui.py` (constants), `.streamlit/config.toml` |
| Reset | a button at the top of a long page | a floating corner button that clears the data, the labels and the codebook | `app/screens/analyse.py` (`_reset`, `uploader_epoch`), `app/ui.py` (`install_css`) |
| Landing illustration | a chart of the real numbers | a flat drawing of the idea, so the page does not give the result away | `app/screens/home.py` |

## Improvements made in the same pass

- **The codebook box opens on the shipped v0.7** (§1–§5 of `codebook.md`), still editable, with an `.md` upload below it — `app/core.py` (`shipped_codebook`), `app/screens/analyse.py`. The prompt rebuilt from the default is byte-identical to the one that produced the 1,000 labels.
- **The evaluation can leave the screen.** After step 3 the visitor can download `evalresults.md`, built by the evaluator's own `items_from_records → compare → build_report` chain — `analysis/eval/run_eval.py`, `app/core.py` (`evaluation_report`), `app/screens/analyse.py`. The app and the script cannot disagree about what an evaluation is.
