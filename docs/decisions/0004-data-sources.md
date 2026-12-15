# ADR-0004: Data sources and licensing

- **Status:** Accepted for phase 1; xG source still **open**
- **Date:** 2026-12-15

## Context

We need (a) historical results, (b) bookmaker odds to benchmark against, and
later (c) expected goals (xG). The repo is public, so we must respect each
source's terms of use: download for personal use is usually fine,
**redistributing** their data is usually not.

## Options considered

| Source | Gives | Notes |
|--------|-------|-------|
| football-data.co.uk | Results, shots, closing odds from many bookmakers, many seasons, free CSV | De facto standard in academic papers and hobby models. |
| Understat | Match and shot xG for top-5 leagues | No official API; access via scraping libraries. Terms must be checked. |
| FBref | Was the main free xG source | Lost its Opta advanced data in 2026, so no longer reliable for xG. |
| Paid APIs (Opta/Stats Perform, StatsBomb, Sportmonks, API-Football…) | Rich, licensed data | Cost; decide only if free sources fall short. |
| StatsBomb Open Data | Free, licensed event data with xG | Limited competitions/seasons; mostly not current LaLiga/Premier. |

## Decision

- **Phase 1:** football-data.co.uk for results and odds.
- **xG (phase 5):** decide later with a new ADR, after checking terms and
  coverage at that time.
- Data is **downloaded by code, never committed**. The repo contains the
  scripts, not the files.

## Consequences

- Fully reproducible: anyone can clone and re-download.
- If a source changes or disappears, only the data layer changes (see
  architecture.md).
