"""Turn a raw football-data.co.uk CSV into our tidy match table.

The raw files are wide (100+ columns) and their columns **change over the
years**: bookmakers come and go, closing odds only exist from 2019-20, and the
market average was computed from a different aggregator before that. This
module hides all of that. Its output always has the same columns, described in
:data:`TIDY_COLUMNS`, whatever season it came from.

"Tidy" means: one row per match, one column per variable, one value per cell.
"""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from footballbot.data.seasons import Season

#: The columns of the tidy table, in order, with their meaning.
TIDY_COLUMNS: dict[str, str] = {
    "match_id": "Stable identifier: league, date and both teams.",
    "league": "Our league name, e.g. 'laliga'.",
    "season": "Season label, e.g. '2018-19'.",
    "date": "Match date (no time zone, local date as published).",
    "home_team": "Home team name as spelled by the source.",
    "away_team": "Away team name as spelled by the source.",
    "home_goals": "Full-time goals of the home team (90 min + stoppage).",
    "away_goals": "Full-time goals of the away team.",
    "total_goals": "home_goals + away_goals: the quantity we predict.",
    # Over/under 2.5 goals decimal odds. 'pre' = collected a few days before
    # kick-off; 'close' = last odds before kick-off (only from 2019-20).
    "over25_avg_pre": "Market average odds for over 2.5 goals, pre-closing.",
    "under25_avg_pre": "Market average odds for under 2.5 goals, pre-closing.",
    "over25_max_pre": "Best (maximum) market odds for over 2.5, pre-closing.",
    "under25_max_pre": "Best (maximum) market odds for under 2.5, pre-closing.",
    "over25_avg_close": "Market average closing odds for over 2.5 goals.",
    "under25_avg_close": "Market average closing odds for under 2.5 goals.",
    "over25_max_close": "Best (maximum) closing odds for over 2.5 goals.",
    "under25_max_close": "Best (maximum) closing odds for under 2.5 goals.",
    "over25_pinnacle_close": "Pinnacle closing odds for over 2.5 (see ADR-0010 caveat).",
    "under25_pinnacle_close": "Pinnacle closing odds for under 2.5.",
    "home_xg": "Home expected goals, only where the source provides it.",
    "away_xg": "Away expected goals, only where the source provides it.",
}

#: For each tidy column, the raw column names that can hold it, in order of
#: preference. The first one present in the file wins. Older files use the
#: 'Bb' (BetBrain) aggregator; newer ones use 'Avg'/'Max' (Oddsportal).
SOURCE_COLUMNS: dict[str, tuple[str, ...]] = {
    "home_team": ("HomeTeam", "HT"),
    "away_team": ("AwayTeam", "AT"),
    "home_goals": ("FTHG", "HG"),
    "away_goals": ("FTAG", "AG"),
    "over25_avg_pre": ("Avg>2.5", "BbAv>2.5"),
    "under25_avg_pre": ("Avg<2.5", "BbAv<2.5"),
    "over25_max_pre": ("Max>2.5", "BbMx>2.5"),
    "under25_max_pre": ("Max<2.5", "BbMx<2.5"),
    "over25_avg_close": ("AvgC>2.5",),
    "under25_avg_close": ("AvgC<2.5",),
    "over25_max_close": ("MaxC>2.5",),
    "under25_max_close": ("MaxC<2.5",),
    "over25_pinnacle_close": ("PC>2.5",),
    "under25_pinnacle_close": ("PC<2.5",),
    "home_xg": ("HxG",),
    "away_xg": ("AxG",),
}

ODDS_COLUMNS = tuple(c for c in TIDY_COLUMNS if c.startswith(("over25", "under25")))

REQUIRED = ("Date", "home_team", "away_team", "home_goals", "away_goals")


def read_raw_csv(path: Path) -> pd.DataFrame:
    """Read a raw file as text, coping with the encodings the source has used.

    Recent files start with a UTF-8 "byte order mark" (BOM), an invisible
    character that would otherwise turn the first header into ``"\\ufeffDiv"``.
    ``utf-8-sig`` removes it. A few historic files are not valid UTF-8, so we
    fall back to Latin-1, which can decode any byte.
    """
    content = path.read_bytes()
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("latin-1")
    # dtype=str: read everything as text first and convert explicitly later,
    # so pandas never guesses a type silently.
    frame = pd.read_csv(io.StringIO(text), dtype=str)
    # Some files end with empty lines full of commas: drop rows with no data.
    return frame.dropna(how="all")


def _first_present(frame: pd.DataFrame, candidates: tuple[str, ...]) -> pd.Series:
    for name in candidates:
        if name in frame.columns:
            return frame[name]
    return pd.Series(pd.NA, index=frame.index, dtype="object")


def clean_season(raw: pd.DataFrame, league: str, season: Season) -> pd.DataFrame:
    """Map one raw league-season table to the tidy schema."""
    renamed = pd.DataFrame(
        {tidy: _first_present(raw, names) for tidy, names in SOURCE_COLUMNS.items()}
    )
    renamed["Date"] = raw.get("Date")
    missing = [col for col in REQUIRED if renamed[col].isna().all()]
    if missing:
        raise ValueError(f"{league} {season}: raw file has no usable {missing}")

    tidy = pd.DataFrame(index=renamed.index)
    tidy["league"] = league
    tidy["season"] = season.label
    # The source writes dates day-first: 10/08/2018 is 10 August. Old seasons
    # used two-digit years (10/08/18), so we accept both formats.
    tidy["date"] = pd.to_datetime(renamed["Date"], dayfirst=True, format="mixed")
    tidy["home_team"] = renamed["home_team"].str.strip()
    tidy["away_team"] = renamed["away_team"].str.strip()
    for side in ("home_goals", "away_goals"):
        # Int64 (capital I) is pandas' integer type that allows missing values,
        # so a postponed match with no score does not crash the conversion.
        tidy[side] = pd.to_numeric(renamed[side], errors="raise").astype("Int64")
    tidy["total_goals"] = tidy["home_goals"] + tidy["away_goals"]
    for col in ODDS_COLUMNS:
        odds = pd.to_numeric(renamed[col], errors="coerce").astype("float64")
        # Decimal odds are always above 1.0. The source sometimes writes 0 for
        # "no price" (e.g. Pinnacle in 2025-26), so anything <= 1 means missing.
        tidy[col] = odds.where(odds > 1.0)
    for col in ("home_xg", "away_xg"):
        tidy[col] = pd.to_numeric(renamed[col], errors="coerce").astype("float64")

    tidy.insert(0, "match_id", _match_ids(tidy))
    return tidy[list(TIDY_COLUMNS)].reset_index(drop=True)


def _slug(names: pd.Series) -> pd.Series:
    """'Nott'm Forest' -> 'nottm-forest': safe for ids and file names."""
    return (
        names.str.lower()
        .str.replace(r"[^a-z0-9 ]", "", regex=True)
        .str.strip()
        .str.replace(" ", "-")
    )


def _match_ids(tidy: pd.DataFrame) -> pd.Series:
    """e.g. 'laliga_2018-08-17_betis_levante'.

    A team plays at most one match per day, so league + date + teams is unique
    and, unlike a row number, stays the same when the data is rebuilt.
    """
    return (
        tidy["league"]
        + "_"
        + tidy["date"].dt.strftime("%Y-%m-%d")
        + "_"
        + _slug(tidy["home_team"])
        + "_"
        + _slug(tidy["away_team"])
    )
