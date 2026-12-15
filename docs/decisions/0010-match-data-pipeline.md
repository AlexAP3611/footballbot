# ADR-0010: Match data pipeline (phase 1)

- **Status:** Proposed
- **Date:** 2026-12-15

## Context

Phase 1 of the [roadmap](../roadmap.md) needs a reproducible way to get
historical results and over/under odds for LaLiga and the Premier League from
football-data.co.uk ([ADR-0004](0004-data-sources.md)). Inspecting the source
showed several facts that shape the design:

1. **Only the 2.5 goals line has odds.** The files contain over/under 2.5 odds
   but no 1.5 or 3.5 odds.
2. **Columns change over time.** Up to 2018-19 the market average and maximum
   come from one aggregator (`BbAv`, `BbMx`); from 2019-20 from another
   (`Avg`, `Max`). **Closing odds** (`AvgC`, `MaxC`, `PC`…) only exist from
   2019-20. Expected goals (`HxG`, `AxG`) appear from 2026-27.
3. **Pinnacle odds are unreliable from 23 July 2025** (stated by the source):
   about half of the 2025-26 matches have no Pinnacle price (written as `0`),
   and Pinnacle is gone from the 2026-27 files.
4. **Format quirks:** day-first dates, a byte order mark in recent files,
   Windows line endings, trailing empty rows.
5. **Terms of use:** the data is free and "intended for private individuals",
   "for the purposes of league match prediction only", and not for commercial
   products or AI training. Their robots.txt welcomes ordinary clients and
   blocks AI crawlers.

## Options considered

- **Storage format:** CSV (readable, but loses types: dates become text) vs
  **Parquet** (keeps types, compact, standard in data engineering) vs a
  database such as SQLite or DuckDB (more power than we need now).
- **Validation:** hand-written checks vs a library such as `pandera` or Great
  Expectations. Libraries are the professional choice at scale; for ~20
  columns, plain functions are easier to read and learn from, and can be
  migrated later.
- **HTTP client:** standard library `urllib` vs `requests` (de facto standard,
  simpler error handling) vs `httpx` (async, not needed here).

## Decision

- **Pipeline steps:** download → clean → validate → store, one module each in
  `footballbot.data`, wired together in `pipeline.py`. Command:
  `footballbot data build`.
- **Raw files** are saved byte-for-byte in `data/raw/football-data/<season>/`.
  A **finished season is downloaded once** and reused; the season in progress
  is downloaded again on each build; `--refresh` forces a new download.
  Requests are spaced 2 seconds apart and send a User-Agent naming the project.
- **Tidy table** `data/processed/matches.parquet`: one row per match with
  fixed columns (see `TIDY_COLUMNS` in `clean.py`), the same for every season.
  Columns that a season lacks are empty (missing), never invented.
- **Odds kept:** over/under 2.5 market average and maximum (pre-closing and
  closing) and Pinnacle closing. Odds `<= 1.0` are stored as missing.
- **Default seasons:** 2018-19 to 2025-26 (8 seasons, all finished). Any
  season can be passed with `--season`.
- **Validation** with two levels: *errors* stop the pipeline (missing scores,
  duplicates, impossible values, a finished season without 380 matches);
  *warnings* are logged (an implausible bookmaker margin).
- **Libraries:** pandas, pyarrow (Parquet), requests.

## Consequences

- The market benchmark of [ADR-0006](0006-evaluation.md) is only possible on
  the **2.5 line**. Lines 1.5 and 3.5 will be evaluated with log-loss, Brier
  and calibration, without a market comparison, unless a new odds source is
  added (new ADR).
- **Closing** odds exist only from 2019-20. 2018-19 can still be compared
  against pre-closing odds, or used only for training.
- The benchmark should use the **market average closing** odds, not Pinnacle,
  because Pinnacle is unreliable from July 2025. (To be confirmed in the
  phase 3 ADR.)
- The source now publishes xG for the current season. This is an input for
  the phase 5 xG decision, not a decision.
- Our use (a personal, non-commercial prediction project, a few dozen polite
  requests) fits the source's stated purpose. The repo ships code, never data,
  and anyone running it downloads the files for their own use.
- Team names are kept as the source spells them ("Nott'm Forest"). Joining
  another source later (e.g. xG) will need a name-mapping table.
