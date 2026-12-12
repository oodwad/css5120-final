# Feedback and revisions

## The feedback

The only feedback after the 2026-12-10 presentation was about the interface, not the method:

> Make the website more beautiful and more user-friendly.

## How we read it

Three concrete gaps, in the order a visitor meets them:

1. **No way in.** The link opened straight into a four-step tool. A visitor had to infer what the product was for from a file uploader.
2. **The example competed with the user's own data.** The 1,000-review Spotify walkthrough sat at the top of the main screen, so the first thing anyone saw was a finished result rather than a place to start.
3. **The upload explained nothing.** One small caption, no statement of what the tool needed, and every visitor had to paste their own API key — which is the wrong ask for a course demo.

## What changed

| Area | Before | After |
|---|---|---|
| Structure | one page, four `st.header` steps | three pages routed by `st.navigation`: a landing page, the analysis, and the worked example |
| The example | the 1,000-review walkthrough at the top of the main screen | moved to its own page, reachable from the landing page |
| Getting in | a bare file uploader | each input explains itself: reviews on the left (a text column is required, a star rating is optional), the codebook on the right |
| The key | every visitor pasted their own | the demo carries its own key (Streamlit secrets), with a 200-review cap so one upload cannot spend it |
| Progress | four headings, no state | a four-step strip (done / current / next) plus a callout saying what to do next |
| Palette | four step colours plus a green | one indigo family; pale for done, solid for current, grey for the rest |
| Reset | a button at the top of a long page | a floating corner button that clears the data, the labels and the codebook |
| Illustration | a chart of the real numbers | a flat drawing of the idea, so the landing page does not give away the result |

The method did not change: the same codebook, the same 1,000 labels, the same 38/44 = 86.4% and ρ = 0.80. `analysis/eval/RESULTS.md` is still the evidence.

## Where the changes live

The interface is not copied into this folder, because one source is easier to keep honest than two:

- **The code:** `app/` — `app.py` (router), `screens/` (the three pages), `ui.py` (the step strip and callouts), `core.py` (data access and helpers).
- **The day's record:** `agent_logs/2026-12-12.md` — eight operations in the "asked / changed / got" form, including the three bugs the screenshots caught (`next_hint` losing an argument, a `file_uploader` whose file survives a key deletion, and a reset that could not touch a widget created after it).
- **The prompts that drove it:** `prompts.md` P-09 to P-12 — the retake, the removals, the palette, and the reset.

## Considered and not done

- **A separate marketing site** (a static page on GitHub Pages linking to the app). It would look more like a product site, but it doubles what has to be maintained and adds nothing a course demo needs; the landing page is built inside Streamlit instead.
- **A cartoon illustration.** Code can draw flat geometry, not hand-drawn art. The current illustration is drawn in CSS; a real cartoon would need a commissioned or stock asset.
- **The MCP server.** It was built and self-tested earlier, but never presented, so it is not part of this submission; the Skill and the sub-agent are the extensions the project claims.
