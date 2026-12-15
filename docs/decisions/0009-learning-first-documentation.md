# ADR-0009: Learning-first documentation

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

The project doubles as a learning resource and a portfolio, so the reasoning
behind the code matters as much as the code itself.

## Decision

- `docs/learning/` holds a step-by-step guide, one chapter per roadmap step,
  explaining **what** we did, **why**, the **design problems** that came up and
  **how** they were solved.
- Code has docstrings explaining intent; comments explain *why*, not *what*.
- Every pull request links to the learning chapter it adds or updates.

## Consequences

- Slower than "just code", by design.
- The guide is also a strong portfolio piece: it shows reasoning, not only results.
