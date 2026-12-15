# Architecture Decision Records (ADRs)

An ADR is a short document that records **one** important decision: the
context, the options considered, what we chose and the consequences.
Format based on [Michael Nygard's template](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions).

Rules for this project (see [ADR-0001](0001-record-architecture-decisions.md)):

1. One decision per file, numbered, never renumbered.
2. An accepted ADR is **not edited** to change its meaning. If we change our
   mind, we write a new ADR that *supersedes* the old one and mark the old one
   `Superseded by ADR-XXXX`. This keeps the history honest.
3. Before any new decision, check it against the accepted ADRs. If it
   contradicts one, that must be discussed explicitly.

Statuses: `Proposed` → `Accepted` → (`Superseded` | `Deprecated`).

## Index

| # | Decision | Status |
|---|----------|--------|
| [0001](0001-record-architecture-decisions.md) | Record decisions as ADRs | Accepted |
| [0002](0002-scope.md) | Scope: football, total goals over/under, LaLiga + Premier | Accepted |
| [0003](0003-public-repo-english-mit.md) | Public repo, English, MIT license | Accepted |
| [0004](0004-data-sources.md) | Data sources and licensing | Accepted (xG source: open) |
| [0005](0005-modelling-approach.md) | Poisson / Dixon-Coles baseline, xG in a later phase | Accepted |
| [0006](0006-evaluation.md) | Evaluation: log-loss, Brier, calibration, market benchmark | Accepted |
| [0007](0007-interface.md) | Interface: CLI first, Streamlit later | Accepted |
| [0008](0008-python-tooling.md) | Python tooling: uv, src layout, ruff, pytest, GitHub Actions | Accepted |
| [0009](0009-learning-first-documentation.md) | Learning-first documentation | Accepted |
| [0010](0010-match-data-pipeline.md) | Match data pipeline (phase 1) | Proposed |

New ADRs: copy [template.md](template.md).
