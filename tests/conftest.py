"""Shared test helpers.

All data here is **synthetic** (made up), written to mimic the *format* of
football-data.co.uk files. Tests never download anything: they must be fast,
work offline, and give the same result every time.
"""

import datetime as dt
import itertools

import pytest

# 2018-19 style: no kick-off time, BetBrain ("Bb") averages, no closing odds.
OLD_FORMAT_CSV = (
    "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,BbOU,BbMx>2.5,BbAv>2.5,BbMx<2.5,BbAv<2.5\n"
    "SP1,17/08/2018,Team A,Team B,0,3,A,30,2.10,2.00,1.90,1.80\n"
    "SP1,18/08/2018,Team C,Team D,2,2,D,30,1.70,1.65,2.30,2.20\n"
)

# 2025-26 style: byte order mark, Windows line endings, kick-off time,
# Oddsportal averages, closing odds, Pinnacle missing written as 0, and a
# trailing line of empty fields.
NEW_FORMAT_CSV = (
    "﻿Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR,"
    "Max>2.5,Max<2.5,Avg>2.5,Avg<2.5,PC>2.5,PC<2.5,MaxC>2.5,MaxC<2.5,AvgC>2.5,AvgC<2.5\r\n"
    "E0,15/08/2025,20:00,Team A,Team B,4,2,H,1.60,2.50,1.55,2.40,1.57,2.45,1.62,2.55,1.56,2.42\r\n"
    "E0,16/08/2025,15:00,Nott'm Forest,Team D,1,0,H,2.20,1.75,2.10,1.70,0,0,2.25,1.72,2.15,1.69\r\n"
    ",,,,,,,,,,,,,,,,,\r\n"
)


def full_season_csv(division: str, start_year: int) -> bytes:
    """A complete synthetic season: 20 teams, each pair meets home and away."""
    teams = [f"Team {chr(ord('A') + i)}" for i in range(20)]
    lines = ["Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,Avg>2.5,Avg<2.5"]
    day = dt.date(start_year, 8, 15)
    for i, (home, away) in enumerate(itertools.permutations(teams, 2)):
        date = day + dt.timedelta(days=i // 2)  # spread over the season
        lines.append(f"{division},{date:%d/%m/%Y},{home},{away},{i % 4},{i % 3},H,1.90,1.95")
    return ("\n".join(lines) + "\n").encode()


@pytest.fixture
def old_csv(tmp_path):
    path = tmp_path / "old.csv"
    path.write_text(OLD_FORMAT_CSV, encoding="utf-8")
    return path


@pytest.fixture
def new_csv(tmp_path):
    path = tmp_path / "new.csv"
    path.write_bytes(NEW_FORMAT_CSV.encode("utf-8"))
    return path
