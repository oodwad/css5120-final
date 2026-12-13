# Repository snapshots

Ten snapshots, one per part of the work, in the order the parts happened.

The history was rewritten once, after the project was finalised, for readability: the work had produced dozens of pushes — small fixes, reversals, and several attempts at the same file — and that sequence was hard to follow. Collapsing them into one commit per part gives a history that matches the task logs and can be read in order. Nothing in the repository depends on the old history: the working tree, the app and the evaluation are the same before and after, so the rewrite changes how the work reads, not what it produced.

| Snapshot | Commit | Message | What it holds |
|---|---|---|---|
| 1 | `adfbe7b` | `Data: the Spotify corpus and the gold split` | the 15,000-review source, the 1,000-review Spotify subset, the 50-item gold split, the script that draws both with seed 42, and the first day's log |
| 2 | `b20a80a` | `Codebook: v0 to v0.7` | the rules as shipped and the changelog: what changed, why, and which number moved |
| 3 | `cd9f0fe` | `Pipeline: extraction, batch, windows, ranking` | schema and extractor, the append-only batch, the declared windows, the fix list — and the CSVs they produced |
| 4 | `25ffd2c` | `Evaluation: RQ1, RQ2, and the evaluator as a module` | the evaluator and its record, the held-out pair, and the day's log |
| 5 | `5c4ada3` | `Extensions: the Skill and the label auditor` | the Skill as a reusable procedure, and the sub-agent definition with its recorded run |
| 6 | `78a9b7f` | `App: four tabs, then three pages` | the entry point, the pages, the shared pieces, the theme, the requirements |
| 7 | `ef3d65f` | `Repository: one folder per concern` | every file moved into `app/`, `analysis/`, `data/`, `codebook/`, `extensions/` — shown as renames, not as delete-and-add |
| 8 | `fa6257f` | `Agent logs: by task instead of by day` | the six task logs added and the three per-day logs removed: the only deletion in the history |
| 9 | `238fd02` | `Data: the raw source and one sample folder` | `out/` became `data/sample/`, the raw source moved to `data/raw/`, `RESULTS.md` became `Sample_Results.md` |
| 10 | `this commit` | `Submission: README, prompts, logs, feedback record` | the documents that go with the code |

Two things to know when reading it:

- **The early snapshots are partial.** Snapshot 1 has data and no code; snapshot 3 has the batch and not the app. Only the last snapshot is the complete repository, and only it runs.
- **The paths are the ones in use on the day.** The first six snapshots use `src/`, `eval/`, `out/`, `screens/` and a flat `codebook.md`; snapshots 7 and 9 move them, which is why `git log --stat -M` shows renames rather than a wall of additions.

The MCP server and its demo client are not in the history: they were written, self-tested and then dropped, and the content no longer exists to be replayed. That decision is recorded in `06-extensions.md`.
