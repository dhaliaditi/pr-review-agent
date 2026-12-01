"""Fetch a PR diff from GitHub. Public PRs work without a token."""
from __future__ import annotations

import re

import requests

_PR_RE = re.compile(r"github\.com/([^/]+)/([^/]+)/pull/(\d+)")


def parse_pr_url(url: str) -> tuple[str, str, int]:
    m = _PR_RE.search(url or "")
    if not m:
        raise ValueError("Expected a URL like https://github.com/owner/repo/pull/123")
    owner, repo, num = m.group(1), m.group(2), int(m.group(3))
    return owner, repo, num


def fetch_pr_diff(pr_url: str, token: str = "") -> str:
    owner, repo, num = parse_pr_url(pr_url)
    headers = {"Accept": "application/vnd.github.diff"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = requests.get(
        f"https://api.github.com/repos/{owner}/{repo}/pulls/{num}",
        headers=headers,
        timeout=30,
    )
    r.raise_for_status()
    return r.text
