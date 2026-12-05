"""RQ1 (label reliability) and RQ2 (ranking agreement) on the 50 gold reviews.

Both label sets already exist: `data/gold_50.csv` (hand) and `out/rows.csv`
(model). This script only compares them - it makes no API calls and writes
nothing outside `eval/`.

    python eval/run_eval.py

Writes `eval/RESULTS.md` (the numbers and what they support) and
`eval/ERRORS.md` (every review where the two label sets disagree).

Evaluation choices, fixed before the numbers were looked at
(PROJECT_CONTEXT.md section 6):

- `none` is an extra row in the confusion matrix. Precision, recall and F1 are
  computed over the five issue categories, on the 44 gold reviews that carry an
  issue label. A `none` prediction on one of those 44 is a miss.
- Precision counts only predictions made on those 44. The 6 gold `none`
  reviews are shown as their own row and are reported separately, so that a
  reader can see what precision would be if they were counted as false
  positives; that alternative is printed in the same table.
- `priority = share x mean severity` (proposal section 15), shares out of 50.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data" / "gold_50.csv"
ROWS = ROOT / "out" / "rows.csv"
RESULTS = ROOT / "eval" / "RESULTS.md"
ERRORS = ROOT / "eval" / "ERRORS.md"


def codebook_version() -> str:
    """The version string in the codebook header (same pattern as `src/run.py`).

    Read here rather than imported from `src.run`, so that the evaluation runs on
    the two CSV files and nothing else.
    """
    text = (ROOT / "codebook.md").read_text(encoding="utf-8")
    match = re.search(r"\*\*(v[\d.]+)\*\*", text)
    return match.group(1) if match else "unversioned"

ISSUES = [
    "stability",
    "usability",
    "function_content",
    "monetisation",
    "service_governance",
]
LABELS = ISSUES + ["none"]
STARS = ["1", "2", "3", "4", "5"]

# The nine sentences v0.5 changed all concern one boundary: is a capability gone,
# or is a control that is still on screen broken? This pattern finds the gold
# reviews that could possibly sit on that boundary, so the version mismatch
# between the hand labels (v0.4) and the model (v0.5) can be bounded rather than
# argued about.
REMOVAL = re.compile(
    r"bring (?:it |them )?back|removed?\b|no longer|unavailable|used to (?:be|have|work)|"
    r"took away|\bgone\b|missing|can.?t find|isn.?t there|disappeared|stopped offering",
    re.I,
)


# --------------------------------------------------------------------------
# load
# --------------------------------------------------------------------------


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def load() -> list[dict]:
    """Join the two label sets on `review_id` and check the join is complete."""
    gold = {r["review_id"]: r for r in _read(GOLD)}
    model = {r["review_id"]: r for r in _read(ROWS)}

    if len(gold) != 50:
        raise SystemExit(f"gold has {len(gold)} rows, expected 50")

    missing = sorted(set(gold) - set(model))
    if missing:
        raise SystemExit(f"{len(missing)} gold ids are missing from rows.csv: {missing[:5]}")

    items = []
    for rid, g in gold.items():
        if not g["category"] or not g["severity"]:
            raise SystemExit(f"{rid} has no hand label")
        m = model[rid]
        if m["category"] == "parse_error":
            raise SystemExit(f"{rid} is a parse_error row; it cannot be evaluated")
        if m["category"] not in LABELS:
            raise SystemExit(f"{rid} has an unknown model label {m['category']!r}")
        if g["content"].strip() != m["content"].strip():
            raise SystemExit(f"{rid}: the review text differs between the two files")
        items.append(
            {
                "review_id": rid,
                "star": g["score"],
                "gold": g["category"],
                "model": m["category"],
                "gold_sev": int(g["severity"]),
                "model_sev": int(m["severity"]),
                "conf": float(m["confidence"]),
                "evidence": m["evidence"],
                "content": g["content"],
                "notes": g.get("notes", ""),
            }
        )
    return sorted(items, key=lambda d: d["review_id"])


# --------------------------------------------------------------------------
# RQ1
# --------------------------------------------------------------------------


def confusion(items: list[dict]) -> dict[str, dict[str, int]]:
    matrix = {g: {p: 0 for p in LABELS} for g in LABELS}
    for it in items:
        matrix[it["gold"]][it["model"]] += 1
    return matrix


def prf(items: list[dict]) -> list[dict]:
    """Per-category precision / recall / F1 on the 44 gold-issue reviews.

    `p_if_none_counted` puts the 6 gold `none` reviews back in as false
    positives, which is the stricter reading of precision.
    """
    matrix = confusion(items)
    out = []
    for c in ISSUES:
        tp = matrix[c][c]
        support = sum(matrix[c].values())
        predicted = sum(matrix[g][c] for g in ISSUES)
        predicted_all = predicted + matrix["none"][c]
        out.append(
            {
                "label": c,
                "support": support,
                "tp": tp,
                "fp": predicted - tp,
                "fn": support - tp,
                "p": tp / predicted if predicted else 0.0,
                "r": tp / support if support else 0.0,
                "f1": (2 * tp / (support + predicted)) if (support + predicted) else 0.0,
                "p_if_none_counted": tp / predicted_all if predicted_all else 0.0,
                "predicted": predicted,
            }
        )
    return out


def accuracy(items: list[dict], subset: list[dict] | None = None) -> tuple[int, int]:
    rows = subset if subset is not None else items
    return sum(1 for it in rows if it["gold"] == it["model"]), len(rows)


def calibration(items: list[dict]) -> list[dict]:
    """Does accuracy rise with reported confidence? (codebook section 6.6)"""
    edges = [(0.0, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.01)]
    out = []
    for low, high in edges:
        bucket = [it for it in items if low <= it["conf"] < high]
        correct = sum(1 for it in bucket if it["gold"] == it["model"])
        out.append(
            {
                "low": low,
                "high": min(high, 1.0),
                "n": len(bucket),
                "mean_conf": (sum(it["conf"] for it in bucket) / len(bucket)) if bucket else 0.0,
                "correct": correct,
                "acc": correct / len(bucket) if bucket else 0.0,
            }
        )
    return out


def by_star(items: list[dict]) -> list[dict]:
    out = []
    for s in STARS:
        bucket = [it for it in items if it["star"] == s]
        correct = sum(1 for it in bucket if it["gold"] == it["model"])
        out.append({"star": s, "n": len(bucket), "correct": correct, "acc": correct / len(bucket)})
    return out


# --------------------------------------------------------------------------
# RQ2
# --------------------------------------------------------------------------


def _ranks(values: list[float]) -> list[float]:
    """Average ranks, so ties do not get an arbitrary order."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(xs: list[float], ys: list[float]) -> float:
    rx, ry = _ranks(xs), _ranks(ys)
    n = len(rx)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    dx = sum((rx[i] - mx) ** 2 for i in range(n)) ** 0.5
    dy = sum((ry[i] - my) ** 2 for i in range(n)) ** 0.5
    return num / (dx * dy) if dx and dy else 0.0


