"""The Fix List: what to fix next, ranked by share x mean severity.

Input is `data/sample/rows.csv` (the labels) and the window table in `src/version.py`.
Output is two files the app only has to read:

    data/sample/fix_list.csv   one row per category per window, plus a `window = all` block
    out/windows.csv    the five windows, their builds and their size

A row is a category inside one window, never a single review: one review carries
one label (R1), so "it crashes and the ads are awful" counts once, as a crash.
Shares are out of the reviews in that window, and sum to 100% including `none`,
which is present as a row but never ranked - it is the fraction that asks for
nothing.

`is_new` is not a review label. On the `all` block each category carries
`share_from_latest` (how much of that category's volume comes from the newest
window), `vs_corpus` (the same share divided by the corpus baseline: 25.7% of all
reviews come from the newest release) and a sentence saying what that means. A
category at 1.0 is spread like the corpus; well above 1.0 means the complaint is
concentrated in the release we are about to patch.

    python -m src.fixlist
"""

from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd

try:  # imported as `src.fixlist` from the repo root
    from .version import LATEST, ROOT_ROW, annotate, check, describe
except ImportError:  # run as a plain script: `python src/fixlist.py`
    from version import LATEST, ROOT_ROW, annotate, check, describe

ROOT = Path(__file__).resolve().parents[2]
ROWS = ROOT / "data" / "sample" / "rows.csv"
FIX_LIST = ROOT / "data" / "sample" / "fix_list.csv"
WINDOWS_OUT = ROOT / "data" / "sample" / "windows.csv"

ISSUES = [
    "stability",
    "product_experience",
    "monetisation",
    "service_governance",
]
CATEGORIES = ISSUES + ["none"]

# Below this many reviews a percentage is a coin flip; say so instead of ranking it.
THIN = 10
UNREADABLE = 5

COLUMNS = [
    "window",
    "window_label",
    "versions",
    "n_reviews",
    "category",
    "n",
    "share",
    "mean_severity",
    "priority",
    "rank",
    "share_from_latest",
    "vs_corpus",
    "signal",
    "read",
]

# How far from the corpus baseline a category has to sit before it is called out.
OVER = 1.2
UNDER = 0.8


def load(path: Path = ROWS) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    if not len(frame):
        raise SystemExit(f"{path} is empty - run `python -m src.run` first")
    errors = frame[frame["category"] == "parse_error"]
    if len(errors):
        print(f"[warn] {len(errors)} parse_error rows are excluded from the shares")
        frame = frame[frame["category"] != "parse_error"]
    frame["severity"] = frame["severity"].astype(int)
    return frame


def read_note(n: int) -> str:
    if n < UNREADABLE:
        return f"unreadable: n<{UNREADABLE}"
    if n < THIN:
        return f"thin: n<{THIN}"
    return ""


def signal_text(ratio: float) -> str:
    if ratio >= OVER:
        return "concentrated in the latest release"
    if ratio <= UNDER:
        return "mostly older releases"
    return "spread like the corpus"


def block(frame: pd.DataFrame, window: str, label: str, builds: str, n_all: int) -> list[dict]:
    """One window's rows: every category, ranked, `none` last and unranked."""
    n_reviews = len(frame)
    out = []
    for category in CATEGORIES:
        part = frame[frame["category"] == category]
        n = len(part)
        share = n / n_reviews if n_reviews else 0.0
        mean_sev = float(part["severity"].mean()) if n else 0.0
        out.append(
            {
                "window": window,
                "window_label": label,
                "versions": builds,
                "n_reviews": n_reviews,
                "category": category,
                "n": n,
                "share": f"{share:.4f}",
                "mean_severity": f"{mean_sev:.2f}",
                "priority": f"{share * mean_sev:.4f}",
                "rank": "",
                "share_from_latest": "",
                "vs_corpus": "",
                "signal": "",
                "read": read_note(n),
            }
        )
    ranked = sorted(
        [r for r in out if r["category"] in ISSUES], key=lambda r: -float(r["priority"])
    )
    for position, row in enumerate(ranked, start=1):
        row["rank"] = str(position)
    return out


def main() -> int:
    frame = load()
    check(frame)
    frame = annotate(frame)
    n_all = len(frame)

    windows = []
    for window, builds in ROOT_ROW:
        part = frame[frame["window"] == window]
        windows.append(
            {
                "window": window,
                "label": describe(window),
                "versions": ", ".join(builds),
                "n_reviews": len(part),
                "share": f"{len(part) / n_all:.4f}",
                "is_latest": window == LATEST,
            }
        )

    rows = block(frame, "all", "all windows", "12 builds", n_all)

    # The new/recurring signal lives on the `all` block: it is a property of the
    # category across the release history, not of one window.
    latest_share = (frame["window"] == LATEST).mean()
    for row in rows:
        part = frame[frame["category"] == row["category"]]
        n = len(part)
        if not n or row["category"] == "none":
            continue
        share_latest = float((part["window"] == LATEST).mean())
        ratio = share_latest / latest_share if latest_share else 0.0
        row["share_from_latest"] = f"{share_latest:.4f}"
        row["vs_corpus"] = f"{ratio:.2f}"
        row["signal"] = signal_text(ratio)

    for window, builds in ROOT_ROW:
        part = frame[frame["window"] == window]
        rows.extend(block(part, window, describe(window), ", ".join(builds), n_all))

    FIX_LIST.parent.mkdir(parents=True, exist_ok=True)
    with FIX_LIST.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    with WINDOWS_OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(windows[0]))
        writer.writeheader()
        writer.writerows(windows)

    # ---------------- console ----------------
    print(f"[fix list] {n_all} reviews, {len(windows)} windows, "
          f"{latest_share:.1%} of them from the latest release")
    print("")
    print("  rank  category              share  mean sev  priority  from latest  vs corpus  signal")
    for row in sorted(
        [r for r in rows if r["window"] == "all" and r["category"] in ISSUES],
        key=lambda r: int(r["rank"]),
    ):
        print(
            f"  {row['rank']:>4}  {row['category']:<19} {float(row['share']):>5.1%}  "
            f"{row['mean_severity']:>8}  {row['priority']:>8}  "
            f"{float(row['share_from_latest']):>11.1%}  {row['vs_corpus']:>9}  {row['signal']}"
        )
    print("")
    for window in [w for w, _ in ROOT_ROW]:
        part = [r for r in rows if r["window"] == window and r["category"] in ISSUES]
        top = min(part, key=lambda r: int(r["rank"]))
        print(
            f"  {describe(window):<12} n={top['n_reviews']:<4} first = {top['category']:<19} "
            f"share {float(top['share']):>5.1%}  priority {top['priority']}"
        )
    print("")
    print("[wrote]", FIX_LIST.relative_to(ROOT), "and", WINDOWS_OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
