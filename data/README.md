# data/

Local data lives here but is **not committed** to Git (see `.gitignore`).

| Folder        | Contents                                              |
|---------------|-------------------------------------------------------|
| `raw/`        | Files exactly as downloaded from the source. Never edited by hand. |
| `interim/`    | Intermediate, partially cleaned data.                 |
| `processed/`  | Final tables the models read.                         |

Why not commit data? Size, and licensing: most sources allow personal use but
not redistribution. Each source is documented in ADR-0004 and the code
downloads it reproducibly:

```bash
uv run footballbot data build            # all leagues, seasons 2018-19 to 2025-26
uv run footballbot data build --league laliga --season 2026-27
```

The result is `processed/matches.parquet`, one row per match. Its columns are
described in `src/footballbot/data/clean.py` (`TIDY_COLUMNS`) and the design in
[ADR-0010](../docs/decisions/0010-match-data-pipeline.md).
