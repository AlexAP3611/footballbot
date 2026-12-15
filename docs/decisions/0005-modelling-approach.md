# ADR-0005: Poisson / Dixon-Coles baseline, xG in a later phase

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

We need probabilities for total goals. The model must be interpretable: every
parameter should have a clear meaning that can be explained and checked, not
a black box.

## Options considered

1. **Independent Poisson** (Maher, 1982): each team's goals follow a Poisson
   distribution driven by attack and defence strengths. Simple, interpretable,
   the classic baseline.
2. **Dixon-Coles** (1997): Poisson plus a correction for low scores (0-0, 1-0,
   0-1, 1-1) and a time decay so recent matches weigh more. Standard industry
   and academic reference.
3. Machine learning (gradient boosting, neural nets) on many features: can
   help, but needs more data, is harder to interpret and easier to overfit.
   Professionals still compare against a Poisson-type baseline.

## Decision

Start with independent Poisson, then Dixon-Coles. Add xG-based team ratings in
a later phase and keep them only if the backtest improves (ADR-0006).

## Consequences

- One model produces a full scoreline distribution, so all over/under lines
  (and future markets) come from it.
- Interpretable parameters ("Barcelona attack = 1.4") help learning.
- Known limitation: ignores line-ups, injuries, motivation. Those are later ideas.
