"""CLI: python -m pr_agent.cli --demo  |  --pr <url>  |  --diff <file.diff>"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import Config
from .github_client import fetch_pr_diff
from .reviewer import review_diff, to_markdown

SAMPLE = Path(__file__).resolve().parents[2] / "examples" / "sample.diff"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="PR Review Agent (free LLM)")
    p.add_argument("--pr", help="GitHub PR URL, e.g. https://github.com/owner/repo/pull/123")
    p.add_argument("--diff", help="Path to a .diff file")
    p.add_argument("--demo", action="store_true", help="Review the bundled sample diff")
    p.add_argument("--no-llm", action="store_true", help="Heuristic-only, no LLM call")
    p.add_argument("--provider", choices=["gemini", "ollama", "none"], help="Override LLM_PROVIDER")
    p.add_argument("--out", help="Write markdown review to this file")
    args = p.parse_args(argv)

    cfg = Config.from_env()
    if args.no_llm:
        cfg.provider = "none"
    elif args.provider:
        cfg.provider = args.provider
        if cfg.provider == "gemini" and not cfg.gemini_api_key:
            cfg.provider = "none"

    if args.demo:
        diff = SAMPLE.read_text()
    elif args.diff:
        diff = Path(args.diff).read_text()
    elif args.pr:
        try:
            diff = fetch_pr_diff(args.pr, cfg.github_token)
        except Exception as e:
            print(f"Could not fetch PR: {e}", file=sys.stderr)
            return 1
    else:
        p.print_help()
        return 2

    result = review_diff(diff, cfg)
    md = to_markdown(result)
    print(md)
    if args.out:
        Path(args.out).write_text(md)
        print(f"\nSaved to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
