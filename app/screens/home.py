"""Landing page: the claim, a flat illustration, and the way in."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "extensions" / "skill" / "SKILL.md"
SAMPLE = ROOT / "data" / "sample" / "demo_10.csv"

left, right = st.columns([1.05, 1], gap="large")

with left:
    st.markdown(
        """
<div style="padding:1.4rem 0 .2rem">
  <span style="background:#EEF2FF;color:#4F46E5;border-radius:999px;padding:.28rem .85rem;
        font-size:.82rem;font-weight:700;letter-spacing:.04em">CSS 5120 · GROUP 7</span>
  <div style="font-size:2.85rem;font-weight:800;line-height:1.08;margin-top:1rem;color:#111827">
    Deciding what to fix<br>with evidence
  </div>
  <p style="font-size:1.08rem;color:#4B5563;margin-top:.9rem;max-width:30rem">
    Turn app-store reviews into a ranked, validated list of what to fix next —
    with the precision of every row on the page.
  </p>
</div>
""",
        unsafe_allow_html=True,
    )
    b1, b2 = st.columns(2)
    if b1.button("Analyse your data →", type="primary", width="stretch"):
        st.switch_page("screens/analyse.py")
    if b2.button("See a worked example", width="stretch"):
        st.switch_page("screens/example.py")

    st.write("")
    r1, r2, r3 = st.columns(3)
    if SAMPLE.exists():
        r1.download_button(
            "Sample CSV (10 reviews)",
            SAMPLE.read_text(encoding="utf-8"),
            "demo_10.csv",
            "text/csv",
            width="stretch",
        )
    if SKILL.exists():
        r2.download_button(
            "Download the Skill",
            SKILL.read_text(encoding="utf-8"),
            "SKILL.md",
            "text/markdown",
            width="stretch",
        )
    r3.link_button(
        "Source on GitHub",
        "https://github.com/oodwad/css5120-final",
        width="stretch",
    )

with right:
    st.markdown(
        """
<div style="position:relative;height:392px;border-radius:24px;overflow:hidden;
     background:linear-gradient(135deg,#EEF2FF 0%,#E0E7FF 55%,#F5F3FF 100%)">
  <div style="position:absolute;left:-70px;top:-90px;width:250px;height:250px;border-radius:50%;
       background:#C7D2FE;opacity:.45"></div>
  <div style="position:absolute;right:-70px;bottom:-90px;width:230px;height:230px;border-radius:50%;
       background:#DDD6FE;opacity:.5"></div>

  <div style="position:absolute;left:36px;top:36px;width:196px;height:320px;background:#FFFFFF;
       border-radius:26px;box-shadow:0 18px 40px rgba(49,46,129,.16);padding:14px;box-sizing:border-box">
    <div style="width:54px;height:5px;border-radius:3px;background:#E5E7EB;margin:0 auto 14px"></div>
    <div style="display:flex;gap:8px;margin-bottom:14px">
      <div style="width:24px;height:24px;border-radius:50%;background:#C7D2FE;flex:0 0 auto"></div>
      <div style="flex:1;padding-top:2px">
        <div style="height:6px;width:90%;background:#E5E7EB;border-radius:4px;margin-bottom:6px"></div>
        <div style="height:6px;width:60%;background:#EEF2FF;border-radius:4px"></div>
      </div>
    </div>
    <div style="display:flex;gap:8px;margin-bottom:14px">
      <div style="width:24px;height:24px;border-radius:50%;background:#A5B4FC;flex:0 0 auto"></div>
      <div style="flex:1;padding-top:2px">
        <div style="height:6px;width:80%;background:#E5E7EB;border-radius:4px;margin-bottom:6px"></div>
        <div style="height:6px;width:50%;background:#EEF2FF;border-radius:4px"></div>
      </div>
    </div>
    <div style="display:flex;gap:8px;margin-bottom:14px">
      <div style="width:24px;height:24px;border-radius:50%;background:#818CF8;flex:0 0 auto"></div>
      <div style="flex:1;padding-top:2px">
        <div style="height:6px;width:85%;background:#E5E7EB;border-radius:4px;margin-bottom:6px"></div>
        <div style="height:6px;width:55%;background:#EEF2FF;border-radius:4px"></div>
      </div>
    </div>
    <div style="display:flex;gap:8px;margin-bottom:14px">
      <div style="width:24px;height:24px;border-radius:50%;background:#6366F1;flex:0 0 auto"></div>
      <div style="flex:1;padding-top:2px">
        <div style="height:6px;width:75%;background:#E5E7EB;border-radius:4px;margin-bottom:6px"></div>
        <div style="height:6px;width:45%;background:#EEF2FF;border-radius:4px"></div>
      </div>
    </div>
  </div>

  <div style="position:absolute;right:28px;top:104px;width:228px;background:#FFFFFF;border-radius:18px;
       box-shadow:0 18px 40px rgba(49,46,129,.14);padding:16px;box-sizing:border-box">
    <div style="font-size:10px;font-weight:800;color:#4F46E5;letter-spacing:.12em;margin-bottom:12px">
      FIX LIST
    </div>
    <div style="height:7px;width:82%;background:#4F46E5;border-radius:4px;margin-bottom:7px"></div>
    <div style="height:7px;width:58%;background:#6366F1;border-radius:4px;margin-bottom:7px"></div>
    <div style="height:7px;width:38%;background:#A5B4FC;border-radius:4px;margin-bottom:7px"></div>
    <div style="height:7px;width:20%;background:#C7D2FE;border-radius:4px"></div>
  </div>

  <div style="position:absolute;right:96px;bottom:44px;width:54px;height:54px;border-radius:50%;
       background:#4F46E5;box-shadow:0 12px 26px rgba(79,70,229,.35);display:flex;
       align-items:center;justify-content:center;color:#FFFFFF;font-size:24px;font-weight:700">✓</div>
</div>
""",
        unsafe_allow_html=True,
    )

st.write("")

steps = [
    ("1", "Data", "A CSV of reviews, and the codebook that defines the labels."),
    ("2", "Label", "Every review becomes one record, with a verbatim quote as evidence."),
    ("3", "Validate", "You hand-label a sample; the labels are measured against it."),
    ("4", "Rank", "Share × severity, with the measured precision beside each row."),
]
for col, (num, head, body) in zip(st.columns(4), steps):
    col.markdown(
        f'<div style="border:1px solid #E5E7EB;border-radius:14px;padding:1rem">'
        f'<div style="background:#EEF2FF;color:#4F46E5;width:1.6rem;height:1.6rem;border-radius:8px;'
        f'display:flex;align-items:center;justify-content:center;font-weight:800;font-size:.85rem">'
        f'{num}</div>'
        f'<div style="font-weight:700;margin-top:.6rem;color:#111827">{head}</div>'
        f'<div style="color:#4B5563;font-size:.88rem;margin-top:.3rem;line-height:1.35">{body}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

st.write("")
