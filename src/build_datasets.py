# -*- coding: utf-8 -*-
"""Day 1: build the two datasets the whole project runs on.

Input : the raw Zenodo export (15,000 reviews, 15 apps)
Output: data/spotify.csv          -> the 1,000 Spotify reviews (scope of the project)
        data/gold_50.csv          -> 50 reviews, 10 per star level, labels left blank
        data/samples/demo_5.csv   -> 5 reviews for the live demo on the Analyze tab

Why it looks like this:
- Scope is ONE app (Spotify). Locked decision, see PROJECT_CONTEXT.md section 10.
- The gold set is stratified 10-per-star so that 5-star "pure praise" reviews are
  present: they are how we measure false positives on the model.
- Everything is seeded, so re-running gives the exact same 50 reviews. If the gold
  set drifts between runs, RQ1 numbers stop being comparable.

Run (from the project root):
    .venv\\Scripts\\python.exe src\\build_datasets.py
"""

from pathlib import Path
import sys

import pandas as pd

# ---------------------------------------------------------------- settings
APP = "Spotify"
N_PER_APP = 1000
GOLD_PER_STAR = 10          # 5 star levels x 10 = 50 gold items
SEED_GOLD = 42              # never change: keeps the gold set frozen
SEED_DEMO = 7

# empty label columns, filled by hand before the model runs (see codebook.md)
GOLD_COLUMNS = [
    "review_id", "content", "score", "RC_ver",
    "category",    # REQUIRED: stability | product_experience | monetisation | service_governance | none
    "severity",    # REQUIRED 1-5 on the codebook ladder: it is half of RQ2 (share x mean severity)
    "notes",       # "why I hesitated", kept in the gold CSV itself
]


def find_raw_csv(project_root: Path) -> Path | None:
    """The raw export usually sits at the project root; fall back to the original
    download location so this still works on a fresh checkout."""
    candidates = [
        project_root / "UserFeedbackData.csv",
        Path(r"C:\Users\bamboo\Desktop\Term3\5120\final\UserFeedbackData.csv"),
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def main() -> int:
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    raw_csv = find_raw_csv(project_root)
    if raw_csv is None:
        print("[ERROR] raw data not found. Expected UserFeedbackData.csv at the project root.")
        return 1
    print(f"raw source   : {raw_csv}")

    raw = pd.read_csv(raw_csv)
    print(f"raw          : {len(raw):>5} rows, {raw['app_name'].nunique()} apps")

    # -------------------------------------------------- 1. one app only
    sp = raw[raw["app_name"] == APP].copy()
    if len(sp) != N_PER_APP:
        print(f"[ERROR] expected {N_PER_APP} {APP} rows, got {len(sp)}")
        return 1
    sp = sp.sort_values("review_id").reset_index(drop=True)

    # a clean, stable order matters: downstream joins assume it
    sp.to_csv(data_dir / "spotify.csv", index=False, encoding="utf-8-sig")
    print(f"spotify.csv  : {len(sp)} rows, {sp['RC_ver'].nunique()} versions")

    # -------------------------------------------------- 2. gold set (10 per star)
    parts = [g.sample(n=GOLD_PER_STAR, random_state=SEED_GOLD)
             for _, g in sp.groupby("score", sort=True)]
    gold = pd.concat(parts).sort_values(["score", "review_id"]).reset_index(drop=True)

    for col in GOLD_COLUMNS[4:]:
        gold[col] = ""                      # left blank on purpose: to be filled by hand
    # never clobber hand labels: rebuilding after Day 5 would silently wipe the gold set
    gold_path = data_dir / "gold_50.csv"
    if gold_path.exists():
        previous = pd.read_csv(gold_path)
        if "category" in previous.columns:
            values = previous["category"].dropna().astype(str).str.strip()
            filled = bool(values.ne("").any())
            if filled:
                print("[STOP] gold_50.csv already carries hand labels; refusing to overwrite it.")
                print("       Delete or move it first if you really mean to rebuild the gold set.")
                return 1

    gold = gold[GOLD_COLUMNS]
    gold.to_csv(gold_path, index=False, encoding="utf-8-sig")

    # -------------------------------------------------- 3. demo sample (live demo)
    # one review per star level, drawn from the NON-gold pool so that the demo
    # never leaks a review that has a hand label attached.
    rest = sp[~sp["review_id"].isin(gold["review_id"])]
    demo_parts = [g.sample(n=1, random_state=SEED_DEMO)
                  for _, g in rest.groupby("score", sort=True)]
    demo = pd.concat(demo_parts).sort_values("score").reset_index(drop=True)
    (data_dir / "samples").mkdir(exist_ok=True)
    demo[["review_id", "content", "score", "RC_ver"]].to_csv(
        data_dir / "samples" / "demo_5.csv", index=False, encoding="utf-8-sig")

    # -------------------------------------------------- 4. report back
    print(f"gold_50.csv  : {len(gold)} rows, stars {gold['score'].value_counts().sort_index().to_dict()}")
    print(f"demo_5.csv   : {len(demo)} rows, stars {sorted(demo['score'].tolist())}")
    print(f"gold/demo overlap: {len(set(gold['review_id']) & set(demo['review_id']))} (must be 0)")

    assert len(gold) == 50 and len(demo) == 5
    assert not set(gold["review_id"]) & set(demo["review_id"])
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
