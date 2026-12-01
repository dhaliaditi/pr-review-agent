"""Heuristic checks that need no LLM. These catch cognitive-debt signals.

Categories mirror Aditi's cognitive-debt work: hard to understand, hard to
verify, easy to misread. Each finding is a dict with file, line, severity,
category, message and suggestion.
"""
from __future__ import annotations

import re


def _parse_files(diff: str) -> list[dict]:
    files, cur = [], None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            cur = {"path": line[6:], "added": [], "line_no": 0}
            files.append(cur)
        elif cur is not None and line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            cur["line_no"] = int(m.group(1)) - 1 if m else 0
        elif cur is not None and line.startswith("+") and not line.startswith("+++"):
            cur["line_no"] += 1
            cur["added"].append((cur["line_no"], line[1:]))
        elif cur is not None and not line.startswith("-"):
            cur["line_no"] += 1
    return files


def analyze_diff(diff: str) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    files = _parse_files(diff)
    added = sum(len(f["added"]) for f in files)
    for f in files:
        for line_no, code in f["added"]:
            stripped = code.strip()
            if len(code) > 120:
                findings.append(_mk(f, line_no, "medium", "readability",
                    "Very long line (>120 chars). Hard to scan.",
                    "Split it or extract a helper."))
            if re.search(r"\bTODO\b|\bFIXME\b|\bXXX\b", code):
                findings.append(_mk(f, line_no, "low", "cognitive-debt",
                    "TODO / FIXME left in new code.",
                    "Resolve it or file an issue and link it."))
            if re.match(r"\s*(if|elif|for|while|with|try|except)\b.*:\s*$", code) and code.startswith(" " * 12):
                findings.append(_mk(f, line_no, "medium", "cognitive-debt",
                    "Deep nesting (3+ levels). Hard to hold in working memory.",
                    "Extract the inner block into a named function."))
            if re.search(r"except\s*:\s*$|except\s+Exception\s*:\s*$", code):
                findings.append(_mk(f, line_no, "high", "correctness",
                    "Bare / broad except hides real errors.",
                    "Catch a specific exception and log it."))
            if re.search(r"password\s*=\s*['\"][^'\"]+['\"]|api[_-]?key\s*=\s*['\"][^'\"]+['\"]", code, re.I):
                findings.append(_mk(f, line_no, "high", "security",
                    "Possible hard-coded secret.",
                    "Move it to an env var / secret store."))
            m = re.match(r"\s*def\s+\w+\(([^)]*)\)", code)
            if m and len([p for p in m.group(1).split(",") if p.strip()]) > 5:
                findings.append(_mk(f, line_no, "medium", "cognitive-debt",
                    "Function takes >5 parameters. Hard to call correctly.",
                    "Group related params into a dataclass / config object."))
        # Long function: >50 added lines between defs in one file.
        defs = [ln for ln, c in f["added"] if re.match(r"\s*def\s+\w+", c)]
        if defs and len(f["added"]) > 80:
            findings.append(_mk(f, defs[0], "medium", "cognitive-debt",
                f"Large change in one file ({len(f['added'])} added lines).",
                "Split the PR or the function into smaller, reviewable parts."))
    stats = {"files_changed": len(files), "lines_added": added,
             "findings": len(findings)}
    return findings, stats


def _mk(f: dict, line_no: int, severity: str, category: str, msg: str, fix: str) -> dict:
    return {"file": f["path"], "line": line_no, "severity": severity,
            "category": category, "message": msg, "suggestion": fix,
            "source": "heuristic"}
