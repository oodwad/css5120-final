"""Ablation: do the codebook's worked examples earn their place?

The codebook hands the model a positive and a negative example under each
category. That is not free - examples are the part of a codebook a reader skims
and the part a model can copy instead of applying the definition. This script
measures it instead of arguing about it.

Two variants, same 50 gold reviews, same call loop, same retries, one difference:

    few-shot   the codebook as shipped (§1-§5)
    zero-shot  the same text with every "- Positive ..." / "- Negative ..." line removed

    python eval/ablation.py              run both variants
    python eval/ablation.py --report     re-print from eval/ablation.csv

Writes `eval/ablation.csv`. It does not touch `out/rows.csv`: the shipped labels
come from the shipped codebook, and an ablation is an experiment about it.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.extract import (  # noqa: E402
    CODEBOOK,
    ExtractionError,
    Stats,
    build_client,
    extract_one,
    load_system_prompt,
)
from src.run import cost_usd  # noqa: E402

GOLD = ROOT / "data" / "gold_50.csv"
OUT = ROOT / "eval" / "ablation.csv"

ISSUES = [
    "stability",
    "usability",
    "function_content",
    "monetisation",
    "service_governance",
]
EXAMPLE_LINE = re.compile(r"^\s*-\s*(Positive|Negative)\b")
COLUMNS = [
    "variant",
    "review_id",
    "star",
    "gold_category",
    "gold_severity",
    "model_category",
    "model_severity",
    "confidence",
]


def strip_examples(prompt: str) -> str:
    """Remove the worked examples, keep everything else - including the rules."""
    kept, dropped = [], 0
    for line in prompt.splitlines():
        if EXAMPLE_LINE.match(line):
            dropped += 1
            continue
        kept.append(line)
    if dropped < 10:
        raise SystemExit(f"only {dropped} example lines found; the codebook changed shape")
    return "\n".join(kept)


def prompts() -> dict[str, str]:
    shipped = load_system_prompt(CODEBOOK)
    return {"few-shot": shipped, "zero-shot": strip_examples(shipped)}


def load_gold() -> list[dict[str, str]]:
    with GOLD.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 50:
        raise SystemExit(f"gold has {len(rows)} rows, expected 50")
    return rows


def load_done() -> list[dict[str, str]]:
    if not OUT.exists() or OUT.stat().st_size == 0:
        return []
    with OUT.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def append(row: dict[str, str], first: bool) -> None:
    with OUT.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        if first:
            writer.writeheader()
        writer.writerow(row)
        handle.flush()


def run_variant(name: str, prompt: str, gold: list[dict[str, str]], done: set[tuple[str, str]]) -> Stats:
    todo = [row for row in gold if (name, row["review_id"]) not in done]
    print(f"[{name}] {len(todo)} of {len(gold)} reviews, prompt {len(prompt.split())} words")
    client = build_client()
    stats = Stats()
    for i, row in enumerate(todo, start=1):
        try:
            record = extract_one(
                row["content"],
                int(row["score"]),
                client=client,
                stats=stats,
                retries=1,
                system_prompt=prompt,
            )
            model_category, model_severity = record.category, str(record.severity)
            confidence = f"{record.confidence:g}"
        except ExtractionError as exc:
            print(f"  {row['review_id']} FAILED {exc}")
            model_category, model_severity, confidence = "parse_error", "", "0"
        append(
            {
                "variant": name,
                "review_id": row["review_id"],
                "star": row["score"],
                "gold_category": row["category"],
                "gold_severity": row["severity"],
                "model_category": model_category,
                "model_severity": model_severity,
                "confidence": confidence,
            },
            first=not OUT.exists(),
        )
        if i % 10 == 0:
            print(f"  [{i:>2}/{len(todo)}] ...", flush=True)
    return stats


def score(rows: list[dict[str, str]]) -> dict:
    issue = [r for r in rows if r["gold_category"] in ISSUES]
    correct = sum(1 for r in issue if r["gold_category"] == r["model_category"])
    f1s = []
    for c in ISSUES:
        tp = sum(1 for r in issue if r["gold_category"] == c and r["model_category"] == c)
        support = sum(1 for r in issue if r["gold_category"] == c)
        predicted = sum(1 for r in issue if r["model_category"] == c)
        f1s.append(2 * tp / (support + predicted) if (support + predicted) else 0.0)
    return {
        "n": len(rows),
        "correct": correct,
        "acc": correct / len(issue) if issue else 0.0,
        "macro_f1": sum(f1s) / len(f1s),
    }


def report() -> int:
    rows = load_done()
    if not rows:
        raise SystemExit(f"{OUT.name} is empty - run `python eval/ablation.py` first")
    variants = sorted({r["variant"] for r in rows})
    print("")
    print("  variant       n   correct   accuracy   macro F1")
    for name in variants:
        part = [r for r in rows if r["variant"] == name]
        s = score(part)
        print(f"  {name:<12} {s['n']:>3}  {s['correct']:>7}/44   {s['acc']:>7.1%}   {s['macro_f1']:>8.3f}")

    if len(variants) == 2:
        left = {r["review_id"]: r["model_category"] for r in rows if r["variant"] == variants[0]}
        right = {r["review_id"]: r["model_category"] for r in rows if r["variant"] == variants[1]}
        gold = {r["review_id"]: r["gold_category"] for r in rows}
        flipped = sorted(set(left) & set(right))
        changed = [rid for rid in flipped if left[rid] != right[rid]]
        print("")
        print(f"  category changed between variants: {len(changed)}/{len(flipped)}")
        for rid in changed:
            print(
                f"    {rid}  gold {gold[rid]:<19} {variants[0]} {left[rid]:<19} "
                f"{variants[1]} {right[rid]}"
            )
    return 0


def main(argv: list[str]) -> int:
    if "--report" in argv:
        return report()

    gold = load_gold()
    variant_prompts = prompts()
    done = {(r["variant"], r["review_id"]) for r in load_done()}

    stats = Stats()
    for name, prompt in variant_prompts.items():
        variant_stats = run_variant(name, prompt, gold, done)
        for field in ("calls", "prompt_tokens", "completion_tokens", "seconds", "retries"):
            setattr(stats, field, getattr(stats, field) + getattr(variant_stats, field))

    print("")
    print(f"[cost] {stats.calls} calls, {stats.seconds:.0f}s, ${cost_usd(stats):.4f}")
    return report()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
