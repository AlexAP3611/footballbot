import datetime as dt

import pytest

from footballbot.data import download
from footballbot.data.download import download_all, download_season, raw_path, source_url
from footballbot.data.seasons import Season

FINISHED = Season.parse("2018-19")
CSV = b"Div,Date,HomeTeam\nE0,10/08/2018,Team A\n"


class FakeFetcher:
    """Stands in for the internet: records URLs and returns fixed content."""

    def __init__(self, content=CSV):
        self.content = content
        self.urls = []

    def __call__(self, url):
        self.urls.append(url)
        return self.content


def test_source_url():
    assert source_url("laliga", FINISHED) == "https://football-data.co.uk/mmz4281/1819/SP1.csv"


def test_downloads_and_saves_raw_bytes_unchanged(tmp_path):
    fetch = FakeFetcher()
    result = download_season("premier_league", FINISHED, tmp_path, fetch=fetch)
    assert result.downloaded
    assert result.path == raw_path(tmp_path, "premier_league", FINISHED)
    assert result.path.read_bytes() == CSV
    assert not list(result.path.parent.glob("*.part"))  # no temporary file left


def test_finished_season_is_not_downloaded_twice(tmp_path):
    fetch = FakeFetcher()
    download_season("premier_league", FINISHED, tmp_path, fetch=fetch)
    again = download_season("premier_league", FINISHED, tmp_path, fetch=fetch)
    assert not again.downloaded
    assert len(fetch.urls) == 1


def test_refresh_forces_download(tmp_path):
    fetch = FakeFetcher()
    download_season("premier_league", FINISHED, tmp_path, fetch=fetch)
    download_season("premier_league", FINISHED, tmp_path, fetch=fetch, refresh=True)
    assert len(fetch.urls) == 2


def test_current_season_is_always_refreshed(tmp_path):
    current = Season(dt.date.today().year)  # starts this year: never finished yet
    fetch = FakeFetcher()
    download_season("laliga", current, tmp_path, fetch=fetch)
    download_season("laliga", current, tmp_path, fetch=fetch)
    assert len(fetch.urls) == 2


def test_rejects_non_csv_content(tmp_path):
    fetch = FakeFetcher(content=b"<html>Not found</html>")
    with pytest.raises(ValueError, match="did not return a match CSV"):
        download_season("laliga", FINISHED, tmp_path, fetch=fetch)
    assert not raw_path(tmp_path, "laliga", FINISHED).exists()


def test_accepts_csv_with_byte_order_mark(tmp_path):
    fetch = FakeFetcher(content=b"\xef\xbb\xbf" + CSV)
    assert download_season("laliga", FINISHED, tmp_path, fetch=fetch).downloaded


def test_download_all_pauses_only_between_real_requests(tmp_path, monkeypatch):
    sleeps = []
    monkeypatch.setattr(download.time, "sleep", sleeps.append)
    seasons = [Season.parse("2018-19"), Season.parse("2019-20")]
    download_all(["laliga"], seasons, tmp_path, fetch=FakeFetcher(), pause_seconds=2)
    assert sleeps == [2]  # two downloads, one pause between them
    sleeps.clear()
    download_all(["laliga"], seasons, tmp_path, fetch=FakeFetcher(), pause_seconds=2)
    assert sleeps == []  # everything cached: no pauses
