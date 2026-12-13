# App — v1 before the feedback, v2 after it

## v1 — the design the presentation reviewed

### 1 · Four tabs, answer first

- **Asked:** what should the first screen show?
- **Changed:** `app.py` renders four tabs — Overview (1,000 reviews, 12 builds, the star mix), Analyze (extraction on a handful of reviews), Fix List (category, share, mean severity, new or legacy), Eval (reliability table, confusion matrix, one failure case) — all reading the committed CSVs. The ranked fix table was lifted above the tabs, under a hero line.
- **Got:** the ranking first; the deployed page calls no API and needs no key.

### 2 · Task first

- **Asked:** what if the page followed the work instead of our result?
- **Changed:** the four tabs became one page in pipeline order — upload or load, then the overall picture, then the detail. The label-count slider was dropped, the gold step promoted, and the key moved into the sidebar.
- **Got:** the layout used until the presentation.

### 3 · The gold loop

- **Asked:** what stops an upload from seeing a ranking nobody has checked?
- **Changed:** the gold sample, an editable label table and the evaluation went into the app; the ranking appears only after them, with the measured precision beside each row. The five-review demo went with it.
- **Got:** no ranking without a measured number.

### 4 · Unfamiliar files

- **Asked:** what happens when the CSV is not ours?
- **Changed:** column mapping for unknown headers, an optional star column, generated review ids when the file has none, and the key resolved implicitly — Streamlit secrets, then `.env`, then a sidebar field.
- **Got:** a foreign CSV labels without code changes, and no key sits in the code.

## v2 — the interface after the feedback

### 5 · Three pages

- **Asked:** the feedback asked for a clearer way in.
- **Changed:** `app.py` became a router; the helpers moved to `core.py` and the step strip to `ui.py`; `screens/home.py`, `analyse.py` and `example.py` are the pages; the Spotify walkthrough moved to `/example`, reachable from one button.
- **Got:** a landing page, the pipeline, and the example read-only; `accuracy()` still returns `(38, 44)` and ρ is still 0.80.

### 6 · Guidance

- **Asked:** what does a first-time visitor need on the page?
- **Changed:** each input carries its own line — reviews on the left (one per row, a text column required, stars optional), the codebook on the right; the codebook moved beside the uploader instead of behind a sidebar; a five-row preview follows the upload; labelling shows `Labelling review i of n`; the template download and the sample button were removed; `Start over` moved to the corner.
- **Got:** two uploaders and two sentences.

### 7 · The shipped codebook as default

- **Asked:** what should the codebook box contain when the app opens?
- **Changed:** the default is §1–§5 of `codebook.md`, sliced by the same `load_system_prompt()` the batch used, and it stays editable, with an `.md` upload below it.
- **Got:** the prompt rebuilt from the default is byte-identical to the one that produced the 1,000 labels.

### 8 · Reset, and three bugs

- **Asked:** the reset cleared the results but not the uploaded files.
- **Changed:** an `uploader_epoch` gives both uploaders new keys on reset; the reset became an `on_click` callback so it can also restore the codebook text; `next_hint` lost its `step` argument when the palette was unified and regained it; the button is fixed to the bottom corner and appears only once data is loaded.
- **Got:** one click clears the data, the labels and the codebook.

### 9 · Taking the evaluation away

- **Asked:** a visitor has just validated their own labels — should the numbers stay on the screen?
- **Changed:** the panel at the end of step 3 gained a fourth download, `evalresults.md`, built by the evaluator's own `items_from_records → compare → build_report` chain (`04-evaluation.md`, op 4) rather than by a second implementation.
- **Got:** the report the app generates from the sample labels reproduces 38/44 = 86.4%; the app and the script cannot disagree about what an evaluation is.
