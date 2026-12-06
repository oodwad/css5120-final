"""Analyse page: upload reviews, label them, validate against a gold set, rank."""

from __future__ import annotations

import streamlit as st

from core import (
    CODEBOOK_TEMPLATE,
    CONTENT_ALIASES,
    ISSUES,
    LABELS,
    _pick_col,
    _read_upload,
    distribution,
    evaluate_gold,
    evaluation_report,
    label_reviews,
    make_client,
    prepare_upload,
    rank_from_labels,
    sample_gold,
    secret_or_env,
)

from ui import next_hint, step_header, stepper

MAX_REVIEWS = 200

api_key = secret_or_env("DEEPSEEK_API_KEY")

# Bumping this number gives the uploaders brand-new keys, which is the only way
# to empty a file_uploader: deleting its key leaves the file in the browser.
epoch = st.session_state.get("uploader_epoch", 0)


def _load_uploaded_codebook() -> None:
    """Runs before the page is rebuilt, so it may replace the text the box shows."""
    uploaded_md = st.session_state.get(f"cb_upload_{epoch}")
    if uploaded_md is not None:
        st.session_state["codebook"] = uploaded_md.getvalue().decode("utf-8")

st.page_link("app/screens/home.py", label="← Home")

st.title("Analyse your data")

if st.session_state.eval_result is not None:
    current = 4
elif st.session_state.labeled is not None:
    current = 3
elif st.session_state.get("raw") is not None:
    current = 2
else:
    current = 1
stepper(current)

# ---- 1 · Data -----------------------------------------------------------
step_header(1, "Data")

col_data, col_codebook = st.columns(2, gap="large")

with col_data:
    uploaded = st.file_uploader("Reviews (CSV)", type=["csv"], key=f"reviews_csv_{epoch}")
    st.caption("One review per row. A text column is required; a star rating is optional.")

with col_codebook:
    st.caption("The rules behind every label — the shipped codebook is loaded below. Edit it, or load your own file after it.")
    codebook = st.text_area("Codebook", key="codebook", height=260)
    st.file_uploader(
        "Load your own codebook (.md) — optional",
        type=["md"],
        key=f"cb_upload_{epoch}",
        on_change=_load_uploaded_codebook,
    )

if uploaded is not None and st.session_state.get("upload_name") != uploaded.name:
    st.session_state.raw = _read_upload(uploaded)
    st.session_state.upload_name = uploaded.name
    st.session_state.labeled = None
    st.session_state.gold_sample = None
    st.session_state.eval_result = None
    st.session_state.pop("gold_editor", None)

raw = st.session_state.get("raw")
if raw is None:
    st.stop()

content_col = _pick_col(raw, CONTENT_ALIASES)
if content_col is None:
    content_col = st.selectbox("Which column holds the review text?", list(raw.columns), key="content_col")
df, notes = prepare_upload(raw, content_col)
st.session_state.df = df

if len(df) > MAX_REVIEWS:
    st.error(
        f"This demo labels up to {MAX_REVIEWS} reviews per upload — "
        f"this file has {len(df)}. Use `python -m src.run` for a full corpus."
    )
    st.stop()

st.success(f"{len(df)} reviews ready — text column: “{content_col}”")
for note in notes:
    st.caption("· " + note)
with st.expander("Preview (first 5 rows)", expanded=True):
    st.dataframe(df.head(5), width="stretch", hide_index=True)

next_hint("Next: label the reviews.")

# ---- 2 · Label ----------------------------------------------------------
step_header(2, "Label")

if st.session_state.labeled is None:
    if not api_key:
        st.error("No API key is configured for this demo.")
    elif st.button("Label these reviews", type="primary"):
        bar = st.progress(0.0, text="Labelling…")
        try:
            model = secret_or_env("DEEPSEEK_MODEL", "deepseek-chat")
            client = make_client(api_key)
            st.session_state.labeled = label_reviews(
                st.session_state.df,
                codebook,
                client,
                model,
                on_progress=lambda done, total: bar.progress(
                    done / total, text=f"Labelling review {done} of {total}"
                ),
            )
            bar.empty()
            st.success(f"{len(st.session_state.labeled)} review(s) labelled.")
        except Exception as exc:
            bar.empty()
            st.error(f"Labelling failed: {exc}")
