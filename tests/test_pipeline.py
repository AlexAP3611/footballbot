import pandas as pd

from footballbot.cli import main
from footballbot.data.pipeline import build_matches, load_matches
from footballbot.data.seasons import LEAGUES, Season

from .conftest import full_season_csv


def fake_fetch(url):
    season_code, file_name = url.split("/")[-2:]
    division = file_name.removesuffix(".csv")
    return full_season_csv(division, 2000 + int(season_code[:2]))


def test_build_end_to_end(tmp_path):
    seasons = [Season.parse("2018-19"), Season.parse("2019-20")]
    out = build_matches(list(LEAGUES), seasons, tmp_path, fetch=fake_fetch, pause_seconds=0)
    matches = load_matches(tmp_path)
    assert out.exists()
    assert len(matches) == 4 * 380
    assert matches["date"].is_monotonic_increasing
    assert pd.api.types.is_datetime64_any_dtype(matches["date"])  # types survive Parquet


def test_cli_data_build_uses_cached_files(tmp_path, capsys):
    # Pre-populate the raw folder so the CLI does not need the internet.
    season = Season.parse("2018-19")
    build_matches(["laliga"], [season], tmp_path, fetch=fake_fetch, pause_seconds=0)
    code = main(
        ["data", "build", "--league", "laliga", "--season", "2018-19", "--data-dir", str(tmp_path)]
    )
    assert code == 0
    assert "380 matches stored" in capsys.readouterr().out