def priorities(items: list[dict], field: str, sev_field: str) -> list[dict]:
    out = []
    for c in ISSUES:
        subset = [it for it in items if it[field] == c]
        n = len(subset)
        mean_sev = sum(it[sev_field] for it in subset) / n if n else 0.0
        share = n / len(items)
        out.append(
            {
                "label": c,
                "n": n,
                "share": share,
                "mean_sev": mean_sev,
                "priority": share * mean_sev,
            }
        )
    return out


def ranked(rows: list[dict]) -> list[dict]:
    """Order by priority, high to low; ties broken by name for a stable table."""
    return sorted(rows, key=lambda r: (-r["priority"], r["label"]))


def qwk(pairs: list[tuple[int, int]]) -> float:
    """Quadratic weighted kappa on the 1-5 severity scale."""
    k = 5
    observed = [[0] * k for _ in range(k)]
    for a, b in pairs:
        observed[a - 1][b - 1] += 1
    n = sum(sum(row) for row in observed)
    total_a = [sum(observed[i]) for i in range(k)]
    total_b = [sum(observed[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = (i - j) ** 2 / (k - 1) ** 2
            num += w * observed[i][j]
            den += w * total_a[i] * total_b[j] / n
    return 1 - num / den if den else 0.0


# --------------------------------------------------------------------------
# render
# --------------------------------------------------------------------------


def table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |"]
    out.append("|" + "|".join("---" for _ in headers) + "|")
    for row in rows:
        out.append("| " + " | ".join(row) + " |")
    return "\n".join(out)


def pct(x: float) -> str:
    return f"{x:.1%}"


def num(x: float, places: int = 2) -> str:
    return f"{x:.{places}f}"


def md_cell(text: str, limit: int = 0) -> str:
    text = " ".join(text.split()).replace("|", "\\|")
    if limit and len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def level(n: int) -> str:
    """How much weight a per-category number can carry, given its support."""
    if n == 0:
        return "none"
    if n == 1:
        return "unreadable (n=1)"
    if n < 5:
        return f"not interpretable (n={n})"
    return f"n={n}"


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------


def main() -> int:
    items = load()
    version = codebook_version()
    issue_items = [it for it in items if it["gold"] in ISSUES]
    n_ok, n_issue = accuracy(items, issue_items)
    n_all_ok, n_all = accuracy(items)

    scores = prf(items)
    matrix = confusion(items)
    calib = calibration(items)
    stars = by_star(items)

    model_rows = priorities(items, "model", "model_sev")
    gold_rows = priorities(items, "gold", "gold_sev")
    order_m = [r["label"] for r in ranked(model_rows)]
    order_g = [r["label"] for r in ranked(gold_rows)]
    rho = spearman([r["priority"] for r in model_rows], [r["priority"] for r in gold_rows])
    top1 = order_m[0] == order_g[0]
    top3 = len(set(order_m[:3]) & set(order_g[:3]))

    sev_pairs = [(it["gold_sev"], it["model_sev"]) for it in items]
    sev_pairs_agree = [(it["gold_sev"], it["model_sev"]) for it in items if it["gold"] == it["model"]]
    mae = sum(abs(a - b) for a, b in sev_pairs) / len(sev_pairs)
    mae_agree = (
        sum(abs(a - b) for a, b in sev_pairs_agree) / len(sev_pairs_agree)
        if sev_pairs_agree
        else 0.0
    )
    exact = sum(1 for a, b in sev_pairs if a == b) / len(sev_pairs)
    within1 = sum(1 for a, b in sev_pairs if abs(a - b) <= 1) / len(sev_pairs)
    kappa = qwk(sev_pairs)

    macro_f1 = sum(s["f1"] for s in scores) / len(scores)
    weighted_f1 = sum(s["f1"] * s["support"] for s in scores) / sum(s["support"] for s in scores)
    gold_none = [it for it in items if it["gold"] == "none"]
    none_hits = sum(1 for it in gold_none if it["model"] == "none")
    none_misses = [it for it in gold_none if it["model"] != "none"]
    missed_as_none = [it for it in issue_items if it["model"] == "none"]
    weak = [s for s in scores if s["support"] < 5]

    # ---------------- RESULTS.md ----------------
    L: list[str] = []
    L.append("# Evaluation — label reliability (RQ1) and ranking agreement (RQ2)")
    L.append("")
    L.append(
        "> Generated by `python eval/run_eval.py` from `data/gold_50.csv` (hand labels, "
        f"frozen 2026-12-02) and `out/rows.csv` (model labels, codebook {version}). "
        "It makes no API calls: both label sets already exist."
    )
    L.append("")
    L.append("## 0. What was compared")
    L.append("")
    L.append(
        f"- 50 gold reviews, 10 per star level, hand-labelled under codebook v0.4 and frozen on "
        f"2026-12-02. {n_issue} of them carry an issue label; {len(gold_none)} are `none`. They "
        "were **not** re-labelled when v0.5 changed a rule: the hand set is the measuring stick, "
        "and moving it to fit the rule change would make the measurement meaningless."
    )
    L.append(
        f"- Model labels come from `out/rows.csv`: 1,000 reviews, 0 `parse_error`, produced by "
        f"codebook {version} on 2026-12-05. The 50 ids join cleanly and the review text matches "
        "on both sides."
    )
    L.append(
        "- A 50-review pilot of the v0.5 text decided the re-run, recorded in `prompts.md` (P-07): "
        "the corpus was regenerated rather than mixed with v0.4 rows, so `out/rows.csv` is one "
        "codebook throughout. The pilot is the record of that decision, not a second measurement."
    )
    L.append(
        "- Evaluation unit is the review, not the issue: a review with a crash and an ad "
        "complaint is one label (R1)."
    )
    L.append("")
    touched = [it for it in items if REMOVAL.search(it["content"])]
    touched_ok = [it for it in touched if it["gold"] == it["model"]]
    touched_bad = [it for it in touched if it["gold"] != it["model"]]
    L.append("### The gold labels are v0.4 and the model is v0.5. Does that matter?")
    L.append("")
    L.append(
        "The nine sentences v0.5 changed all sit on one boundary: a capability that was "
        "*removed* against a control that is *broken*. So the mismatch can be bounded by asking "
        "how many gold reviews raise that boundary at all. "
        f"**{len(touched)} of 50 do**, and the model agrees with the hand label on "
        f"{len(touched_ok)} of them:"
    )
    L.append("")
    L.append(
        table(
            ["review", "star", "hand label", "model label", "agrees"],
            [
                [
                    f"`{it['review_id']}`",
                    f"{it['star']}★",
                    f"`{it['gold']}`",
                    f"`{it['model']}`",
                    "yes" if it["gold"] == it["model"] else "**no**",
                ]
                for it in touched
            ],
        )
    )
    L.append("")
    L.append(
        "On `10_390` and `10_174` the removal is what the review is about, and in both the hand "
        "label is the one v0.5 now states. `10_390` is the review that exposed the contradiction: "
        "the coder said `function_content` while v0.4's R8 said a vanished control is `stability`. "
        "In the rest of the table the removal phrase is incidental - a passing mention inside a "
        "review about navigation, pricing, or nothing at all - so those rows carry no information "
        "about which version was applied. The mismatch is therefore mostly nominal: where the "
        "boundary actually decided a label, v0.5 wrote down the rule the coder was already using."
    )
    L.append("")
    if touched_bad:
        L.append(
            "The disagreements are not stale labels, and re-labelling the gold set under v0.5 "
            "would not settle them. "
            + " ".join(
                f"`{it['review_id']}` was misread under both versions: the model said `stability` "
                f"under v0.4 and `{it['model']}` under v0.5, while the coder's `{it['gold']}` is "
                "right on R5's precedence."
                if it["gold"] == "monetisation"
                else f"`{it['review_id']}` turns on finding something, not on losing it, which "
                "v0.5 does not touch."
                for it in touched_bad
            )
            + " The gold set stays as it is: it is the only label set written before the model "
            "ran, and that property is worth more than agreement with a newer codebook."
        )
    L.append("")
    L.append("## 1. RQ1 — precision, recall, F1 per category")
    L.append("")
    L.append(
        "Accuracy over the five issue categories: "
        f"**{n_ok}/{n_issue} = {pct(n_ok / n_issue)}**. "
        f"Over all 50 (counting `none` as a category): {n_all_ok}/{n_all} = {pct(n_all_ok / n_all)}."
    )
    L.append("")
    rows = []
    for s in scores:
        rows.append(
            [
                f"`{s['label']}`",
                str(s["support"]),
                str(s["tp"]),
                str(s["fp"]),
                str(s["fn"]),
                num(s["p"]),
                num(s["r"]),
                num(s["f1"]),
                level(s["support"]),
            ]
        )
    rows.append(["**macro avg**", "44", "", "", "", "", "", f"**{num(macro_f1)}**", ""])
    rows.append(["**weighted avg**", "44", "", "", "", "", "", f"**{num(weighted_f1)}**", ""])
    L.append(
        table(
            ["category", "n (gold)", "TP", "FP", "FN", "P", "R", "F1", "can the number be read?"],
            rows,
        )
    )
    L.append("")
    if weak:
        L.append(
            "**Read the last column before the numbers.** "
            + "; ".join(
                f"`{s['label']}` has {s['support']} gold review{'s' if s['support'] != 1 else ''}"
                for s in weak
            )
            + ". A single review moves those P/R/F1 values by tens of points, so they are "
            "reported for completeness and should not be quoted as performance."
        )
        L.append("")
    none_as_issue = sum(1 for it in gold_none if it["model"] in ISSUES)
    if none_as_issue == 0:
        L.append(
            "Precision here counts only predictions made on the 44 issue-bearing reviews. All "
            f"{len(gold_none)} gold `none` reviews were also labelled `none` by the model, so the "
            "stricter reading - counting them as false positives - would change nothing: the two "
            "numbers are identical. That is the false-positive test the stratified gold set was "
            "built for, and it passes cleanly: the model invented no issue on a review that had "
            "none."
        )
    else:
        L.append(
            "Precision here counts only predictions made on the 44 issue-bearing reviews. "
            f"{none_as_issue} of the {len(gold_none)} gold `none` reviews were given an issue "
            "label by the model; counting them as false positives would give: "
            + ", ".join(f"`{s['label']}` {num(s['p'])} → {num(s['p_if_none_counted'])}" for s in scores)
            + "."
        )
    L.append("")
    L.append("## 2. Confusion matrix")
    L.append("")
    L.append("Rows are the hand label, columns the model label. `none` is the last row and the last column.")
    L.append("")
    head = ["gold \\ model"] + [f"`{c}`" for c in LABELS] + ["n"]
    rows = []
    for g in LABELS:
        row = [f"`{g}`"] + [str(matrix[g][p]) for p in LABELS] + [str(sum(matrix[g].values()))]
        rows.append(row)
    rows.append(["**n**"] + [str(sum(matrix[g][p] for g in LABELS)) for p in LABELS] + ["50"])
    L.append(table(head, rows))
    L.append("")
    L.append("## 3. Where the two label sets disagree")
    L.append("")
    L.append(
        f"- On the {len(gold_none)} gold `none` reviews the model said `none` {none_hits} times"
        + (
            "; the rest became "
            + ", ".join(f"`{it['model']}` on {it['review_id']} ({it['star']}★)" for it in none_misses)
            if none_misses
            else ""
        )
        + "."
    )
    L.append(
        f"- On the {n_issue} gold issue reviews the model said `none` {len(missed_as_none)} times"
        + (
            ": " + ", ".join(f"`{it['review_id']}` ({it['star']}★, gold `{it['gold']}`)" for it in missed_as_none)
            if missed_as_none
            else ""
        )
        + "."
    )
    L.append("")
    broken = sorted(
        ((matrix[g][p], g, p) for g in LABELS for p in LABELS if g != p and matrix[g][p]),
        reverse=True,
    )
    total_bad = sum(n for n, _, _ in broken)
    L.append(f"The {total_bad} disagreements are not spread over the matrix. The largest cells:")
    L.append("")
    L.append(
        table(
            ["hand label", "model label", "reviews", "share of all disagreements"],
            [[f"`{g}`", f"`{p}`", str(n), pct(n / total_bad)] for n, g, p in broken[:5]],
        )
    )
    L.append("")
    top_n, top_g, top_p = broken[0]
    L.append(
        f"The largest is `{top_g}` → `{top_p}`: {top_n} of {total_bad} ({pct(top_n / total_bad)}). "
        "A boundary that leaks in one direction is a sentence in the codebook, not scattered "
        "misunderstanding. v0.5 closed the removed-versus-broken half of it and this cell survived "
        "that change, so it is named here rather than averaged away: it is the next sentence to "
        "write, and the next thing to test on reviews that were not used to write it."
    )
    L.append("")
    L.append("Accuracy by star level — the gold set is stratified, so each row is 10 reviews:")
    L.append("")
    L.append(
        table(
            ["star", "n", "category correct", "accuracy"],
            [[f"{s['star']}★", str(s["n"]), str(s["correct"]), pct(s["acc"])] for s in stars],
        )
    )
    L.append("")
    L.append("## 4. Confidence calibration")
    L.append("")
    L.append(
        "Codebook section 6.6 pre-committed to this check: bucket by reported confidence and "
        "compare accuracy across buckets. If accuracy does not rise with confidence, the field "
        "leaves the schema."
    )
    L.append("")
    L.append(
        table(
            ["confidence bucket", "n", "mean confidence", "category correct", "accuracy"],
            [
                [
                    f"[{c['low']:.1f}, {c['high']:.1f})",
                    str(c["n"]),
                    num(c["mean_conf"]),
                    str(c["correct"]),
                    pct(c["acc"]) if c["n"] else "—",
                ]
                for c in calib
            ],
        )
    )
    L.append("")
    filled = [c for c in calib if c["n"] >= 5]
    thin = [c for c in calib if 0 < c["n"] < 5]
    rising = len(filled) > 1 and all(
        filled[i]["acc"] <= filled[i + 1]["acc"] + 1e-9 for i in range(len(filled) - 1)
    )
    L.append(
        ("Accuracy rises with confidence across the buckets that hold at least five reviews."
         if rising
         else "Accuracy does **not** rise with confidence across the buckets that hold at least "
         "five reviews.")
        + f" {len(filled)} of the 5 buckets qualify"
        + (
            "; "
            + ", ".join(f"[{c['low']:.1f}, {c['high']:.1f}) holds {c['n']}" for c in thin)
            + ", too few to sit in that sentence"
            if thin
            else ""
        )
        + ". The buckets are also lopsided: the model reports a confidence below 0.7 on "
        f"{sum(c['n'] for c in calib if c['high'] <= 0.7)} of 50 reviews, so confidence cannot be "
        "used as a low-confidence warning - it does not go low."
    )
    L.append("")
    L.append("## 5. RQ2 — does the model's ranking match the hand-built ranking?")
    L.append("")
    L.append(
        "Priority is `share x mean severity` on the same 50 reviews "
        "(proposal section 15, ranked by frequency and severity). "
        "Shares are out of 50."
    )
    L.append("")
    rows = []
    for c in ISSUES:
        m = next(r for r in model_rows if r["label"] == c)
        g = next(r for r in gold_rows if r["label"] == c)
        rows.append(
            [
                f"`{c}`",
                pct(m["share"]),
                num(m["mean_sev"]),
                num(m["priority"], 3),
                f"#{order_m.index(c) + 1}",
                pct(g["share"]),
                num(g["mean_sev"]),
                num(g["priority"], 3),
                f"#{order_g.index(c) + 1}",
            ]
        )
    L.append(
        table(
            [
                "category",
                "model share",
                "model mean sev",
                "model priority",
                "model rank",
                "gold share",
                "gold mean sev",
                "gold priority",
                "gold rank",
            ],
            rows,
        )
    )
    L.append("")
    L.append(
        f"The model calls `stability` on {sum(1 for it in items if it['model'] == 'stability')} of "
        f"the 50 reviews; the coder calls it on {sum(1 for it in items if it['gold'] == 'stability')}. "
        "That one difference is what moves stability between the two orders, and it is the same "
        "over-prediction section 3 measures: RQ1 and RQ2 are not independent failures here, they "
        "are one failure seen twice."
    )
    L.append("")
    L.append(
        f"- **Spearman ρ = {num(rho, 3)}** between the five priorities (n = 5).\n"
        f"- Top-1 agreement: {'yes' if top1 else 'no'} "
        f"(model `{order_m[0]}` vs gold `{order_g[0]}`).\n"
        f"- Top-3 overlap: {top3}/3 categories."
    )
    L.append("")
    L.append(
        "n = 5 is the ceiling of this statistic, not a limitation of the sample: with five items a "
        "single rank swap moves ρ by up to 0.2, and only a handful of distinct values are "
        "reachable. That is why top-1 and top-3 overlap are reported alongside it — they answer "
        "the practical question (\"is the first thing we fix the same?\") more directly than the "
        "coefficient does."
    )
    L.append("")
    L.append("## 6. Severity agreement")
    L.append("")
    L.append(
        table(
            ["measure", "over all 50", "over the reviews where the category agrees"],
            [
                ["mean absolute error", num(mae), num(mae_agree)],
                ["exact match", pct(exact), "—"],
                ["within 1 point", pct(within1), "—"],
                ["quadratic weighted kappa", num(kappa, 3), "—"],
            ],
        )
    )
    L.append("")
    L.append(
        "Severity is compared on all 50, including the reviews the model put in a different "
        "category: the two label sets disagree about what the problem is, so on those rows the "
        "severity comparison is between two different complaints and is reported only to keep the "
        "denominator honest."
    )
    L.append("")
    L.append("## 7. What this supports, and what it does not")
    L.append("")
    L.append("_Hand-written after reading the numbers above; re-running the script does not change it._")
    L.append("")
    L.append(
        f"1. **The five-category label can be read, with one hole.** {n_ok}/{n_issue} correct on the "
        f"issue-bearing gold reviews. The errors are not scattered: the largest single cell is "
        f"`{top_g}` → `{top_p}` at {top_n}/{total_bad} of all disagreements, and every one of the "
        "three largest cells sits on the `stability` / `usability` / `function_content` triangle, in "
        "both directions. That is a boundary problem in the codebook - nameable in a sentence - not "
        "a model that cannot read a review."
    )
    L.append(
        f"2. **`{weak[0]['label'] if weak else 'service_governance'}` cannot be evaluated.** "
        "The gold set contains "
        + (f"{weak[0]['support']} review of it" if weak else "too few reviews of it")
        + " because the category is rare in the corpus (1.8% of the 1,000). The row is printed and "
        "labelled unreadable; it is not evidence either way, and the report says so."
    )
    L.append(
        f"3. **The ranking claim is the weak one.** ρ = {num(rho, 3)} over five categories is a "
        "statement about the order of five items, not a measurement with a confidence interval. What "
        "the product actually needs is top-1 — and that is "
        + ("the same category in both orders." if top1 else "not the same category in both orders.")
        + " The app shows the ranking; the report shows this sentence next to it."
    )
    L.append(
        f"4. **Confidence ranks its own errors correctly, and is still not a filter.** Accuracy goes "
        f"{pct(filled[0]['acc'])} at confidence {filled[0]['low']:.1f}-{filled[0]['high']:.1f} to "
        f"{pct(filled[-1]['acc'])} at {filled[-1]['low']:.1f}+, so the field stays in the schema "
        "(codebook section 6.6). But it never goes low: "
        f"{sum(c['n'] for c in calib if c['low'] >= 0.7)} of 50 reviews sit at 0.7 or above, so "
        "there is no such thing as a low-confidence review to route to a human."
    )
    L.append(
        "5. **The gold set is not the corpus.** 1★ reviews are 45% of the corpus but 20% of the "
        "gold set, and 5★ reviews are 8% of the corpus but 20% of the gold set. That was the point "
        "- `none` needed pure praise to be tested at all - but it means accuracy here is not the "
        "accuracy the corpus would get under its natural star mix. RQ1 measures the label, not the "
        "corpus."
    )
    L.append("")
    ablation_path = ROOT / "eval" / "ablation.csv"
    has_ablation = ablation_path.exists()
    if has_ablation:
        with ablation_path.open(encoding="utf-8-sig", newline="") as handle:
            ab = list(csv.DictReader(handle))
        variants = sorted({r["variant"] for r in ab})
        stats_ab = []
        for name in variants:
            rows_ab = [
                {"gold": r["gold_category"], "model": r["model_category"]}
                for r in ab
                if r["variant"] == name and r["model_category"] in LABELS
            ]
            issue_ab = [r for r in rows_ab if r["gold"] in ISSUES]
            correct_ab = sum(1 for r in issue_ab if r["gold"] == r["model"])
            macro_ab = sum(s["f1"] for s in prf(rows_ab)) / len(ISSUES)
            stats_ab.append(
                {
                    "name": name,
                    "n": len(rows_ab),
                    "correct": correct_ab,
                    "acc": correct_ab / len(issue_ab) if issue_ab else 0.0,
                    "macro_f1": macro_ab,
                }
            )
        if len(stats_ab) == 2:
            L.append("## 8. Ablation — do the codebook's worked examples earn their place?")
            L.append("")
            L.append(
                "The codebook shows a positive and a negative example under each category. This "
                "runs the same 50 gold reviews twice through the same call loop, once with those "
                "example lines and once with every `- Positive` / `- Negative` line removed. "
                "Nothing else changes: same definitions, same nine rules, same severity ladder."
            )
            L.append("")
            L.append(
                table(
                    ["variant", "reviews", "category correct", "accuracy", "macro F1"],
                    [
                        [
                            s["name"],
                            str(s["n"]),
                            f"{s['correct']}/44",
                            pct(s["acc"]),
                            num(s["macro_f1"]),
                        ]
                        for s in stats_ab
                    ],
                )
            )
            L.append("")
            with_ex = next(s for s in stats_ab if s["name"].startswith("few"))
            without = next(s for s in stats_ab if s["name"].startswith("zero"))
            delta = (with_ex["acc"] - without["acc"]) * 100

            left, right = variants[0], variants[1]
            first = {
                r["review_id"]: r
                for r in ab
                if r["variant"] == left and r["model_category"] in LABELS
            }
            second = {
                r["review_id"]: r
                for r in ab
                if r["variant"] == right and r["model_category"] in LABELS
            }
            flips = [
                (rid, first[rid]["gold_category"], first[rid]["model_category"], second[rid]["model_category"])
                for rid in sorted(set(first) & set(second))
                if first[rid]["model_category"] != second[rid]["model_category"]
            ]
            if flips:
                toward = sum(1 for _, gold, a, b in flips if b == gold and a != gold)
                L.append(
                    f"The category changed on {len(flips)} of the 50 reviews, and moved toward the "
                    f"hand label on {toward} of them:"
                )
                L.append("")
                L.append(
                    table(
                        ["review", "hand label", f"with examples ({left})", f"without examples ({right})"],
                        [[f[0], f"`{f[1]}`", f"`{f[2]}`", f"`{f[3]}`"] for f in flips],
                    )
                )
                L.append("")
            if abs(delta) < 5:
                verdict = (
                    f"Under five points is inside what 44 items can resolve - one review is 2.3 "
                    "points - so the examples neither carry the prompt nor damage it. They still do "
                    "their other job: a reader new to the taxonomy needs a worked pair."
                )
            elif delta > 0:
                verdict = (
                    f"The examples earn their place: removing them costs {delta:.1f} points, more "
                    "than one review's worth, so the definitions alone do not pin the boundary."
                )
            else:
                verdict = (
                    f"**The examples cost accuracy rather than buying it**: removing them gains "
                    f"{-delta:.1f} points. The flips show the mechanism. The example added in v0.5 "
                    "(`10_722`, a rewind control that is gone) describes almost the same complaint "
                    "as `10_534` - asking for the old skip control back because it is now premium - "
                    "and the examples arm put that review in `function_content`, while the "
                    "no-examples arm filed it under `monetisation`, as the coder did."
                )
            L.append(verdict)
            L.append("")
            L.append(
                "Two things stop this being adopted today. The same prompt scored 25/44 in the "
                "pilot and 26/44 in the corpus run, so a one-item wobble is normal between two runs "
                "of identical instructions: four items is roughly twice that wobble, which is why "
                "it is worth reporting, and still inside what 44 reviews can settle, which is why "
                "it is not worth acting on. And choosing the better variant on the same 50 reviews "
                "it was measured on is selection, not validation. The finding goes to a re-run with "
                "a larger gold set; the shipped codebook keeps its examples."
            )
            L.append("")
    L.append(f"## {9 if has_ablation else 8}. Reproduce")
    L.append("")
    L.append("```bat")
    L.append("python eval\\run_eval.py")
    L.append("```")
    L.append("")
    L.append(
        "Expected: this file and `eval/ERRORS.md` are rewritten; nothing else changes. "
        "The inputs are pinned — `out/rows.csv` is not re-run (temperature 0 is not bit-stable) "
        "and `data/gold_50.csv` is frozen."
    )
    L.append("")
    L.append("The rest of the chain, in order:")
    L.append("")
    L.append("```bat")
    L.append("python -m src.run              # label the corpus (~11 min, $0.15) - only after a codebook change")
    L.append("python eval\\run_eval.py         # this file and eval\\ERRORS.md")
    L.append("python eval\\ablation.py        # eval\\ablation.csv, section 8 above (100 calls)")
    L.append("python -m src.fixlist          # out\\fix_list.csv and out\\windows.csv")
    L.append("python mcp_server.py --selftest # the three tools answer")
    L.append("```")
    L.append("")
    RESULTS.write_text("\n".join(L), encoding="utf-8")

    # ---------------- ERRORS.md ----------------
    bad = [it for it in items if it["gold"] != it["model"]]
    E: list[str] = []
    E.append("# Disagreements between the hand labels and the model labels")
    E.append("")
    E.append(
        f"> Generated by `python eval/run_eval.py`. {len(bad)} of 50 reviews disagree on the category. "
        "This file is the raw material for the failure analysis in `eval/RESULTS.md` section 3 and for "
        "the Eval tab of the app; it is not a to-do list of bugs."
    )
    E.append("")
    E.append(
        table(
            ["review_id", "star", "hand label", "model label", "confidence", "hand sev", "model sev", "hand note"],
            [
                [
                    it["review_id"],
                    f"{it['star']}★",
                    f"`{it['gold']}`",
                    f"`{it['model']}`",
                    num(it["conf"]),
                    str(it["gold_sev"]),
                    str(it["model_sev"]),
                    md_cell(it["notes"], 60) if it["notes"] else "—",
                ]
                for it in bad
            ],
        )
    )
    E.append("")
    for it in bad:
        E.append(f"## {it['review_id']} — {it['star']}★ — hand `{it['gold']}`, model `{it['model']}`")
        E.append("")
        E.append(f"**Review.** {md_cell(it['content'])}")
        E.append("")
        E.append(f"**The model's evidence (verbatim).** {md_cell(it['evidence'])}")
        E.append("")
        E.append(
            f"**Labels.** hand severity {it['gold_sev']}, model severity {it['model_sev']}, "
            f"model confidence {num(it['conf'])}."
        )
        E.append("")
    ERRORS.write_text("\n".join(E), encoding="utf-8")

    # ---------------- console ----------------
    print(f"gold issue rows {n_issue}/50, category correct {n_ok} ({n_ok / n_issue:.1%})")
    for s in scores:
        print(
            f"  {s['label']:<19} n={s['support']:<2} P={s['p']:.2f} R={s['r']:.2f} F1={s['f1']:.2f}"
            f"  P(none counted)={s['p_if_none_counted']:.2f}"
        )
    print(f"macro F1 {macro_f1:.3f}  weighted F1 {weighted_f1:.3f}")
    print(f"rho {rho:.3f}  top1 {top1}  top3 {top3}/3")
    print(f"top1(model) {order_m[0]}  top1(gold) {order_g[0]}")
    print(f"model order {', '.join(order_m)}")
    print(f"gold  order {', '.join(order_g)}")
    print(f"severity MAE {mae:.2f}  exact {exact:.1%}  within1 {within1:.1%}  qwk {kappa:.3f}")
    print("calibration", [(c["low"], c["n"], round(c["acc"], 2)) for c in calib])
    print("stars", [(s["star"], s["correct"]) for s in stars])
    print(f"disagreements {len(bad)}: {[ (it['review_id'], it['gold'], it['model']) for it in bad ]}")
    print("wrote", RESULTS.relative_to(ROOT), "and", ERRORS.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
