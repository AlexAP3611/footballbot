"""The data pipeline: download -> clean -> validate -> store.

Each step is a separate function in its own module, and this file only wires
them together. That way every step can be tested alone, and the order of the
steps is readable in one place (:func:`build_matches`).
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from footballbot.data.clean import clean_season, read_raw_csv
from footballbot.data.download import Fetcher, download_all, http_get
from footballbot.data.seasons import Season
from footballbot.data.validate import validate_matches

logger = logging.getLogger(__name__)

PROCESSED_FILE = Path("processed") / "matches.parquet"


def build_matches(
    leagues: Iterable[str],
    seasons: Iterable[Season],
    data_dir: Path,
    *,
    refresh: bool = False,
    fetch: Fetcher = http_get,
    pause_seconds: float | None = None,
) -> Path:
    """Run the whole pipeline and return the path of the tidy Parquet file."""
    leagues, seasons = list(leagues), sorted(seasons)
    kwargs = {} if pause_seconds is None else {"pause_seconds": pause_seconds}
    downloads = download_all(leagues, seasons, data_dir, refresh=refresh, fetch=fetch, **kwargs)

    tables = [clean_season(read_raw_csv(d.path), d.league, d.season) for d in downloads]
    matches = (
        pd.concat(tables, ignore_index=True)
        .sort_values(["date", "league", "home_team"])
        .reset_index(drop=True)
    )
    for warning in validate_matches(matches):
        logger.warning("Data warning: %s", warning)

    out = data_dir / PROCESSED_FILE
    out.parent.mkdir(parents=True, exist_ok=True)
    # Parquet keeps column types (dates stay dates, integers stay integers),
    # unlike CSV where everything becomes text again.
    matches.to_parquet(out, index=False)
    logger.info("Wrote %d matches to %s", len(matches), out)
    return out


def load_matches(data_dir: Path) -> pd.DataFrame:
    """Read the tidy table built by :func:`build_matches`."""
    path = data_dir / PROCESSED_FILE
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run 'footballbot data build' first.")
    return pd.read_parquet(path)
