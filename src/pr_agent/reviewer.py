"""Agent loop: heuristics first, LLM second, merged + ranked output."""
from __future__ import annotations

import json
import re

from .config import Config
from .llm import LLMClient
from .metrics import analyze_diff

PROMPT = """You are a senior code reviewer. Review this diff for cognitive debt,
readability, correctness and security. Return ONLY a JSON list, no other text.
Each item: {{"file": "...", "line": 0, "severity": "high|medium|low",
"category": "cognitive-debt|readability|correctness|security",
"message": "one sentence", "suggestion": "one sentence"}}.
Keep it to at most 8 findings. Skip style nits. Focus on what a human would
misunderstand, mis-verify or get wrong when changing this code later.

Diff:
{diff}
"""

SEV_RANK = {"high": 0, "medium": 1, "low": 2}


def _parse_llm(text: str) -> list[dict]:
    if not text:
        return []
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        return []
    try:
        items = json.loads(m.group(0))
    except json.JSONDecodeError:
        return []
    out = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict) or not it.get("message"):
            continue
        out.append({
            "file": str(it.get("file", "?")), "line": int(it.get("line") or 0),
            "severity": str(it.get("severity", "medium")).lower(),
            "category": str(it.get("category", "readability")),
            "message": str(it["message"]),
            "suggestion": str(it.get("suggestion", "")),
            "source": "llm",
        })
    return out


def review_diff(diff: str, cfg: Config) -> dict:
    heuristic, stats = analyze_diff(diff)
    llm_findings: list[dict] = []
    if cfg.provider != "none":
        try:
            raw = LLMClient(cfg).generate(PROMPT.format(diff=diff[: cfg.max_diff_chars]))
            llm_findings = _parse_llm(raw)
        except Exception as e:  # LLM is optional; heuristics still deliver a review
            llm_findings = [{"file": "?", "line": 0, "severity": "low",
                             "category": "readability",
                             "message": f"LLM review skipped: {e}",
                             "suggestion": "Check LLM_PROVIDER / API key, or run with --no-llm.",
                             "source": "llm"}]
    findings = sorted(heuristic + llm_findings, key=lambda f: SEV_RANK.get(f["severity"], 1))
    verdict = "Looks good" if not findings else (
        "Needs changes" if any(f["severity"] == "high" for f in findings) else "Needs minor fixes")
    return {"verdict": verdict, "stats": stats, "findings": findings,
            "provider": cfg.provider}


def to_markdown(result: dict) -> str:
    lines = [f"## PR Review: {result['verdict']}", "",
             f"Files changed: {result['stats']['files_changed']} | "
             f"Lines added: {result['stats']['lines_added']} | "
             f"Findings: {len(result['findings'])} | LLM: {result['provider']}", ""]
    if not result["findings"]:
        lines.append("No issues found. Nice, small and readable change.")
        return "\n".join(lines)
    for f in result["findings"]:
        lines.append(f"- **[{f['severity']}] {f['category']}** `{f['file']}:{f['line']}` "
                     f"({f['source']}) - {f['message']}")
        if f.get("suggestion"):
            lines.append(f"  - Suggestion: {f['suggestion']}")
    return "\n".join(lines)
