"""Shared constants, data access and the pure helpers behind the app.

Everything here is imported by the pages; nothing here draws a page.
"""


from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP = Path(__file__).resolve().parent
ROOT = APP.parent
sys.path.insert(0, str(APP))
sys.path.insert(0, str(ROOT / "analysis"))  # `from src.extract import ...` in label_reviews
sys.path.insert(0, str(ROOT / "analysis" / "eval"))  # `from run_eval import ...` in evaluation_report

try:  # local runs read .env; the deployed app reads st.secrets
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except Exception:
    pass

ISSUES = ["stability", "product_experience", "monetisation", "service_governance"]
LABELS = ISSUES + ["none"]

FIX_LIST = ROOT / "data" / "sample" / "fix_list.csv"
ROWS = ROOT / "data" / "sample" / "rows.csv"
GOLD = ROOT / "data" / "sample" / "gold_50.csv"
SPOTIFY = ROOT / "data" / "sample" / "spotify.csv"
CODEBOOK = ROOT / "codebook" / "codebook.md"

CODEBOOK_TEMPLATE = """## 1. Label space
- category: one of the types in §2, or "none"
- severity: integer 1–5
- confidence: 0.0–1.0
- evidence: a verbatim quote from the review

## 2. Categories — for each: definition + typical signs + one example
### stability
### product_experience
### monetisation
### service_governance
### none

## 3. Decision rules
- one review = one category
- several issues: label the one that would make the user leave
- the star rating does not decide the label
- a control moved behind the paid tier is monetisation

## 4. Severity ladder
5 app out / money lost · 4 use given up · 3 needs a detour · 2 works but annoys · 1 only looks wrong

## 5. Output contract — exactly one JSON object
{"category": "...", "severity": N, "confidence": 0.0–1.0, "evidence": "...", "is_new": null}
"""


# --- pure helpers ------------------------------------------------------------

TEMPLATE_CSV = """review_id,content,score
1,"The app crashes every time I open the player.",1
2,"I like the playlists, but the skip button is behind the paid tier.",3
3,"Great selection, and downloads work well.",5
"""


def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def gold_items() -> pd.DataFrame:
    gold = load_csv(GOLD)
    rows = load_csv(ROWS)
    return gold.merge(
        rows[["review_id", "category", "severity"]],
        on="review_id",
        suffixes=("_g", "_m"),
    )


def confusion() -> pd.DataFrame:
    m = gold_items()
    return (
        pd.crosstab(m["category_g"], m["category_m"])
        .reindex(index=LABELS, columns=LABELS, fill_value=0)
    )


def precision_map() -> dict[str, float | None]:
    m = gold_items()
    issue = m[m["category_g"].isin(ISSUES)]
    out = {}
    for c in ISSUES:
        predicted = int((issue["category_m"] == c).sum())
        tp = int(((m["category_g"] == c) & (m["category_m"] == c)).sum())
        out[c] = (tp / predicted) if predicted else None
    return out


def accuracy() -> tuple[int, int]:
    m = gold_items()
    issue = m[m["category_g"].isin(ISSUES)]
    return int((issue["category_g"] == issue["category_m"]).sum()), len(issue)


def rq2_rho() -> float:
    m = gold_items()

    def priorities(cat_col: str, sev_col: str) -> dict[str, float]:
        out = {}
        for c in ISSUES:
            sub = m[m[cat_col] == c]
            n = len(sub)
            share = n / len(m)
            mean = sub[sev_col].astype(int).mean() if n else 0.0
            out[c] = share * mean
        return out

    mp = priorities("category_m", "severity_m")
    gp = priorities("category_g", "severity_g")

    def rank(d: dict[str, float]) -> dict[str, int]:
        order = sorted(ISSUES, key=lambda c: d[c])
        return {c: i + 1 for i, c in enumerate(order)}

    rm, rg = rank(mp), rank(gp)
    n = len(ISSUES)
    d2 = sum((rm[c] - rg[c]) ** 2 for c in ISSUES)
    return 1.0 - 6.0 * d2 / (n * (n * n - 1))


def fix_list_all() -> pd.DataFrame:
    df = load_csv(FIX_LIST)
    return df[(df["window"] == "all") & (df["category"].isin(ISSUES))]


def fix_list_table() -> pd.DataFrame:
    prec = precision_map()
    rows = []
    for _, r in (
        fix_list_all()
        .sort_values("priority", key=lambda s: s.astype(float), ascending=False)
        .iterrows()
    ):
        p = prec.get(r["category"])
        rows.append(
            {
                "rank": int(r["rank"]),
                "category": r["category"],
                "share": f"{float(r['share']):.1%}",
                "mean severity": r["mean_severity"],
                "priority": r["priority"],
                "from latest": f"{float(r['share_from_latest']):.0%}" if r["share_from_latest"] else "—",
                "signal": r["signal"],
                "precision (gold)": f"{p:.2f}" if p is not None else "n/a",
            }
        )
    return pd.DataFrame(rows)


