"""Example page: the committed 1,000-review Spotify result, read-only."""

from __future__ import annotations

import streamlit as st

from core import (
    ROWS,
    accuracy,
    confusion,
    distribution,
    fix_list_all,
    fix_list_table,
    load_csv,
    rq2_rho,
)

st.page_link("app/screens/home.py", label="Home")
st.title("A worked example: 1,000 Spotify reviews")
st.caption(
    "This is not your data. It is the committed run, kept as a reference for what the "
    "output looks like: the labels, the check against 50 hand-labelled reviews, and the ranking."
)

n_ok, n_issue = accuracy()
rho = rq2_rho()
c1, c2, c3 = st.columns(3)
c1.metric("Label agreement", f"{n_ok}/{n_issue} = {n_ok / n_issue:.0%}")
c2.metric("Ranking agreement", f"ρ {rho:.2f}")
c3.metric("Gold set", "50 reviews, 10 per star")

rows = load_csv(ROWS)

st.subheader("Label distribution")
st.dataframe(distribution(rows), width="stretch", hide_index=True)

st.subheader("Confusion matrix")
st.caption("Rows are the hand label, columns are the model's label.")
st.dataframe(confusion(), width="stretch")

st.subheader("Fix list")
st.caption(
    "Priority = share × severity. **precision (gold)** is measured on the 50 hand labels."
)
st.dataframe(fix_list_table(), width="stretch", hide_index=True)

for _, row in fix_list_all().iterrows():
    quotes = rows[rows["category"] == row["category"]].head(3)
    if len(quotes) == 0:
        continue
    with st.expander(f"{row['category']} — quotes behind the row"):
        for _, quote in quotes.iterrows():
            st.markdown(f"**{quote['score']}★** · *{quote['evidence']}*")
            st.text(quote["content"][:300])

st.divider()
if st.button("Analyse your own data →", type="primary"):
    st.switch_page("app/screens/analyse.py")
