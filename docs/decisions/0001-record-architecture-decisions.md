# ADR-0001: Record decisions as ADRs

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

Every important decision should be written down together with its reasoning.
We also want to avoid contradicting an earlier decision by accident, i.e.
changing course without realising that a previous decision said otherwise.

## Options considered

1. Notes in a single `DECISIONS.md`: simple, but grows messy and history is lost.
2. One ADR per decision (industry practice, used by e.g. GOV.UK, Spotify, AWS guidance).

## Decision

Use numbered ADRs in `docs/decisions/`, immutable once accepted, superseded by
new ADRs when we change our mind.

## Consequences

- Every decision has a traceable "why".
- Small overhead: writing a short file per decision.
- Any proposal that contradicts an accepted ADR must reference it explicitly.
- Typos and wording fixes that do not change a decision's meaning may be made
  in place, through a reviewed pull request.