def distribution(labeled: pd.DataFrame) -> pd.DataFrame:
    labeled = labeled[labeled["category"] != "parse_error"]
    n = len(labeled)
    out = []
    for c in LABELS:
        sub = labeled[labeled["category"] == c]
        if not len(sub):
            continue
        sev = pd.to_numeric(sub["severity"], errors="coerce").mean()
        out.append(
            {
                "category": c,
                "share": f"{len(sub) / n:.1%}",
                "reviews": len(sub),
                "mean severity": f"{sev:.1f}" if not pd.isna(sev) else "—",
            }
        )
    return pd.DataFrame(out)


def render_sample_labels(df: pd.DataFrame, n: int = 3) -> None:
    with st.expander(f"Sample labels ({n})"):
        for _, s in df.head(n).iterrows():
            score = s.get("score", "")
            star = ""
            if not pd.isna(score) and str(score).strip():
                star = f"{int(float(score))}★ · "
            st.markdown(
                f"**{star}{s.get('category', '')} · severity {s.get('severity', '')}** · *{s.get('evidence', '')}*"
            )


def sample_gold(frame: pd.DataFrame, per_star: int, seed: int = 42) -> pd.DataFrame:
    if "score" not in frame.columns or "content" not in frame.columns:
        raise ValueError("the data needs a `score` and a `content` column")
    parts = []
    for s in sorted(frame["score"].astype(str).unique()):
        sub = frame[frame["score"].astype(str) == s]
        n = min(per_star, len(sub))
        parts.append(sub.sample(n, random_state=seed))
    if not parts:
        return pd.DataFrame()
    cols = [c for c in ["review_id", "score", "content"] if c in frame.columns]
    out = pd.concat(parts)[cols]
    out = out.assign(category=None, severity=None)
    return out.reset_index(drop=True)


CONTENT_ALIASES = ["content", "review", "text", "comment", "review_text", "body", "feedback"]
SCORE_ALIASES = ["score", "rating", "stars", "star"]
ID_ALIASES = ["review_id", "id"]


def _pick_col(frame: pd.DataFrame, aliases: list[str]) -> str | None:
    cols = {str(c).strip().lower(): str(c) for c in frame.columns}
    return next((cols[a] for a in aliases if a in cols), None)


