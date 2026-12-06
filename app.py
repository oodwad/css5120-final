"""Streamlit Community Cloud entry point.

The deployment is pointed at this file at the repo root, so it stays here and
only wires up the pages that live in `app/`. Running it locally works the same
way: `streamlit run app.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

APP = Path(__file__).resolve().parent / "app"
sys.path.insert(0, str(APP))

st.set_page_config(page_title="Deciding What to Fix with Evidence", layout="wide")

from core import init_state  # noqa: E402
from ui import install_css  # noqa: E402

install_css()
init_state()

st.navigation(
    [
        st.Page("app/screens/home.py", title="Home", default=True),
        st.Page("app/screens/analyse.py", title="Analyse"),
        st.Page("app/screens/example.py", title="Example"),
    ],
    position="hidden",
).run()
