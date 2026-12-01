# PR Review Agent

A small agent that reviews a GitHub PR for **cognitive debt, readability, correctness and security**, and returns a ranked Markdown review.

No paid LLM needed. It works in three modes:

| Mode | Cost | Setup |
| --- | --- | --- |
| `gemini` (default) | Free | Free key from Google AI Studio |
| `ollama` | Free, local | `ollama pull qwen2.5-coder:7b` |
| `none` | Free, no LLM | Nothing, heuristic checks only |

The agent loop is simple and honest: static heuristics run first, so you always get a review even if the LLM fails. The LLM then adds up to 8 findings, merged and ranked by severity.

## Quick start

```bash
git clone https://github.com/dhaliaditi/pr-review-agent.git
cd pr-review-agent
pip install -r requirements.txt
cp .env.example .env   # add GEMINI_API_KEY, or leave empty for --no-llm
```

Demo, no key needed:

```bash
PYTHONPATH=src python -m pr_agent.cli --demo --no-llm
```

Review a real PR:

```bash
PYTHONPATH=src python -m pr_agent.cli --pr https://github.com/owner/repo/pull/123
PYTHONPATH=src python -m pr_agent.cli --pr https://github.com/owner/repo/pull/123 --out review.md
```

Review a local diff, or use Ollama:

```bash
PYTHONPATH=src python -m pr_agent.cli --diff changes.diff
LLM_PROVIDER=ollama PYTHONPATH=src python -m pr_agent.cli --demo
```

Streamlit UI (optional):

```bash
pip install streamlit
streamlit run app.py
```

## Example output

```
## PR Review: Needs changes

Files changed: 1 | Lines added: 13 | Findings: 7 | LLM: none

- [high] security `auth.py:1` - Possible hard-coded secret.
  - Suggestion: Move it to an env var / secret store.
- [high] correctness `auth.py:11` - Bare / broad except hides real errors.
  - Suggestion: Catch a specific exception and log it.
- [medium] cognitive-debt `auth.py:3` - Function takes >5 parameters.
  - Suggestion: Group related params into a dataclass / config object.
```

## How it works

- `src/pr_agent/github_client.py` - fetches a PR diff via the GitHub API. Public PRs need no token.
- `src/pr_agent/metrics.py` - heuristic checks: long lines, deep nesting, long functions, >5 params, bare except, hard-coded secrets, TODOs.
- `src/pr_agent/llm.py` - free LLM client. Gemini via REST, Ollama via local HTTP. No paid SDK.
- `src/pr_agent/reviewer.py` - merges heuristic + LLM findings, ranks by severity, renders Markdown.
- `src/pr_agent/cli.py` - CLI. `app.py` is the Streamlit front end.

## Tests

```bash
PYTHONPATH=src python -m pytest tests -q
```

## Why this project

It is a small, focused version of my PhD work on cognitive debt in AI-generated code: code that is hard to understand, hard to verify, or easy to get wrong later. The agent flags exactly that, instead of style nits.

## Push to GitHub

```bash
git init
git add .
git commit -m "PR Review Agent: free-LLM code review for cognitive debt"
gh repo create pr-review-agent --public --source=. --push
```