def _read_upload(uploaded) -> pd.DataFrame:
    try:
        return pd.read_csv(uploaded, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except UnicodeDecodeError:
        uploaded.seek(0)
        return pd.read_csv(uploaded, dtype=str, keep_default_na=False, encoding="latin-1")


def prepare_upload(raw: pd.DataFrame, content_col: str) -> tuple[pd.DataFrame, list[str]]:
    notes = []
    out = pd.DataFrame()
    out["content"] = raw[content_col].astype(str)
    if content_col != "content":
        notes.append(f"used column '{content_col}' as the review text")

    score_col = _pick_col(raw, SCORE_ALIASES)
    if score_col is None:
        out["score"] = pd.Series([None] * len(raw), index=raw.index, dtype="object")
        notes.append("no star column found — labelling without it")
    else:
        s = pd.to_numeric(raw[score_col], errors="coerce")
        out["score"] = s.where(s.between(1, 5)).round().astype("Int64")
        if score_col != "score":
            notes.append(f"used column '{score_col}' as the star rating")
        n_bad = int(out["score"].isna().sum())
        if n_bad:
            notes.append(f"{n_bad} review(s) had no valid 1–5 star; labelled without it")

    id_col = _pick_col(raw, ID_ALIASES)
    if id_col is None:
        out["review_id"] = [f"r{i + 1}" for i in range(len(raw))]
        notes.append("no id column found — generated review ids")
    else:
        out["review_id"] = raw[id_col].astype(str)
        if id_col != "review_id":
            notes.append(f"used column '{id_col}' as the review id")

    return out, notes


def evaluate_gold(gold: pd.DataFrame, labeled: pd.DataFrame) -> dict:
    m = gold.merge(labeled[["review_id", "category"]], on="review_id", suffixes=("_g", "_m"))
    m = m[m["category_g"].notna() & (m["category_m"] != "parse_error")]
    issue = m[m["category_g"].isin(ISSUES)]
    n_ok = int((issue["category_g"] == issue["category_m"]).sum())
    n_issue = len(issue)
    rows = []
    for c in ISSUES:
        tp = int(((m["category_g"] == c) & (m["category_m"] == c)).sum())
        sup = int((m["category_g"] == c).sum())
        pred = int((issue["category_m"] == c).sum())
        p = tp / pred if pred else None
        r = tp / sup if sup else None
        f1 = (2 * p * r / (p + r)) if (p and r and (p + r)) else None
        rows.append(
            {
                "category": c,
                "n (gold)": sup,
                "precision": round(p, 2) if p is not None else None,
                "recall": round(r, 2) if r is not None else None,
                "F1": round(f1, 2) if f1 is not None else None,
            }
        )
    conf = pd.crosstab(m["category_g"], m["category_m"]).reindex(index=LABELS, columns=LABELS, fill_value=0)
    return {"accuracy": (n_ok, n_issue), "per_class": pd.DataFrame(rows), "confusion": conf}


def rank_from_labels(labeled: pd.DataFrame, precision: dict) -> pd.DataFrame:
    labeled = labeled[labeled["category"] != "parse_error"]
    n = len(labeled)
    rows = []
    for c in ISSUES:
        sub = labeled[labeled["category"] == c]
        share = len(sub) / n if n else 0.0
        sev = pd.to_numeric(sub["severity"], errors="coerce").mean()
        rows.append(
            {
                "category": c,
                "share": f"{share:.1%}",
                "mean severity": f"{sev:.1f}" if not pd.isna(sev) else "—",
                "priority": f"{share * sev:.3f}" if not pd.isna(sev) else "0.000",
            }
        )
    rows.sort(key=lambda r: float(r["priority"]), reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    for r in rows:
        p = precision.get(r["category"])
        r["precision"] = "—" if p is None or pd.isna(p) else f"{p:.2f}"
    return pd.DataFrame(rows)[["rank", "category", "share", "mean severity", "priority", "precision"]]


def secret_or_env(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name, "")
    except Exception:
        value = ""
    return (value or os.getenv(name, "") or default).strip()


def make_client(api_key: str):
    from openai import OpenAI

    base_url = secret_or_env("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    return OpenAI(api_key=api_key, base_url=base_url, timeout=90)


def label_reviews(frame: pd.DataFrame, codebook: str, client, model: str, on_progress=None):
    from src.extract import ExtractionError, Stats, TASK_LINE, extract_one

    system_prompt = f"{TASK_LINE}\n\n{codebook.strip()}"
    stats = Stats()
    rows = []
    total = len(frame)
    for done, (_, r) in enumerate(frame.iterrows(), start=1):
        base = {"review_id": str(r.get("review_id", "")), "score": r.get("score", ""), "content": r.get("content", "")}
        try:
            score = r["score"]
            score_val = None if pd.isna(score) else int(score)
            rec = extract_one(
                str(r["content"]),
                score_val,
                client=client,
                model=model,
                stats=stats,
                system_prompt=system_prompt,
            )
            base.update(
                {
                    "category": rec.category,
                    "severity": rec.severity,
                    "confidence": f"{rec.confidence:.2f}",
                    "evidence": rec.evidence,
                }
            )
        except ExtractionError as exc:
            base.update({"category": "parse_error", "severity": "", "confidence": "", "evidence": str(exc)})
        rows.append(base)
        if on_progress is not None:
            on_progress(done, total)
    return pd.DataFrame(rows)



# --- session state -------------------------------------------------------------


def evaluation_report(gold: pd.DataFrame, labeled: pd.DataFrame, n_corpus: int) -> str | None:
    """The report `analysis/eval/run_eval.py` writes, built from this session's labels.

    Same join, same checks, same metrics, same renderer — only the inputs differ.
    Returns None when there is nothing comparable yet.
    """
    from run_eval import build_report, compare, items_from_records

    hand = gold[gold["category"].notna() & gold["severity"].notna()]
    hand = hand[hand["category"].astype(str).str.strip() != ""]
    hand = hand[hand["severity"].astype(str).str.strip() != ""]
    if hand.empty:
        return None

    gold_rows = []
    for _, r in hand.iterrows():
        gold_rows.append(
            {
                "review_id": str(r["review_id"]),
                "score": str(r["score"]),
                "content": str(r["content"]),
                "category": str(r["category"]).strip(),
                "severity": str(int(float(r["severity"]))),
                "notes": "",
            }
        )

    model_rows = []
    for _, r in labeled.iterrows():
        category = str(r["category"]).strip()
        if category not in LABELS:
            continue
        model_rows.append(
            {
                "review_id": str(r["review_id"]),
                "score": str(r["score"]),
                "content": str(r["content"]),
                "category": category,
                "severity": str(int(float(r["severity"]))),
                "confidence": str(r["confidence"]),
                "evidence": str(r["evidence"]),
            }
        )

    try:
        items = items_from_records(gold_rows, model_rows)
    except (SystemExit, KeyError, ValueError):
        return None
    if not items:
        return None

    return build_report(
        compare(items),
        {
            "corpus": f"{n_corpus:,} uploaded reviews",
            "gold": f"{len(gold_rows)} hand-labelled by you",
            "codebook": "the codebook on this page",
        },
    )


def shipped_codebook() -> str:
    """The codebook the 1,000 labels were produced with: §1–§5 of codebook.md.

    The whole document also carries §0 (who reads this) and §6 (limitations), which
    the extraction prompt has always left out — so the default is the sliced text,
    not the file. Falls back to the skeleton if the file is missing.
    """
    try:
        from src.extract import TASK_LINE, load_system_prompt

        prompt = load_system_prompt(CODEBOOK)
        return prompt[len(TASK_LINE):].strip() if prompt.startswith(TASK_LINE) else prompt
    except Exception:
        return CODEBOOK_TEMPLATE


def init_state() -> None:
    st.session_state.setdefault("df", None)
    st.session_state.setdefault("labeled", None)
    st.session_state.setdefault("gold_sample", None)
    st.session_state.setdefault("eval_result", None)
    st.session_state.setdefault("codebook", shipped_codebook())


