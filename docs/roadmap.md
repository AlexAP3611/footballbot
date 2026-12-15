# Roadmap

Each phase ends with something that works end to end and is measured. We do not
start a phase until the previous one is evaluated. Decisions behind this plan:
[ADR-0005](decisions/0005-modelling-approach.md) and
[ADR-0007](decisions/0007-interface.md).

## Phase 0: Foundation ✅

- Repository, Python project structure, tooling (uv, ruff, pytest, CI).
- Decision records (ADRs) and learning guide.

## Phase 1: Data pipeline (current, [ADR-0010](decisions/0010-match-data-pipeline.md))

- Download historical results and closing odds for LaLiga and Premier League
  (2018-19 to 2025-26) from a source whose terms allow it (ADR-0004).
  Note: the source only has odds for the 2.5 line, and closing odds from
  2019-20 (ADR-0010).
- Clean and store them in a tidy table: one row per match.
- Tests that check the data (no duplicates, no missing scores, etc.).
- Learning: what a data pipeline is, pandas basics, reproducibility.

## Phase 2: Baseline model (Poisson / Dixon-Coles)

- Estimate attack and defence strength per team from past goals.
- Turn expected goals per team into a probability for every scoreline, then
  into over/under 1.5 / 2.5 / 3.5 probabilities.
- Learning: the Poisson distribution, maximum likelihood, time decay.

## Phase 3: Evaluation and backtesting

- Walk-forward backtest: train only on matches before each prediction date.
- Metrics: log-loss, Brier score, calibration plots (ADR-0006).
- Benchmark against bookmaker closing odds (with the margin removed).
- Learning: why accuracy is the wrong metric, data leakage, overfitting.

## Phase 4: CLI "ask a match"

- `footballbot predict "Real Madrid" "Barcelona"` prints the probabilities table.

## Phase 5: Expected goals (xG)

- Add an xG source (to be chosen, ADR-0004) and use xG instead of / together
  with goals to rate teams. Keep it only if the backtest improves.

## Phase 6: Streamlit web app

- Simple web page to pick a match and see the probabilities.

## Later ideas (not committed)

- More leagues, more markets (BTTS, 1X2), live odds comparison, staking rules.
