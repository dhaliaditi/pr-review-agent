"""Streamlit UI: paste a PR URL or a diff, get a review. Free LLM only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve() / "src"))

import streamlit as st  # type: ignore

from pr_agent.config import Config
from pr_agent.github_client import fetch_pr_diff
from pr_agent.reviewer import review_diff, to_markdown

st.title("PR Review Agent")
st.caption("Free LLM only: Gemini free tier, Ollama local, or heuristic-only mode.")

pr_url = st.text_input("GitHub PR URL", placeholder="https://github.com/owner/repo/pull/123")
diff_text = st.text_area("Or paste a diff", height=180)
no_llm = st.checkbox("Heuristic-only (no LLM call)", value=False)

if st.button("Review"):
    cfg = Config.from_env()
    if no_llm:
        cfg.provider = "none"
    try:
        diff = diff_text or fetch_pr_diff(pr_url, cfg.github_token)
        result = review_diff(diff, cfg)
        st.markdown(to_markdown(result))
    except Exception as e:
        st.error(str(e))