else:
    st.dataframe(distribution(st.session_state.labeled), width="stretch", hide_index=True)
    st.dataframe(st.session_state.labeled, width="stretch", hide_index=True)
    st.download_button(
        "Download the labelled reviews (CSV)",
        st.session_state.labeled.to_csv(index=False),
        "labelled_reviews.csv",
        "text/csv",
    )
    next_hint("Next: hand-label a sample.")

# ---- 3 · Validate -------------------------------------------------------
step_header(3, "Validate")

if st.session_state.labeled is None:
    st.info("Label your reviews first.")
else:
    per_star = st.number_input("Gold reviews per star level", min_value=1, max_value=100, value=10)
    if st.button("Pick a stratified gold sample"):
        st.session_state.gold_sample = sample_gold(st.session_state.df, int(per_star))
        st.session_state.pop("gold_editor", None)
        st.session_state.eval_result = None

    gold_sample = st.session_state.gold_sample
    if gold_sample is not None:
        edited = st.data_editor(
            gold_sample,
            key="gold_editor",
            column_config={
                "category": st.column_config.SelectboxColumn("category", options=LABELS, required=False),
                "severity": st.column_config.NumberColumn("severity", min_value=1, max_value=5, step=1),
            },
            disabled=["review_id", "score", "content"],
            width="stretch",
        )
        if st.button("Run evaluation", type="primary"):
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
            st.dataframe(result["per_class"], width="stretch", hide_index=True)
            st.dataframe(result["confusion"], width="stretch")
            report_md = evaluation_report(edited, st.session_state.labeled, len(st.session_state.df))
            if report_md:
                st.download_button(
                    "Download the evaluation (Markdown)",
                    report_md,
                    "evalresults.md",
                    "text/markdown",
                )
            next_hint("Next: the ranking.")

# ---- 4 · Rank -----------------------------------------------------------
step_header(4, "Rank")

if st.session_state.eval_result is None:
    st.info("Run the evaluation first.")
else:
    prec = {
        r["category"]: r["precision"]
        for _, r in st.session_state.eval_result["per_class"].iterrows()
    }
    ranking = rank_from_labels(st.session_state.labeled, prec)
    st.dataframe(ranking, width="stretch", hide_index=True)
    st.download_button(
        "Download the fix list (CSV)",
        ranking.to_csv(index=False),
        "fix_list.csv",
        "text/csv",
    )
    labeled_df = st.session_state.labeled
    for c in ISSUES:
        subset = labeled_df[labeled_df["category"] == c].head(3)
        if len(subset):
            with st.expander(f"{c} — quotes behind the row"):
                for _, s in subset.iterrows():
                    st.markdown(f"**severity {s.get('severity', '')}** · *{s.get('evidence', '')}*")
                    st.text(str(s.get("content", ""))[:300])

# ---- the reset button, pinned to the corner (styled in app.py) ----------


def _reset() -> None:
    """Runs before the page is rebuilt, so it may touch widget-backed keys."""
    st.session_state["uploader_epoch"] = st.session_state.get("uploader_epoch", 0) + 1
    st.session_state["codebook"] = CODEBOOK_TEMPLATE
    for key in (
        "raw",
        "df",
        "upload_name",
        "labeled",
        "gold_sample",
        "eval_result",
        "gold_editor",
        "cb_name",
    ):
        st.session_state.pop(key, None)


if st.session_state.get("raw") is not None:
    with st.container(key="reset_fab"):
        st.button("Start over", icon=":material/restart_alt:", on_click=_reset)
