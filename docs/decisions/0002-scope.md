# ADR-0002: Scope: football total goals over/under, LaLiga + Premier League

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

"Predicting sports results" is too broad to do well. A narrow scope lets us
build, measure and improve one thing properly.

## Decision

- **Sport:** football (soccer).
- **Market:** total goals in the match (90 minutes plus stoppage time, no extra
  time), over/under lines **1.5, 2.5 and 3.5**.
- **Leagues:** Spanish LaLiga and English Premier League, men's first division.
- **Use:** public portfolio project.

## Consequences

- One model of "goals per team" gives all three lines at once (they come from
  the same scoreline distribution), so multiple lines cost almost nothing extra.
- Two well-covered leagues mean good data availability and liquid odds to
  compare against.
- Other markets (1X2, both teams to score) are naturally reachable later from
  the same scoreline model, but are **out of scope** until a new ADR.
- Honest expectation: the over/under market of top leagues is efficient.
  Bookmaker odds are the benchmark (ADR-0006); getting close to them with a
  transparent, well-calibrated model is already a strong result.
