"""Intra-coder agreement: does the hand coder label the same review twice the same way?

The 50 gold labels are one person's judgement. Before the model's accuracy can be
read, the measuring stick needs its own number: five gold reviews, drawn at
random, re-labelled blind a few days later and compared with the first label.
Nothing here calls a model.

    python eval/self_consistency.py --draw 5          # prints 5 reviews, no labels
    python eval/self_consistency.py --record 1=usability/3 2=none/1 ...
    python eval/self_consistency.py                   # agreement summary

`--draw` writes `eval/self_consistency.csv` with the first label filled in and the
second empty; it prints only the star rating and the text, because the point is
that the second pass does not see the first. The gold file is never modified.
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data" / "gold_50.csv"
OUT = ROOT / "eval" / "self_consistency.csv"

COLUMNS = [
    "review_id",
    "star",
    "content",
    "first_category",
    "first_severity",
    "second_category",
    "second_severity",
]
SEED = 20261205


def load_gold() -> list[dict[str, str]]:
    with GOLD.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_sheet() -> list[dict[str, str]]:
    if not OUT.exists():
        return []
    with OUT.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_sheet(rows: list[dict[str, str]]) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def draw(count: int) -> int:
    gold = load_gold()
    rng = random.Random(SEED)
    picked = rng.sample([r["review_id"] for r in gold], count)
    by_id = {r["review_id"]: r for r in gold}
    rows = [
        {
            "review_id": rid,
            "star": by_id[rid]["score"],
            "content": by_id[rid]["content"],
            "first_category": by_id[rid]["category"],
            "first_severity": by_id[rid]["severity"],
            "second_category": "",
            "second_severity": "",
        }
        for rid in picked
    ]
    write_sheet(rows)

    print(f"[draw] {count} reviews (seed {SEED}), labels withheld. Gold untouched.")
    for i, row in enumerate(rows, start=1):
        print("")
        print(f"[{i}] {row['star']} / 5  ({len(row['content'])} chars)")
        print(row["content"])
    print("")
    print("[next] record the second pass:")
    print("       python eval/self_consistency.py --record 1=<category>/<severity> ...")
    print(f"       categories: stability usability function_content monetisation service_governance none")
    return 0


def record(pairs: list[str]) -> int:
    rows = read_sheet()
    if not rows:
        raise SystemExit("no sheet - run `--draw` first")
    for pair in pairs:
        if "=" not in pair or "/" not in pair:
            raise SystemExit(f"expected <n>=<category>/<severity>, got {pair!r}")
        index, value = pair.split("=", 1)
        category, severity = value.rsplit("/", 1)
        position = int(index) - 1
        if not 0 <= position < len(rows):
            raise SystemExit(f"{index} is outside 1..{len(rows)}")
        rows[position]["second_category"] = category.strip()
        rows[position]["second_severity"] = severity.strip()
    write_sheet(rows)
    return report()


def report() -> int:
    rows = read_sheet()
    filled = [r for r in rows if r["second_category"]]
    if not filled:
        raise SystemExit("the second pass is empty - record it first")
    same_cat = sum(1 for r in filled if r["first_category"] == r["second_category"])
    same_sev = sum(1 for r in filled if r["first_severity"] == r["second_severity"])
    print("")
    print(f"  re-labelled {len(filled)} of {len(rows)}")
    print(f"  same category {same_cat}/{len(filled)}   same severity {same_sev}/{len(filled)}")
    for r in filled:
        mark = "  " if r["first_category"] == r["second_category"] else " >"
        print(
            f"  {mark} {r['review_id']:<8} {r['first_category']:<19} -> {r['second_category']:<19} "
            f"sev {r['first_severity']} -> {r['second_severity']}"
        )
    print("")
    print("  This is the coder's agreement with herself, not the model's accuracy.")
    print("  With five items each disagreement is 20 points: report it as a check, not a score.")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--draw", type=int, nargs="?", const=5, metavar="N")
    parser.add_argument("--record", nargs="+", metavar="N=CAT/SEV")
    args = parser.parse_args(argv)
    if args.draw:
        return draw(args.draw)
    if args.record:
        return record(args.record)
    return report()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
