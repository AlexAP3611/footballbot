# 01. Project foundation: structure, tools and Git

## Goal

Set up a repository that looks and works like a professional Python project,
before writing any model.

## Concepts

### Git and GitHub

**Git** records the history of every file (each snapshot is a *commit*).
**GitHub** hosts that history online. *Branches* let you work on a change
without breaking `main`; a *pull request* (PR) proposes merging a branch and
is where changes are reviewed.

### Package, module, virtual environment

- A **module** is a `.py` file. A **package** is a folder of modules with an
  `__init__.py`. Our package is `footballbot`.
- A **virtual environment** (`.venv/`) is a private Python installation for
  this project, so its libraries do not clash with other projects.
- **Dependencies** are libraries we use (later: pandas, numpy, scipy).

### pyproject.toml

The single configuration file of a modern Python project: name, version,
dependencies, and settings for the tools. Open it and read it; every section
is short.

## What we did

| File / folder | Purpose |
|---------------|---------|
| `pyproject.toml` | Project metadata, dependencies, tool settings. |
| `uv.lock` | Exact versions of every dependency, so installs are identical everywhere. |
| `.python-version` | Tells uv which Python to use. |
| `src/footballbot/` | The package. Sub-packages `data`, `models`, `evaluation` follow [architecture.md](../architecture.md). |
| `src/footballbot/cli.py` | Command-line entry point. Today it only shows the version. |
| `tests/` | Automated tests. `test_cli.py` checks the package installs and starts. |
| `.github/workflows/ci.yml` | GitHub Actions: on every push, run ruff and pytest on a clean machine. |
| `.gitignore` | Files Git must ignore: caches, `.venv`, **data**, secrets. |
| `docs/decisions/` | ADRs: why things are the way they are. |
| `LICENSE` | MIT: others may reuse the code with attribution. |

## Design problems

### 1. Why a `src/` folder instead of putting `footballbot/` at the top?

With the package at the top level, Python can import it straight from the
folder even if it is not installed properly, so tests may pass on your machine
and fail elsewhere. With `src/`, tests must use the **installed** package, so
packaging mistakes show up early. This is the layout recommended by the
Python Packaging Authority.

### 2. Why not commit the data?

Size (Git is for code, not datasets) and licensing (most sources forbid
redistribution). Instead the code downloads the data, which also makes the
project reproducible. See [ADR-0004](../decisions/0004-data-sources.md).

### 3. Why so many tools (uv, ruff, pytest, CI) for an empty project?

Adding them later is harder, because by then there is code that breaks the
rules. Starting with them means every line is checked from day one. See
[ADR-0008](../decisions/0008-python-tooling.md).

### 4. Why split data / models / evaluation already?

So each part has one job and can be changed alone (separation of concerns).
Example: when we switch from goals to xG, only `data` and `models` change.

## Try it yourself

```bash
uv sync                       # install everything
uv run footballbot --version  # run our CLI
uv run pytest                 # run the tests: expect "3 passed"
uv run ruff check .           # lint: expect "All checks passed!"
```

1. Change the version check in `tests/test_cli.py` to `"9.9.9"` and run
   `uv run pytest`. Read the failure message, then undo the change.
2. Open `pyproject.toml` and find where the `footballbot` command is defined.
