# footballbot

[![CI](https://github.com/AlexAP3611/footballbot/actions/workflows/ci.yml/badge.svg)](https://github.com/AlexAP3611/footballbot/actions/workflows/ci.yml)

Probabilistic prediction of **total goals (over/under)** in football matches.

Ask *"what should I expect from Real Madrid vs Barcelona?"* and get calibrated
probabilities such as:

| Line | Over | Under |
|------|------|-------|
| 1.5  | 78%  | 22%   |
| 2.5  | 55%  | 45%   |
| 3.5  | 31%  | 69%   |

> **Status:** data pipeline (phase 1). No model yet. See the [roadmap](docs/roadmap.md).

## Scope

- **Leagues:** LaLiga and Premier League.
- **Market:** total goals over/under 1.5, 2.5 and 3.5.
- **Models:** Poisson / Dixon-Coles baseline on goals, then expected goals (xG).
- **Evaluation:** log-loss, Brier score and calibration, benchmarked against bookmaker odds.

## Quick start

Requires [uv](https://docs.astral.sh/uv/) (it installs the right Python for you).

```bash
git clone https://github.com/AlexAP3611/footballbot.git
cd footballbot
uv sync            # create the virtual environment and install dependencies
uv run footballbot --version
uv run pytest      # run the tests
uv run footballbot data build   # download and prepare the match data
```

Match data comes from [football-data.co.uk](https://www.football-data.co.uk/)
and is downloaded by the code for your own use; it is never stored in this
repository. Please respect the source's terms.

## Project layout

```
footballbot/
├── src/footballbot/      # the Python package
│   ├── data/             # download + clean match data and odds
│   ├── models/           # statistical models (Poisson, Dixon-Coles, xG)
│   ├── evaluation/       # metrics and backtesting
│   └── cli.py            # command-line interface
├── tests/                # automated tests (pytest)
├── data/                 # local data, not committed
└── docs/
    ├── decisions/        # Architecture Decision Records (ADRs)
    ├── learning/         # didactic guide explaining every step
    ├── architecture.md   # how the pieces fit together
    └── roadmap.md        # phases and milestones
```

## Documentation

- [Roadmap](docs/roadmap.md)
- [Architecture](docs/architecture.md)
- [Decision records](docs/decisions/README.md): why things are the way they are.
- [Learning guide](docs/learning/README.md): the project explained step by step.

## Disclaimer

This is a personal research and learning project. Predictions are
probabilities, not certainties, and are provided without any warranty.

## License

[MIT](LICENSE)
