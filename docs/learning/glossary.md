# Glossary

| Term | Meaning |
|------|---------|
| **ADR** | Architecture Decision Record: a short document recording one decision and why. |
| **Backtest** | Replaying the past as if predicting live, to measure a model honestly. |
| **Brier score** | Mean squared difference between predicted probability and outcome (0 or 1). Lower is better. |
| **Calibration** | When predicted probabilities match observed frequencies (60% events happen ~60% of the time). |
| **CI** | Continuous Integration: automatic checks on every push. |
| **Closing odds** | The last odds before kick-off; the market's most informed estimate. |
| **Data leakage** | Accidentally using information from the future when training or evaluating. |
| **Dixon-Coles** | Poisson-based football model with a low-score correction and time decay (1997). |
| **Expected value (EV)** | Average profit per bet if repeated many times. Positive EV = value bet. |
| **Implied probability** | 1 / decimal odds. |
| **Log-loss** | Penalises confident wrong probabilities heavily. Lower is better. |
| **Margin (overround)** | How much the implied probabilities exceed 100%: the bookmaker's built-in edge. |
| **Poisson distribution** | Models how many times an event occurs (e.g. goals) given an average rate. |
| **Walk-forward** | Backtest where the model is retrained only on data before each prediction date. |
| **xG (expected goals)** | Probability that a shot becomes a goal, summed over a match: a measure of chance quality. |
