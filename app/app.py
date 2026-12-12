"""Entry point: a landing page, the analysis page, and the worked example."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Deciding What to Fix with Evidence", layout="wide")

st.markdown(
    """
<style>
.st-key-reset_fab {
  position: fixed; bottom: 1.4rem; right: 1.4rem; z-index: 1000;
  width: auto !important; height: auto !important;
  background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 999px;
  padding: .2rem .45rem; box-shadow: 0 10px 30px rgba(17,24,39,.16);
}
.st-key-reset_fab button { border-radius: 999px !important; font-weight: 600; }
</style>
""",
    unsafe_allow_html=True,
)

from core import init_state  # noqa: E402

init_state()

nav = st.navigation(
    [
        st.Page("screens/home.py", title="Home", default=True),
        st.Page("screens/analyse.py", title="Analyse"),
        st.Page("screens/example.py", title="Example"),
    ],
    position="hidden",
)
nav.run()
