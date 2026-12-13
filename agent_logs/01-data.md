# Data — the corpus and the gold set

## 1 · Sample and gold set

- **Asked:** which reviews to work on, and what would serve as the measuring stick.
- **Changed:** `build_datasets.py` reads the 15,000-review Zenodo export (CC BY 4.0) and writes two files. The corpus is the Spotify subset: 1,000 reviews across 12 builds, no nulls, stars 1★451 / 2★197 / 3★164 / 4★104 / 5★84. The gold set is 50 reviews drawn from that corpus, ten per star level, seed 42, with the label columns left blank.
- **Got:** `data/sample/spotify.csv` and `data/sample/gold_50.csv`; the gold set drawn before any extraction code existed.
