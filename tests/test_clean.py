import math

import pandas as pd
import pytest

from footballbot.data.clean import TIDY_COLUMNS, clean_season, read_raw_csv
from footballbot.data.seasons import Season


def test_old_format(old_csv):
    tidy = clean_season(read_raw_csv(old_csv), "laliga", Season.parse("2018-19"))
    assert list(tidy.columns) == list(TIDY_COLUMNS)
    first = tidy.iloc[0]
    assert first["match_id"] == "laliga_2018-08-17_team-a_team-b"
    assert first["date"] == pd.Timestamp("2018-08-17")  # day-first, not 8 May
    assert (first["home_goals"], first["away_goals"], first["total_goals"]) == (0, 3, 3)
    # BetBrain average/maximum map to our "pre" columns...
    assert first["over25_avg_pre"] == 2.00
    assert first["under25_max_pre"] == 1.90
    # ...and closing odds simply do not exist that season.
    assert math.isnan(first["over25_avg_close"])


def test_new_format(new_csv):
    tidy = clean_season(read_raw_csv(new_csv), "premier_league", Season.parse("2025-26"))
    assert len(tidy) == 2  # the trailing empty line is dropped
    assert tidy.loc[0, "home_team"] == "Team A"  # BOM did not corrupt the first header
    assert tidy.loc[0, "over25_avg_close"] == 1.56
    assert tidy.loc[0, "over25_pinnacle_close"] == 1.57
    # Pinnacle "0" means no price: stored as missing, not as odds of 0.
    assert math.isnan(tidy.loc[1, "over25_pinnacle_close"])
    assert tidy.loc[1, "match_id"] == "premier_league_2025-08-16_nottm-forest_team-d"


def test_two_digit_years(tmp_path):
    path = tmp_path / "f.csv"
    path.write_text("Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\nE0,10/08/18,A,B,1,0\n")
    tidy = clean_season(read_raw_csv(path), "premier_league", Season.parse("2018-19"))
    assert tidy.loc[0, "date"] == pd.Timestamp("2018-08-10")


def test_latin1_fallback(tmp_path):
    path = tmp_path / "f.csv"
    path.write_bytes(
        "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\nSP1,10/08/2018,Alavés,B,1,0\n".encode("latin-1")
    )
    tidy = clean_season(read_raw_csv(path), "laliga", Season.parse("2018-19"))
    assert tidy.loc[0, "home_team"] == "Alavés"


def test_missing_required_column_fails(tmp_path):
    path = tmp_path / "f.csv"
    path.write_text("Div,Date,HomeTeam,AwayTeam,FTHG\nE0,10/08/2018,A,B,1\n")
    with pytest.raises(ValueError, match="away_goals"):
        clean_season(read_raw_csv(path), "premier_league", Season.parse("2018-19"))
