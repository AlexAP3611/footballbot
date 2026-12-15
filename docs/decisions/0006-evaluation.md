# ADR-0006: Evaluation: log-loss, Brier, calibration, market benchmark

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

A probability model must be judged on its probabilities, not on "how many it
got right". We also want to know whether the model adds information beyond
what the betting market already knows.

## Decision

- **Walk-forward backtesting:** for each prediction date, train only on earlier
  matches. No information from the future (no data leakage).
- **Metrics:** log-loss (primary) and Brier score per line; calibration plots
  (when we say 60%, does it happen ~60% of the time?).
- **Benchmark:** implied probabilities from bookmaker closing odds, with the
  bookmaker margin removed. The market is the bar to beat.
- Accuracy is reported only as a secondary, informative number.

## Consequences

- Honest, comparable numbers for every model change.
- We will likely see the market beats the baseline at first. That is expected
  and is information, not failure.
