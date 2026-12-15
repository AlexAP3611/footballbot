"""Download raw CSV files from football-data.co.uk.

Design rules (see docs/decisions/0010-match-data-pipeline.md):

* **Raw files are saved exactly as downloaded** in ``data/raw/``. Cleaning
  happens later, in another step, so we can always re-clean without
  re-downloading.
* **Be a polite client.** The source is a free site run by one person. We
  download each file once, keep it, and only download again when the season is
  still being played or when the user asks (``refresh=True``). We also wait
  between requests and identify ourselves with a clear User-Agent.
* **Never leave half-written files.** We write to a temporary file and rename
  it at the end, so a crash cannot leave a truncated CSV that looks valid.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

import requests

from footballbot import __version__
from footballbot.data.seasons import LEAGUES, Season

logger = logging.getLogger(__name__)

BASE_URL = "https://football-data.co.uk/mmz4281"
USER_AGENT = f"footballbot/{__version__} (+https://github.com/AlexAP3611/footballbot)"
REQUEST_TIMEOUT_SECONDS = 30
PAUSE_BETWEEN_REQUESTS_SECONDS = 2.0

#: Something that takes a URL and returns the file's bytes. In production it
#: is :func:`http_get`; tests pass a fake so they never touch the internet.
Fetcher = Callable[[str], bytes]


def source_url(league: str, season: Season) -> str:
    """URL of one league-season CSV, e.g. ``.../mmz4281/1819/E0.csv``."""
    return f"{BASE_URL}/{season.source_code}/{LEAGUES[league]}.csv"


def raw_path(data_dir: Path, league: str, season: Season) -> Path:
    """Where the raw file is stored locally."""
    return data_dir / "raw" / "football-data" / season.source_code / f"{LEAGUES[league]}.csv"


def http_get(url: str) -> bytes:
    """Download ``url`` and return its bytes, failing loudly on HTTP errors."""
    response = requests.get(
        url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT_SECONDS
    )
    response.raise_for_status()
    return response.content


def looks_like_match_csv(content: bytes) -> bool:
    """Cheap sanity check: the file must start with the ``Div`` column header.

    Protects against saving an HTML error page under a ``.csv`` name.
    """
    return content.lstrip(b"\xef\xbb\xbf").startswith(b"Div,")


@dataclass(frozen=True)
class DownloadResult:
    league: str
    season: Season
    path: Path
    downloaded: bool  # False when an existing local copy was reused


def download_season(
    league: str,
    season: Season,
    data_dir: Path,
    *,
    refresh: bool = False,
    fetch: Fetcher = http_get,
) -> DownloadResult:
    """Make sure the raw CSV for one league-season exists locally."""
    path = raw_path(data_dir, league, season)
    # A finished season never changes, so a local copy is final. The current
    # season gains new matches every week, so it is always re-downloaded.
    if path.exists() and season.is_finished() and not refresh:
        logger.info("Using cached %s", path)
        return DownloadResult(league, season, path, downloaded=False)

    url = source_url(league, season)
    logger.info("Downloading %s", url)
    content = fetch(url)
    if not looks_like_match_csv(content):
        raise ValueError(f"{url} did not return a match CSV (first bytes: {content[:40]!r})")

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".csv.part")
    tmp.write_bytes(content)
    tmp.replace(path)  # atomic on the same filesystem
    return DownloadResult(league, season, path, downloaded=True)


def download_all(
    leagues: Iterable[str],
    seasons: Iterable[Season],
    data_dir: Path,
    *,
    refresh: bool = False,
    fetch: Fetcher = http_get,
    pause_seconds: float = PAUSE_BETWEEN_REQUESTS_SECONDS,
) -> list[DownloadResult]:
    """Download every league-season pair, pausing between real requests."""
    results: list[DownloadResult] = []
    for league in leagues:
        for season in seasons:
            if results and results[-1].downloaded:
                time.sleep(pause_seconds)
            results.append(download_season(league, season, data_dir, refresh=refresh, fetch=fetch))
    return results
