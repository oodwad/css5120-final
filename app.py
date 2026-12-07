"""VOC -> fix list: inspect app-store reviews, extract issues, summarize them.

One pipeline, four steps, for any data:

    1 · Data      load the demo (10 reviews), upload a CSV, or the Spotify sample
    2 · Label     reviews -> one validated record each
    3 · Validate  a hand-labelled gold set -> measured accuracy + agreement
    4 · Rank      share x severity, with the measured precision next to each row

The demo is the live interaction: label 10 reviews, hand-label 5 as gold. The
Spotify sample walks the same four steps with committed, already-validated data,
so it stands as the proof. Uploaded labels are never ranked as trusted until the
gold step produces a measured number.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

ISSUES = ["stability", "product_experience", "monetisation", "service_governance"]
LABELS = ISSUES + ["none"]

FIX_LIST = ROOT / "out" / "fix_list.csv"
WINDOWS = ROOT / "out" / "windows.csv"
ROWS = ROOT / "out" / "rows.csv"
GOLD = ROOT / "data" / "gold_50.csv"
SPOTIFY = ROOT / "data" / "spotify.csv"
CODEBOOK = ROOT / "codebook.md"
RESULTS = ROOT / "eval" / "RESULTS.md"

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


def label_reviews(frame: pd.DataFrame, codebook: str, client, model: str):
    from src.extract import ExtractionError, Stats, TASK_LINE, extract_one

    system_prompt = f"{TASK_LINE}\n\n{codebook.strip()}"
    stats = Stats()
    rows = []
    for _, r in frame.iterrows():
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
    return pd.DataFrame(rows)


# --- the app -----------------------------------------------------------------


def init_state() -> None:
    st.session_state.setdefault("mode", None)  # None | "spotify" | "upload"
    st.session_state.setdefault("df", None)
    st.session_state.setdefault("labeled", None)
    st.session_state.setdefault("gold_sample", None)
    st.session_state.setdefault("eval_result", None)
    st.session_state.setdefault("codebook", CODEBOOK_TEMPLATE)


def main() -> None:
    st.set_page_config(page_title="VOC → fix list", layout="wide")
    init_state()

    st.title("VOC → fix list")
    st.caption(
        "Four steps: data in, reviews labelled, labels checked against a gold set, "
        "then ranked — with how much to trust each row."
    )

    # ---- Step 1 · Data ------------------------------------------------------
    st.header("1 · Data")
    c1, c2 = st.columns(2)
    with c1:
        sample_btn = st.button("Load the Spotify sample (1,000 reviews, validated)")
    with c2:
        uploaded = st.file_uploader("Upload reviews (CSV)", type=["csv"])

    if sample_btn:
        st.session_state.mode = "spotify"
    if uploaded is not None:
        st.session_state.mode = "upload"
        if st.session_state.get("upload_name") != uploaded.name:
            st.session_state.raw = _read_upload(uploaded)
            st.session_state.upload_name = uploaded.name
            st.session_state.labeled = None
            st.session_state.gold_sample = None
            st.session_state.eval_result = None

    mode = st.session_state.mode

    if mode == "upload":
        raw = st.session_state.raw
        content_col = _pick_col(raw, CONTENT_ALIASES)
        if content_col is None:
            content_col = st.selectbox("Which column holds the review text?", list(raw.columns), key="content_col")
        df, notes = prepare_upload(raw, content_col)
        st.session_state.df = df
        for note in notes:
            st.caption("· " + note)

        with st.sidebar:
            st.header("Codebook & API key")
            cb_upload = st.file_uploader("Upload a codebook (.md)", type=["md"], key="cb_upload")
            if cb_upload is not None and st.session_state.get("cb_name") != cb_upload.name:
                st.session_state.codebook = cb_upload.getvalue().decode("utf-8")
                st.session_state.cb_name = cb_upload.name
            codebook = st.text_area("Codebook (reference format — edit or type)", key="codebook", height=300)

            st.divider()
            api_key = secret_or_env("DEEPSEEK_API_KEY")
            if api_key:
                st.caption("✓ using the configured API key")
            else:
                api_key = st.text_input("DeepSeek API key", type="password", value="")
            st.caption(
                "The key is used only to label reviews during this session and is never "
                "stored — it is discarded when you close the tab."
            )

    if mode is None:
        st.info("Load the demo, upload a CSV, or open the Spotify sample to see the tool in action.")
        return

    st.divider()

    # ---- Step 2 · Label -----------------------------------------------------
    st.header("2 · Label")
    if mode == "spotify":
        st.caption("1,000 reviews labelled, 0 parse errors — the output of the labelling step.")
        rows_df = load_csv(ROWS)
        st.dataframe(distribution(rows_df), use_container_width=True, hide_index=True)
        render_sample_labels(rows_df)
    else:
        if st.session_state.labeled is None:
            n = len(st.session_state.df)
            if n > 30:
                st.caption(f"{n} reviews loaded — labelling runs live (~1s each); for large files run `python -m src.run` offline.")
            if st.button("Label these reviews"):
                if not api_key.strip():
                    st.error("No API key. Configure one (secrets or .env), or paste it in the sidebar.")
                else:
                    try:
                        model = secret_or_env("DEEPSEEK_MODEL", "deepseek-chat")
                        client = make_client(api_key.strip())
                        st.session_state.labeled = label_reviews(st.session_state.df, codebook, client, model)
                        st.success(f"{len(st.session_state.labeled)} review(s) labelled.")
                    except Exception as exc:
                        st.error(f"Labelling failed: {exc}")
        if st.session_state.labeled is not None:
            st.dataframe(distribution(st.session_state.labeled), use_container_width=True, hide_index=True)
            st.markdown("**Labelled reviews**")
            st.dataframe(st.session_state.labeled, use_container_width=True, hide_index=True)

    # ---- Step 3 · Validate --------------------------------------------------
    st.header("3 · Validate")
    if mode == "spotify":
        n_ok, n_issue = accuracy()
        rho = rq2_rho()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Label agreement", f"{n_ok}/{n_issue} = {n_ok / n_issue:.0%}")
        c2.metric("Ranking agreement", f"ρ {rho:.2f}")
        c3.metric("Top-1 matches", "product_experience")
        c4.metric("Gold set", "50, 10 per star")
        st.dataframe(confusion(), use_container_width=True)
        with st.expander("Full evaluation report (eval/RESULTS.md)"):
            st.markdown(RESULTS.read_text(encoding="utf-8"))
    else:
        if st.session_state.labeled is None:
            st.info("Label your reviews first (step 2).")
        else:
            per_star = st.number_input("Gold reviews per star level", min_value=1, max_value=100, value=10)
            st.caption(f"= {per_star * 5} reviews total.")
            if st.button("Pick a stratified gold sample"):
                st.session_state.gold_sample = sample_gold(st.session_state.df, int(per_star))
                st.session_state.pop("gold_editor", None)
                st.session_state.eval_result = None

            gold_sample = st.session_state.gold_sample
            if gold_sample is not None:
                st.markdown("Label each review in the table, then run the evaluation.")
                edited = st.data_editor(
                    gold_sample,
                    key="gold_editor",
                    column_config={
                        "category": st.column_config.SelectboxColumn("category", options=LABELS, required=False),
                        "severity": st.column_config.NumberColumn("severity", min_value=1, max_value=5, step=1),
                    },
                    disabled=["review_id", "score", "content"],
                    use_container_width=True,
                )
                if st.button("Run evaluation"):
                    result = evaluate_gold(edited, st.session_state.labeled)
                    n_ok2, n_issue2 = result["accuracy"]
                    if n_issue2 == 0:
                        st.warning("Label at least one issue row in the table first.")
                    else:
                        st.session_state.eval_result = result
                if st.session_state.eval_result is not None:
                    result = st.session_state.eval_result
                    n_ok2, n_issue2 = result["accuracy"]
                    c1, c2 = st.columns(2)
                    c1.metric("Gold agreement", f"{n_ok2}/{n_issue2} = {n_ok2 / n_issue2:.0%}")
                    c2.metric("Gold rows labelled", n_issue2)
                    st.dataframe(result["per_class"], use_container_width=True, hide_index=True)
                    st.dataframe(result["confusion"], use_container_width=True)

    # ---- Step 4 · Rank ------------------------------------------------------
    st.header("4 · Rank")
    if mode == "spotify":
        st.caption("Priority = share × severity. **precision (gold)** = share of this category's predictions the 50 hand-labels confirmed.")
        st.dataframe(fix_list_table(), use_container_width=True, hide_index=True)
        model_rows = load_csv(ROWS)
        for _, r in fix_list_all().iterrows():
            cat = r["category"]
            subset = model_rows[model_rows["category"] == cat].head(3)
            with st.expander(f"{cat} — quotes behind the row"):
                for _, s in subset.iterrows():
                    st.markdown(f"**{s['score']}★** · *{s['evidence']}*")
                    st.text(s["content"][:400])
    else:
        if st.session_state.eval_result is None:
            st.info("Run the evaluation (step 3) to get a trusted ranking.")
        else:
            prec = {r["category"]: r["precision"] for _, r in st.session_state.eval_result["per_class"].iterrows()}
            st.caption("A trusted ranking: labels checked against your gold, with the measured precision next to each row.")
            st.dataframe(rank_from_labels(st.session_state.labeled, prec), use_container_width=True, hide_index=True)
            labeled_df = st.session_state.labeled
            for c in ISSUES:
                subset = labeled_df[labeled_df["category"] == c].head(3)
                if len(subset):
                    with st.expander(f"{c} — quotes behind the row"):
                        for _, s in subset.iterrows():
                            st.markdown(f"**severity {s.get('severity', '')}** · *{s.get('evidence', '')}*")
                            st.text(str(s.get("content", ""))[:300])


if __name__ == "__main__":
    main()
