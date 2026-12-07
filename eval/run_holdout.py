"""Score the shipped codebook on the held-out set: reviews that never informed the design."""

from __future__ import annotations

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

HOLDOUT = ROOT / "eval" / "holdout_15.csv"
OUT = ROOT / "eval" / "holdout_results.csv"
ISSUES = ["stability", "product_experience", "monetisation", "service_governance"]


def main() -> int:
    data = pd.read_csv(HOLDOUT, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    blank = data[(data["category"] == "") | ((data["severity"] == "") & (data["category"] != "none"))]
    if len(blank):
        raise SystemExit(f"unlabelled rows: {', '.join(blank['review_id'])}")

    prompt = load_system_prompt()
    client = build_client()
    stats = Stats()

    rows = []
    for _, r in data.iterrows():
        gold_sev = int(r["severity"]) if str(r["severity"]).strip() else 1
        try:
            rec = extract_one(
                str(r["content"]),
                int(r["score"]),
                client=client,
                stats=stats,
                system_prompt=prompt,
            )
            model_cat, model_sev = rec.category, int(rec.severity)
        except ExtractionError:
            model_cat, model_sev = "parse_error", None
        rows.append(
            {
                "review_id": r["review_id"],
                "gold": r["category"],
                "gold_sev": gold_sev,
                "model": model_cat,
                "model_sev": model_sev,
            }
        )

    out = pd.DataFrame(rows)
    issue = out[out["gold"].isin(ISSUES)]
    ok = int((issue["gold"] == issue["model"]).sum())
    all_ok = int((out["gold"] == out["model"]).sum())
    print(f"issue-bearing: {ok}/{len(issue)} = {ok / len(issue):.1%}")
    print(f"all rows (none counted): {all_ok}/{len(out)} = {all_ok / len(out):.1%}")
    sev = out.dropna(subset=["model_sev"])
    mae = (sev["gold_sev"] - sev["model_sev"]).abs().mean()
    print(f"severity MAE: {mae:.2f}")
    print()
    print(out.to_string(index=False))
    out.to_csv(OUT, index=False)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
