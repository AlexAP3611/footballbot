"""Data quality checks for the tidy match table.

A model trained on broken data fails silently: it still produces numbers, they
are just wrong. So we check the data *before* anyone uses it and stop with a
clear message if something is off. This is sometimes called "fail fast".

Each check returns a list of human-readable problems. :func:`validate_matches`
runs them all and raises one error listing every problem found, so you fix
everything in one go instead of one problem per run.

Problems come in two levels, as in most data-quality tools:

* **errors** make the data unusable (a duplicated match, a missing score), so
  the pipeline stops;
* **warnings** are suspicious but possible in real data (an odd bookmaker
  average), so they are reported and the pipeline continues. The code that
  uses those columns later decides how to treat them.
"""

from __future__ import annotations

import datetime as dt

import pandas as pd

from footballbot.data.clean import ODDS_COLUMNS, TIDY_COLUMNS
from footballbot.data.seasons import Season

#: Top flight in both leagues: 20 teams, each plays the other 19 twice.
TEAMS_PER_SEASON = 20
MATCHES_PER_SEASON = TEAMS_PER_SEASON * (TEAMS_PER_SEASON - 1)  # 380

#: Bookmakers add a margin, so 1/over + 1/under is a bit above 1 (e.g. 1.05).
#: Outside this range usually means stale or corrupted prices (in 2018-19 a few
#: matches have averages summing to ~1.28), so it is reported as a warning.
#: Only checked on *average* odds: the best price across bookmakers can
#: legitimately sum below 1.
OVERROUND_RANGE = (1.0, 1.20)


class DataValidationError(ValueError):
    """Raised when the match table fails one or more quality checks."""


def check_schema(df: pd.DataFrame) -> list[str]:
    missing = [c for c in TIDY_COLUMNS if c not in df.columns]
    return [f"missing columns: {missing}"] if missing else []


def check_required_values(df: pd.DataFrame) -> list[str]:
    cols = ["match_id", "date", "home_team", "away_team", "home_goals", "away_goals"]
    nulls = df[cols].isna().sum()
    return [f"{n} missing values in '{c}'" for c, n in nulls.items() if n]


def check_unique_matches(df: pd.DataFrame) -> list[str]:
    problems = []
    dup_ids = df["match_id"].duplicated(keep=False)
    if dup_ids.any():
        problems.append(f"duplicate match_id: {sorted(df.loc[dup_ids, 'match_id'].unique())[:5]}")
    # In a league each ordered pair (home, away) meets exactly once per season.
    pair = df.duplicated(["league", "season", "home_team", "away_team"], keep=False)
    if pair.any():
        examples = df.loc[pair, ["season", "home_team", "away_team"]].head(3).to_dict("records")
        problems.append(f"same home/away pair twice in a season: {examples}")
    return problems


def check_values_in_range(df: pd.DataFrame) -> list[str]:
    problems = []
    if (df["home_team"] == df["away_team"]).any():
        problems.append("a team plays against itself")
    for col in ("home_goals", "away_goals"):
        if (df[col] < 0).any() or (df[col] > 15).any():
            problems.append(f"'{col}' outside 0-15")
    for col in ODDS_COLUMNS:
        if (df[col] <= 1.0).any():  # NaN compares False, so missing odds are fine
            problems.append(f"'{col}' has decimal odds <= 1.0")
    # A season is August-to-June(-ish): the date must fall inside its window.
    start_year = df["season"].str[:4].astype(int)
    year = df["date"].dt.year
    if ((year < start_year) | (year > start_year + 1)).any():
        problems.append("match dates outside their season")
    return problems


def check_overround(df: pd.DataFrame) -> list[str]:
    problems = []
    low, high = OVERROUND_RANGE
    for timing in ("pre", "close"):
        total = 1 / df[f"over25_avg_{timing}"] + 1 / df[f"under25_avg_{timing}"]
        bad = total.notna() & ~total.between(low, high)
        if bad.any():
            problems.append(
                f"{int(bad.sum())} matches with implausible {timing} overround "
                f"(1/over + 1/under outside {low}-{high})"
            )
    return problems


def check_complete_seasons(df: pd.DataFrame, today: dt.date | None = None) -> list[str]:
    """A finished season must have exactly 380 matches, 38 per team."""
    problems = []
    for (league, label), group in df.groupby(["league", "season"]):
        if not Season.parse(label).is_finished(today):
            continue
        if len(group) != MATCHES_PER_SEASON:
            problems.append(f"{league} {label}: {len(group)} matches, expected 380")
        teams = pd.concat([group["home_team"], group["away_team"]]).value_counts()
        if len(teams) != TEAMS_PER_SEASON:
            problems.append(f"{league} {label}: {len(teams)} teams, expected 20")
    return problems


def validate_matches(df: pd.DataFrame, today: dt.date | None = None) -> list[str]:
    """Run every check and return the warnings.

    Raises :class:`DataValidationError` listing all errors, if there are any.
    """
    errors = check_schema(df)
    if errors:  # the other checks need the columns to exist
        raise DataValidationError("Match data failed validation:\n- " + "\n- ".join(errors))
    errors += check_required_values(df)
    errors += check_unique_matches(df)
    errors += check_values_in_range(df)
    errors += check_complete_seasons(df, today)
    if errors:
        raise DataValidationError("Match data failed validation:\n- " + "\n- ".join(errors))
    return check_overround(df)
