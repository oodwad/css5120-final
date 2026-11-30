"""Version windows: 12 released builds become 5 comparable periods.

The corpus has no dates. `RC_ver` is a build number, so it orders the releases
(8.8.20 -> 8.8.40) but says nothing about when they happened. A single build is
also a bad unit of analysis here: the 12 builds hold 271, 233, 132, 97, 96, 63,
39, 27, 24, 11, 6 and 1 reviews. "33% of three reviews" is noise.

So contiguous builds are grouped into five windows of at least 100 reviews:

    W1  8.8.20.544  8.8.22.510                           228
    W2  8.8.24.307  8.8.26.56  8.8.26.408                 103
    W3  8.8.28.409  8.8.32.508                           124
    W4  8.8.34.429  8.8.36.521  8.8.36.522               288
    W5  8.8.38.444  8.8.40.470    <- the latest           257

The table is declared rather than computed, for the same reason the codebook
states its rules: an even split on review count is impossible (a 271-review
build cannot be divided) and a greedy rule would draw boundaries a reader cannot
check. `check()` then enforces it - every build in the corpus belongs to exactly
one window, the windows are contiguous in release order, and each one is large
enough to carry a percentage.

`is_new` is not stored on a review by the extraction run. It is the window test
below: a review is from the latest release if its build sits in the last window,
and the Fix List uses that to ask whether a category is over-represented there.

    python -m src.version
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

ROOT_ROW = [
    ("W1", ["8.8.20.544", "8.8.22.510"]),
    ("W2", ["8.8.24.307", "8.8.26.56", "8.8.26.408"]),
    ("W3", ["8.8.28.409", "8.8.32.508"]),
    ("W4", ["8.8.34.429", "8.8.36.521", "8.8.36.522"]),
    ("W5", ["8.8.38.444", "8.8.40.470"]),
]

WINDOWS: dict[str, str] = {build: window for window, builds in ROOT_ROW for build in builds}
LATEST = ROOT_ROW[-1][0]
FIRST = ROOT_ROW[0][0]
MIN_REVIEWS = 100


def parse_release(text: str) -> tuple[int, ...]:
    """`8.8.26.408` -> (8, 8, 26, 408), so builds compare as numbers, not as text."""
    parts = str(text).strip().split(".")
    if not parts or not all(part.isdigit() for part in parts):
        raise ValueError(f"not a release number: {text!r}")
    return tuple(int(part) for part in parts)


def builds_of(window: str) -> list[str]:
    return [build for w, builds in ROOT_ROW if w == window for build in builds]


def describe(window: str) -> str:
    """`W5 (latest)` / `W1 (oldest)`, for a table a reader can point at."""
    if window == LATEST:
        return f"{window} (latest)"
    if window == FIRST:
        return f"{window} (oldest)"
    return window


def window_of(build: str) -> str:
    try:
        return WINDOWS[str(build).strip()]
    except KeyError:
        raise KeyError(
            f"build {build!r} is not assigned to a window; add it to ROOT_ROW in src/version.py"
        ) from None


def annotate(frame: pd.DataFrame) -> pd.DataFrame:
    """Add `window`, and `is_new`: is this review from the latest release?"""
    out = frame.copy()
    out["window"] = out["RC_ver"].map(window_of)
    out["is_new"] = out["window"] == LATEST
    return out


def check(frame: pd.DataFrame) -> pd.Series:
    """Enforce the declared table against the data. Raises on anything that drifts."""
    present = set(frame["RC_ver"].astype(str).str.strip())
    unknown = present - set(WINDOWS)
    if unknown:
        raise SystemExit(f"builds in the corpus with no window: {sorted(unknown)}")

    ordered = [(w, [parse_release(v) for v in vs]) for w, vs in ROOT_ROW]
    for (left, left_builds), (right, right_builds) in zip(ordered, ordered[1:]):
        if max(left_builds) >= min(right_builds):
            raise SystemExit(
                f"windows {left} and {right} are not in release order; "
                "the table in src/version.py has to follow the build numbers"
            )

    sizes = (
        frame.assign(window=frame["RC_ver"].map(window_of))
        .groupby("window", observed=True)
        .size()
        .reindex([w for w, _ in ROOT_ROW], fill_value=0)
    )
    thin = [(w, int(n)) for w, n in sizes.items() if n < MIN_REVIEWS]
    if thin:
        raise SystemExit(
            f"window(s) below {MIN_REVIEWS} reviews: {thin} - merge them, or lower MIN_REVIEWS "
            "and say so in the report"
        )
    return sizes.rename("n_reviews")


def main() -> int:
    frame = pd.read_csv(ROOT / "data" / "sample" / "rows.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    check(frame)
    print(f"[windows] {frame['RC_ver'].nunique()} builds -> {len(ROOT_ROW)} windows, {len(frame)} reviews")
    rows = []
    for window, builds in ROOT_ROW:
        n = int(frame["RC_ver"].isin(builds).sum())
        rows.append(
            {
                "window": describe(window),
                "n": n,
                "share": f"{n / len(frame):.1%}",
                "versions": ", ".join(builds),
            }
        )
    print(pd.DataFrame(rows).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
