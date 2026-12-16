import os
from pathlib import Path

import pandas as pd
import streamlit as st

from app import config  # noqa: F401  (loads .env)
from app.service import audit_site

AREAS = {"SEO": "Search engines", "AIO": "Google AI Overviews", "GEO": "AI answer engines"}

st.set_page_config(page_title="Search Visibility Agent", page_icon="🔎", layout="wide")
st.title("Search Visibility Agent")
st.caption("Find what stops your site from being found in search and in AI answers.")

with st.sidebar:
    st.header("Your website")
    url = st.text_input("Website address", placeholder="https://yoursite.com").strip()
    brand = st.text_input("Brand name").strip()
    max_pages = st.slider("Pages to check", 1, 50, 10)
    saved = Path("questions.txt")
    questions = st.text_area("Customer questions (one per line)",
                             saved.read_text(encoding="utf-8") if saved.exists() else "",
                             height=160)

valid = url.startswith(("http://", "https://"))
if not valid:
    st.info("Enter a full website address in the sidebar, starting with https://")

audit_tab, ai_tab = st.tabs(["Site audit (no API key)", "AI report (uses paid API)"])

with audit_tab:
    if st.button("Run site audit", type="primary", disabled=not valid):
        with st.spinner("Checking pages..."):
            st.session_state.audit = (url, audit_site(url, max_pages, limit=None))

    if "audit" in st.session_state:
        checked_url, result = st.session_state.audit
        st.subheader(f"Results for {checked_url}")
        if result["pages_checked"] == 0:
            st.warning("No pages could be read. Check the address and your robots.txt.")
        df = pd.DataFrame(result["issues"], columns=["area", "issue", "url", "evidence"])
        cols = st.columns(4)
        cols[0].metric("Pages checked", result["pages_checked"])
        for col, (area, label) in zip(cols[1:], AREAS.items()):
            col.metric(f"{area} issues", int((df.area == area).sum()), help=label)
        chosen = st.multiselect("Show areas", list(AREAS), default=list(AREAS))
        st.dataframe(df[df.area.isin(chosen)], use_container_width=True, hide_index=True)
        st.download_button("Download CSV", df.to_csv(index=False), "audit.csv", "text/csv")

with ai_tab:
    st.write("The agent audits your site, tests AI answers for your brand "
             "and writes a prioritised fix list. This can take a few minutes.")
    has_key = os.getenv("ANTHROPIC_API_KEY", "") not in ("", "your-key-here")
    if not has_key:
        st.warning("Add ANTHROPIC_API_KEY to your .env file, then restart the app.")

    if st.button("Create AI report", type="primary",
                 disabled=not (valid and brand and has_key)):
        saved.write_text(questions, encoding="utf-8")
        try:
            from app.agent import run_agent
            with st.spinner("The agent is working..."):
                st.session_state.report = run_agent(url, brand)
        except Exception as e:
            st.error(f"The report failed: {e}")

    if "report" in st.session_state:
        st.markdown(st.session_state.report)
        st.download_button("Download report", st.session_state.report, "report.md")
