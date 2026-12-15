# Architecture

The project is a **pipeline**: data flows in one direction through layers, and
each layer only depends on the ones before it.

```
 sources (web)        data/              models/              evaluation/        interfaces
┌─────────────┐   ┌──────────────┐   ┌────────────────┐   ┌──────────────┐   ┌──────────────┐
│ results     │──▶│ download     │──▶│ fit team       │──▶│ backtest     │   │ CLI          │
│ odds        │   │ clean        │   │ strengths      │   │ log-loss     │   │ (Streamlit   │
│ xG (later)  │   │ store tidy   │   │ predict goals  │   │ Brier, calib │   │  later)      │
└─────────────┘   └──────────────┘   │ → P(over/under)│   │ vs market    │   └──────▲───────┘
                                      └───────┬────────┘   └──────────────┘          │
                                              └──────────────────────────────────────┘
```

## Layers

| Layer | Package | Responsibility | Must NOT |
|-------|---------|----------------|----------|
| Data | `footballbot.data` | Fetch raw files, clean them, save tidy tables. | Know anything about models. |
| Models | `footballbot.models` | Learn from tidy tables, output probabilities. | Download anything or print to screen. |
| Evaluation | `footballbot.evaluation` | Score predictions honestly over time. | Change the model. |
| Interfaces | `footballbot.cli` (+ app later) | Talk to the user. | Contain modelling logic. |

Why this separation? It is the standard *separation of concerns* principle:
each piece can be tested and replaced on its own. For example, swapping the
Poisson model for an xG model should not require touching the CLI.

## Key design rule: no data leakage

A prediction for a match on date *D* may only use information available before
*D*. This is enforced in the evaluation layer (walk-forward backtesting) and is
the most common mistake in sports models. See [ADR-0006](decisions/0006-evaluation.md).
