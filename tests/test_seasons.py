import datetime as dt

import pytest

from footballbot.data.seasons import Season


@pytest.mark.parametrize("text", ["2018-19", "1819"])
def test_parse_both_spellings(text):
    season = Season.parse(text)
    assert season.label == "2018-19"
    assert season.source_code == "1819"


@pytest.mark.parametrize("text", ["2018-20", "18-19", "abcd", "1820"])
def test_parse_rejects_invalid(text):
    with pytest.raises(ValueError):
        Season.parse(text)


def test_century_rollover():
    assert Season.parse("2099-00").source_code == "9900"


def test_is_finished():
    season = Season.parse("2025-26")
    assert not season.is_finished(dt.date(2026, 5, 31))
    assert season.is_finished(dt.date(2026, 8, 1))
