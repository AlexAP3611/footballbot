import datetime as dt

import pandas as pd
import pytest

from footballbot.data.clean import clean_season, read_raw_csv
from footballbot.data.seasons import Season
from footballbot.data.validate import DataValidationError, validate_matches

ONGOING = dt.date(2018, 9, 1)  # pretend today is early in 2018-19


@pytest.fixture
def matches(old_csv):
    return clean_season(read_raw_csv(old_csv), "laliga", Season.parse("2018-19"))


def test_clean_data_passes(matches):
    assert validate_matches(matches, today=ONGOING) == []


def test_duplicate_match_fails(matches):
    doubled = pd.concat([matches, matches.iloc[[0]]], ignore_index=True)
    with pytest.raises(DataValidationError, match="duplicate match_id"):
        validate_matches(doubled, today=ONGOING)


def test_missing_score_fails(matches):
    matches.loc[0, "home_goals"] = pd.NA
    with pytest.raises(DataValidationError, match="missing values in 'home_goals'"):
        validate_matches(matches, today=ONGOING)


def test_negative_goals_fail(matches):
    matches.loc[0, "away_goals"] = -1
    with pytest.raises(DataValidationError, match="outside 0-15"):
        validate_matches(matches, today=ONGOING)


def test_date_outside_season_fails(matches):
    matches.loc[0, "date"] = pd.Timestamp("2021-01-01")
    with pytest.raises(DataValidationError, match="outside their season"):
        validate_matches(matches, today=ONGOING)


def test_all_errors_reported_at_once(matches):
    matches.loc[0, "away_goals"] = -1
    matches.loc[1, "home_team"] = matches.loc[1, "away_team"]
    with pytest.raises(DataValidationError) as exc:
        validate_matches(matches, today=ONGOING)
    assert "outside 0-15" in str(exc.value)
    assert "plays against itself" in str(exc.value)


def test_incomplete_finished_season_fails(matches):
    with pytest.raises(DataValidationError, match="2 matches, expected 380"):
        validate_matches(matches, today=dt.date(2020, 1, 1))


def test_implausible_overround_is_only_a_warning(matches):
    matches.loc[0, ["over25_avg_pre", "under25_avg_pre"]] = [1.2, 1.2]  # sums to 1.67
    warnings = validate_matches(matches, today=ONGOING)
    assert len(warnings) == 1 and "overround" in warnings[0]
