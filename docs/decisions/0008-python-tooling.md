# ADR-0008: Python tooling: uv, src layout, ruff, pytest, GitHub Actions

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

We need a reproducible, professional Python setup that stays simple to learn and maintain.

## Decision

| Need | Choice | Why (and alternatives) |
|------|--------|------------------------|
| Python version | 3.12+ | Stable and widely supported by data libraries. |
| Environments + dependencies | **uv** + `pyproject.toml` + `uv.lock` | One fast tool replacing pip/venv/pip-tools; lockfile makes installs reproducible. Alternatives: Poetry, pip + venv. |
| Layout | **src layout** (`src/footballbot/`) | Recommended by the Python Packaging Authority; tests run against the installed package. |
| Lint + format | **ruff** | Replaces flake8 + isort + black in one fast tool. |
| Tests | **pytest** | De facto standard. |
| CI | **GitHub Actions** | Runs lint and tests on every push; the badge shows it in the README. |
| Notebooks | Allowed for exploration in `notebooks/`, never for core logic | Notebook logic is hard to test and review. |

## Consequences

- `uv sync` reproduces the exact environment anywhere.
- Every push is checked automatically.
