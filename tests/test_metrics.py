import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pr_agent.metrics import analyze_diff
from pr_agent.reviewer import review_diff, to_markdown
from pr_agent.config import Config


def test_sample_diff_flags_secret_and_bare_except():
    diff = (Path(__file__).resolve().parents[1] / "examples" / "sample.diff").read_text()
    findings, stats = analyze_diff(diff)
    cats = {(f["category"], f["severity"]) for f in findings}
    assert ("security", "high") in cats
    assert ("correctness", "high") in cats
    assert stats["files_changed"] == 1


def test_review_no_llm_renders_markdown():
    diff = (Path(__file__).resolve().parents[1] / "examples" / "sample.diff").read_text()
    result = review_diff(diff, Config(provider="none"))
    assert result["verdict"] in ("Needs changes", "Needs minor fixes")
    assert "PR Review" in to_markdown(result)
