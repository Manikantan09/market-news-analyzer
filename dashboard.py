import json
from pathlib import Path

import streamlit as st

from analyzer.backtest import backtest, load_signals, summarize

st.title("Stock Market News Analyzer")
st.caption("Experimental output, not financial advice.")

files = sorted(Path("outputs").glob("market_analysis_*.json"), reverse=True)
if not files:
    st.info("No results yet. Run python main.py first.")
    st.stop()

chosen = st.selectbox("Run", files, format_func=lambda f: f.name)
for a in json.loads(chosen.read_text(encoding="utf-8"))["analyses"]:
    st.subheader(a["title"])
    st.write(f"**{a['market_direction']}** ({a['confidence']} confidence)")
    if a["trades"]:
        st.dataframe(a["trades"], hide_index=True)

st.header("Backtest")
if st.button("Run backtest"):
    results = backtest(load_signals())
    if results.empty:
        st.info("Nothing to score yet.")
    else:
        st.dataframe(summarize(results), hide_index=True)
        st.dataframe(results, hide_index=True)
