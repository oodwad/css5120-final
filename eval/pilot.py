"""Score a codebook on the frozen 50-item gold set.

A codebook change is first tested here (~$0.01, ~30s) before any 1,000-row
re-run. The decision is made against a pre-committed rule, not after seeing
the number:

    >= 35/44  adopt, re-run the corpus
    33-34     within noise, keep the shipped codebook
    <= 32     reject, keep the shipped codebook
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.extract import (  # noqa: E402
    ExtractionError,
    Stats,
    build_client,
    extract_one,
    load_system_prompt,
)

GOLD = ROOT / "data" / "gold_50.csv"
ISSUES = ["stability", "product_experience", "monetisation", "service_governance"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--codebook", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    gold = pd.read_csv(GOLD, dtype=str, keep_default_na=False)
    prompt = load_system_prompt(args.codebook)
    client = build_client()
    stats = Stats()

    rows = []
    for _, r in gold.iterrows():
        try:
            rec = extract_one(
                str(r["content"]),
                int(r["score"]),
                client=client,
                stats=stats,
                system_prompt=prompt,
            )
            model = rec.category
        except ExtractionError:
            model = "parse_error"
        rows.append({"review_id": r["review_id"], "gold": r["category"], "model": model})

    df = pd.DataFrame(rows)
    issue = df[df["gold"].isin(ISSUES)]
    correct = int((issue["gold"] == issue["model"]).sum())
    total = len(issue)
    print(f"{args.codebook.name}: {correct}/{total} = {correct / total:.1%}")

    if args.out:
        df.to_csv(args.out, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
