# Repository Agent Instructions

## Python Environment

- **Always use `.venv/bin/python`** (never bare `python3` or system Python) for running scripts, tests, plotting, or `sepsis_warning` CLI commands in this repository. Non-interactive shell sessions do not auto-activate `.venv`.
- Example: `MPLBACKEND=Agg .venv/bin/python -m unittest discover -s tests -v`

## Full Project Rules & Guardrails

This repository's full agent guide—covering standard docs, non-standard tooling, definition of done, data/modeling conventions, and guardrails—lives in [Agent.md](Agent.md). Read [Agent.md](Agent.md) in full before making changes.
