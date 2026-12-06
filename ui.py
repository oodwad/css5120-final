"""Shared pieces: the four-step strip, step headers, and the next-step callout."""

from __future__ import annotations

import streamlit as st

STEPS = ["Data", "Label", "Validate", "Rank"]

BLUE = "#4F46E5"
BLUE_SOFT = "#EEF2FF"
BLUE_DONE = "#E0E7FF"
BLUE_DONE_TEXT = "#3730A3"
IDLE_BG = "#F3F4F6"
IDLE_TEXT = "#6B7280"
DARK = "#111827"


def install_css() -> None:
    """The only global style: the reset button, pinned to the bottom corner."""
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


def stepper(current: int) -> None:
    """Four pills: done is pale indigo with a tick, the current step is solid indigo, the rest grey."""
    for col, (i, name) in zip(st.columns(len(STEPS)), enumerate(STEPS, start=1)):
        if i < current:
            bg, fg, mark = BLUE_DONE, BLUE_DONE_TEXT, "✓"
        elif i == current:
            bg, fg, mark = BLUE, "#FFFFFF", str(i)
        else:
            bg, fg, mark = IDLE_BG, IDLE_TEXT, str(i)
        col.markdown(
            f'<div style="background:{bg};color:{fg};border-radius:10px;padding:.55rem .4rem;'
            f'text-align:center;font-weight:700;font-size:.92rem">{mark} · {name}</div>',
            unsafe_allow_html=True,
        )


def step_header(number: int, title: str, hint: str = "") -> None:
    """A numbered badge, then the title."""
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:.6rem;margin:1.5rem 0 .2rem">'
        f'<span style="background:{BLUE};color:#fff;border-radius:9px;padding:.18rem .6rem;'
        f'font-weight:700;font-size:1rem">{number}</span>'
        f'<span style="font-size:1.4rem;font-weight:700;color:{DARK}">{title}</span></div>',
        unsafe_allow_html=True,
    )
    if hint:
        st.caption(hint)


def next_hint(text: str) -> None:
    """A callout that says what to do next."""
    st.markdown(
        f'<div style="background:{BLUE_SOFT};border-left:4px solid {BLUE};border-radius:8px;'
        f'padding:.7rem .9rem;margin:.9rem 0;color:{BLUE_DONE_TEXT};font-weight:600">→ {text}</div>',
        unsafe_allow_html=True,
    )
