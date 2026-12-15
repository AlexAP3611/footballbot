"""Seasons and leagues: the small vocabulary the rest of the data layer uses.

A football season crosses two calendar years (August to May), so we name it
``"2018-19"``. football-data.co.uk names the same season ``"1819"`` in its URLs.
Keeping that translation in one place means no other module needs to know the
source's naming habits.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

#: Our league names mapped to football-data.co.uk division codes.
LEAGUES: dict[str, str] = {
    "premier_league": "E0",
    "laliga": "SP1",
}

#: Seasons agreed for phase 1 (see docs/decisions/0010-match-data-pipeline.md).
DEFAULT_SEASONS: tuple[str, ...] = (
    "2018-19",
    "2019-20",
    "2020-21",
    "2021-22",
    "2022-23",
    "2023-24",
    "2024-25",
    "2025-26",
)

#: A season is treated as finished from this day of its second calendar year.
#: Top-flight seasons end in May; August 1st leaves margin for late fixtures
#: (e.g. 2019-20, which finished in late July 2020 because of COVID-19).
SEASON_END_MONTH_DAY = (8, 1)


@dataclass(frozen=True, order=True)
class Season:
    """A football season such as 2018-19."""

    start_year: int

    @classmethod
    def parse(cls, text: str) -> Season:
        """Build a Season from ``"2018-19"`` (ours) or ``"1819"`` (the source's)."""
        text = text.strip()
        if len(text) == 7 and text[4] == "-":
            start, end = int(text[:4]), int(text[5:])
        elif len(text) == 4 and text.isdigit():
            start, end = 2000 + int(text[:2]), int(text[2:])
        else:
            raise ValueError(f"Season must look like '2018-19' or '1819', got {text!r}")
        if (start + 1) % 100 != end:
            raise ValueError(f"Season years must be consecutive, got {text!r}")
        return cls(start)

    @property
    def label(self) -> str:
        """Human/tidy-table name, e.g. ``"2018-19"``."""
        return f"{self.start_year}-{(self.start_year + 1) % 100:02d}"

    @property
    def source_code(self) -> str:
        """football-data.co.uk code, e.g. ``"1819"``."""
        return f"{self.start_year % 100:02d}{(self.start_year + 1) % 100:02d}"

    def is_finished(self, today: dt.date | None = None) -> bool:
        """True once the season is over, so its file will no longer change."""
        today = today or dt.date.today()
        month, day = SEASON_END_MONTH_DAY
        return today >= dt.date(self.start_year + 1, month, day)

    def __str__(self) -> str:
        return self.label
