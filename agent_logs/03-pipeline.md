# Pipeline — extraction, batch, windows, ranking

## 1 · Schema and extractor

- **Asked:** two files, one review in and one valid record out.
- **Changed:** `schema.py` owns the contract — six labels, severity 1–5, confidence 0–1, a non-blank quote, `is_new` locked to null, and `extra="forbid"` so an invented field is rejected. `extract.py` owns the call: §1–§5 plus one task line, JSON mode, code-fence stripping, and a retry that carries the validation reason back instead of resampling the same failure.
- **Got:** 35 offline checks pass with no API call; one review returns `stability / 5 / 0.95` at 2,850 input tokens, 2,816 of them served from the prefix cache.

## 2 · The batch

- **Asked:** 1,000 reviews without corrupting a file whose numbers are already in use.
- **Changed:** `run.py` reads finished ids back from the output file and appends, so a second run fills gaps instead of rewriting. A review the model cannot label becomes a `parse_error` row — counted, and out of RQ1's denominator — while a call that fails writes no row at all. Five consecutive call errors stop the run, and any input carrying a `category` column is refused, which is what keeps the model blind to the gold labels.
- **Got:** 1,000 rows, 0 `parse_error`, 1,007 calls, 7 retries, 13m26s, $0.1896.

## 3 · Version windows

- **Asked:** 12 builds into time windows, with no date field in the data.
- **Changed:** `version.py` carries a declared table (228 / 103 / 124 / 288 / 257) and refuses to run on an unassigned build, a build out of release order, or a window under 100 reviews.
- **Got:** five windows; the 271-review build ruled out an even split.

## 4 · The fix list

- **Asked:** how to turn labels into a ranking.
- **Changed:** `fixlist.py` computes priority = share × mean severity, per category and per version window.
- **Got:** `data/sample/fix_list.csv`; the first version led with `product_experience` at 46.3%.
