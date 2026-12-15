# 00. The big picture: predicting goals with probabilities

## Goal

Understand what the project will do, before writing any model code.

## Concepts

### Over/under

A bet on whether the **total goals** in a match is above or below a line.
"Over 2.5" wins with 3 or more goals; "under 2.5" wins with 0, 1 or 2. The
".5" exists so there is never a tie.

### Odds and implied probability

Decimal odds of 2.00 pay 2 € for every 1 € staked. The implied probability is
`1 / odds`: 2.00 → 50%. If you add the implied probabilities of over and under
you get more than 100% (e.g. 1.90 and 1.90 → 52.6% + 52.6% = 105.2%). That
extra 5.2% is the **bookmaker margin**. To compare our model with the market we
remove the margin first.

### Why probabilities, not "predictions"

Saying "this match will have over 2.5 goals" is either right or wrong and tells
you little. Saying "61% over 2.5" can be checked over hundreds of matches: of
all the times we said ~61%, did it happen ~61% of the time? That property is
called **calibration**, and it is what professionals optimise.

### Value

You only profit if your probability is better than the market's. If the model
says 61% and the odds imply 55% (after margin), the bet has positive
**expected value**. If the model is not better than the market, there is no
value, however good it looks.

### The plan in one picture

```
past matches ──▶ estimate how strong each team attacks/defends
             ──▶ expected goals for home team and away team
             ──▶ probability of every scoreline (0-0, 1-0, 2-1, ...)
             ──▶ add up scorelines → P(over 1.5), P(over 2.5), P(over 3.5)
             ──▶ compare with the market and measure honestly
```

## Design problems

- **"Which model?"** We start with the simplest model professionals still use
  as a baseline (Poisson). A complex model you cannot evaluate is worse than a
  simple one you can. See [ADR-0005](../decisions/0005-modelling-approach.md).
- **"How do we know it works?"** Decided *before* building the model:
  [ADR-0006](../decisions/0006-evaluation.md). Choosing metrics after seeing
  results is a classic way to fool yourself.

## Try it yourself

1. Odds for a match: over 2.5 at 1.80, under 2.5 at 2.05. Compute the implied
   probabilities and the bookmaker margin.
2. Remove the margin by dividing each implied probability by their sum. What
   is the "fair" probability of over 2.5?

<details><summary>Answers</summary>

1. 1/1.80 = 55.6%, 1/2.05 = 48.8%, sum 104.4% → margin 4.4%.
2. 55.6 / 104.4 = 53.2% over, 46.8% under.

</details>
