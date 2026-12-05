"""Pilot a codebook on the 50 gold reviews before paying for the corpus.

    python eval/pilot.py

Runs the current `codebook.md` over the 50 gold reviews and prints how often it
agrees with the hand labels. It is the cheap gate in front of a full re-run: 50
calls (about a minute, one or two cents) answer "did the rule change help?"
before 1,000 calls and 13 minutes are spent.

Writes `eval/pilot.csv` and touches nothing else: `out/rows.csv` keeps the
corpus labels, `data/gold_50.csv` keeps the hand labels. The file records the
codebook version, so pilots of different rule sets do not overwrite each other
without a trace.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.extract import ExtractionError, Stats, build_client, extract_one  # noqa: E402
from src.run import codebook_version, cost_usd  # noqa: E402

GOLD = ROOT / "data" / "gold_50.csv"
OUT = ROOT / "eval" / "pilot.csv"

ISSUES = [
    "stability",
    "usability",
    "function_content",
    "monetisation",
    "service_governance",
]
COLUMNS = [
    "review_id",
    "star",
    "gold_category",
    "gold_severity",
    "model_category",
    "model_severity",
    "confidence",
    "evidence",
    "codebook",
]


def load_gold() -> list[dict[str, str]]:
    with GOLD.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 50:
        raise SystemExit(f"gold has {len(rows)} rows, expected 50")
    missing = [r["review_id"] for r in rows if not r["category"] or not r["severity"]]
    if missing:
        raise SystemExit(f"{len(missing)} gold reviews have no hand label: {missing[:5]}")
    return rows


def load_done() -> list[dict[str, str]]:
    if not OUT.exists() or OUT.stat().st_size == 0:
        return []
    with OUT.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def append(row: dict[str, str], first: bool) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        if first:
            writer.writeheader()
        writer.writerow(row)
        handle.flush()


def report(rows: list[dict[str, str]], stats: Stats, version: str) -> int:
    issue = [r for r in rows if r["gold_category"] in ISSUES]
    ok = sum(1 for r in issue if r["gold_category"] == r["model_category"])
    ok_all = sum(1 for r in rows if r["gold_category"] == r["model_category"])

    print("")
    print(f"codebook {version}  |  {len(rows)} reviews, {stats.calls} calls, "
          f"{stats.seconds:.0f}s, ${cost_usd(stats):.4f}")
    print(f"category correct: {ok}/{len(issue)} on the issue reviews "
          f"({ok / len(issue):.1%}), {ok_all}/{len(rows)} on all 50")

    print("")
    print("  per class        n   P     R     F1")
    for c in ISSUES:
        tp = sum(1 for r in rows if r["gold_category"] == c and r["model_category"] == c)
        support = sum(1 for r in rows if r["gold_category"] == c)
        predicted = sum(1 for r in rows if r["model_category"] == c and r["gold_category"] in ISSUES)
        p = tp / predicted if predicted else 0.0
        rec = tp / support if support else 0.0
        f1 = 2 * tp / (support + predicted) if (support + predicted) else 0.0
        print(f"  {c:<19} {support:>2}  {p:.2f}  {rec:.2f}  {f1:.2f}")

    pairs = [(int(r["gold_severity"]), int(r["model_severity"])) for r in rows]
    mae = sum(abs(a - b) for a, b in pairs) / len(pairs)
    print("")
    print(f"severity mean absolute error {mae:.2f}")

    bad = [r for r in rows if r["gold_category"] != r["model_category"]]
    print("")
    print(f"disagreements {len(bad)}/{len(rows)}")
    for r in bad:
        print(f"  {r['review_id']} {r['star']}star  hand {r['gold_category']:<18} "
              f"model {r['model_category']}")
    return 0


def main() -> int:
    gold = load_gold()
    done = load_done()
    seen = {r["review_id"] for r in done}
    todo = [r for r in gold if r["review_id"] not in seen]

    version = codebook_version()
    print(f"[codebook] {version}")
    print(f"[plan]     {len(todo)} of {len(gold)} reviews to label "
          f"({len(seen)} already in {OUT.name})")

    if todo:
        client = build_client()
        stats = Stats()
        for i, row in enumerate(todo, start=1):
            try:
                record = extract_one(
                    row["content"], int(row["score"]), client=client, stats=stats, retries=1
                )
                out = {
                    "model_category": record.category,
                    "model_severity": str(record.severity),
                    "confidence": f"{record.confidence:g}",
                    "evidence": record.evidence,
                }
            except ExtractionError as exc:
                print(f"  {row['review_id']} FAILED {exc}")
                out = {
                    "model_category": "parse_error",
                    "model_severity": "",
                    "confidence": "0",
                    "evidence": "",
                }
            append(
                {
                    "review_id": row["review_id"],
                    "star": row["score"],
                    "gold_category": row["category"],
                    "gold_severity": row["severity"],
                    "codebook": version,
                    **out,
                },
                first=i == 1 and not done,
            )
            print(
                f"  [{i:>2}/{len(todo)}] {row['review_id']} {row['score']}star  "
                f"hand {row['category']:<18} model {out['model_category']:<18} "
                f"sev {row['severity']}/{out['model_severity']}  "
                f"conf {out['confidence']}",
                flush=True,
            )
    else:
        stats = Stats()

    rows = load_done()
    usable = [r for r in rows if r["model_category"] != "parse_error"]
    if len(usable) != len(rows):
        print(f"[warn]     {len(rows) - len(usable)} reviews produced no label; "
              "they are excluded from the report")
    return report(usable, stats, version)


if __name__ == "__main__":
    raise SystemExit(main())
