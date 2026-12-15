# 02. Getting the data: a reproducible data pipeline

## Goal

Turn eight seasons of LaLiga and Premier League results and odds, published as
CSV files on football-data.co.uk, into **one clean table** that the model can
trust, with a single command:

```bash
uv run footballbot data build
```

Decision record: [ADR-0010](../decisions/0010-match-data-pipeline.md).

## Concepts

### What is a data pipeline?

A sequence of steps where the output of one step is the input of the next,
like an assembly line:

```
 football-data.co.uk ──download──▶ data/raw/ ──clean──▶ tidy table ──validate──▶ data/processed/matches.parquet
```

Each step lives in its own file in `src/footballbot/data/`:

| Step | File | Does | Does NOT |
|------|------|------|----------|
| Vocabulary | `seasons.py` | Names of leagues and seasons, and their codes at the source. | Touch files or the internet. |
| Download | `download.py` | Fetch the CSV files and save them untouched. | Change their content. |
| Clean | `clean.py` | Rename, convert types, build the tidy table. | Download anything. |
| Validate | `validate.py` | Check the table makes sense. | Fix data silently. |
| Pipeline | `pipeline.py` | Call the steps in order and save the result. | Contain logic of its own. |

Why split it? Each step can be understood, tested and replaced alone. If the
source changes its format, only `clean.py` changes.

### Raw vs processed data

We **never edit downloaded files**. They go to `data/raw/` exactly as they
arrived. All fixes happen in code. So if we find a bug in cleaning, we fix the
code and rebuild, and we can always explain where every number came from. This
is the standard "raw data is immutable" rule.

### Tidy data

A table is *tidy* (Hadley Wickham, 2014) when:

1. each **row** is one observation (one match),
2. each **column** is one variable (home goals, over 2.5 average odds…),
3. each **cell** holds one value.

The raw files have 100+ columns whose names change between seasons. Our tidy
table has 21 fixed columns (`TIDY_COLUMNS` in `clean.py` documents each).

### pandas in one minute

[pandas](https://pandas.pydata.org/) is the standard Python library for tables.

- A **DataFrame** is a table; a **Series** is one column.
- `pd.read_csv(...)` reads a CSV into a DataFrame.
- `df["home_goals"]` selects a column; `df.loc[0, "home_goals"]` one cell.
- Operations apply to whole columns at once: `df["home_goals"] + df["away_goals"]`
  adds every row without a loop ("vectorised").
- Missing values are shown as `NaN` or `<NA>`.

### Data types

Computers store `"3"` (text) and `3` (number) differently, and you cannot add
text. We read every raw column as **text** first (`dtype=str`) and convert each
one explicitly: dates with `pd.to_datetime`, goals with `pd.to_numeric`. This
avoids pandas guessing wrong in silence.

`Int64` (capital I) is an integer type that allows missing values; plain
`int64` does not.

### Parquet

CSV stores everything as text, so when you read it back, dates are strings
again. **Parquet** stores the type of each column, is compressed, and is the
standard file format in data engineering. You cannot open it in a text editor;
use `pandas.read_parquet` (or `footballbot.data.pipeline.load_matches`).

### Testing without the internet

Tests must be fast, work offline and always give the same result. So the
download function takes a `fetch` argument: in real use it is `http_get`
(which uses the internet), in tests it is a fake that returns fixed bytes. This
technique is called **dependency injection**. The test files in `tests/` use
small **synthetic** (made-up) CSVs that copy the *format* of the real ones.

## What we did

1. `footballbot data build` reads the chosen leagues and seasons.
2. For each league-season, `download.py` checks `data/raw/football-data/1819/SP1.csv`.
   If the season is finished and the file exists, it reuses it; otherwise it
   downloads it, checks it starts with `Div,` (to avoid saving an HTML error
   page), and saves it.
3. `clean.py` reads each file and maps it to the tidy columns.
4. All seasons are stacked into one table, sorted by date.
5. `validate.py` checks it. Errors stop the build; warnings are printed.
6. The table is saved to `data/processed/matches.parquet`.

## Design problems

### 1. The columns change over the years

The 2018-19 files call the market average `BbAv>2.5`; from 2019-20 it is
`Avg>2.5`. Closing odds (`AvgC>2.5`) do not exist before 2019-20.

**Solution:** a mapping table, `SOURCE_COLUMNS`, lists for each tidy column the
raw names that can hold it, in order of preference. The first one present
wins; if none is present the column is left empty. Adding support for a new
name is one line, not new logic. We never "fill in" closing odds for 2018-19
with something else: a missing value is honest, an invented one is a bug.

### 2. Dates: 10/08/2018 is 10 August, not 8 October

The source writes day first (European style). Older files even used two-digit
years (`10/08/18`). `pd.to_datetime(..., dayfirst=True, format="mixed")` handles
both. A test checks that `17/08/2018` becomes 17 August.

### 3. Invisible characters at the start of the file

Recent files start with a **byte order mark** (BOM), an invisible marker some
programs (like Excel) add. Read naively, the first column is called
`"﻿Div"` instead of `"Div"`, and lookups fail. Decoding with `utf-8-sig`
removes it. A few very old files are not UTF-8 at all, so we fall back to
`latin-1`.

### 4. "0" does not mean odds of zero

In 2025-26 the source writes `0` when it has no Pinnacle price. Decimal odds
are always above 1.0 (odds of 1.0 would mean "you only get your stake back"),
so anything `<= 1` is stored as missing.

### 5. How do we know the data is right?

The validator checks things that must always be true:

- every match has a date, teams and a score;
- no match appears twice, and a team never plays itself;
- goals are between 0 and 15;
- dates fall inside their season;
- a finished season has exactly **380 matches** (20 teams × 19 opponents × 2);
- the bookmaker **margin** is plausible: `1/over + 1/under` should be a little
  above 1 (around 1.05). Far outside means stale or corrupted prices.

It collects *all* problems and reports them together. When we ran it on the
real files it found two real issues immediately: Pinnacle's `0` prices (fixed
in cleaning, problem 4) and two 2018-19 matches whose averages add up to 1.28.
The second one is a genuine quirk of the source, not a bug of ours, so margin
problems are **warnings**, not errors. This "errors vs warnings" split is how
data quality tools such as Great Expectations or pandera work.

### 6. Being a good guest of the source

football-data.co.uk is free and run by one person. Their terms say the data is
for private individuals and for match prediction. So:

- we download each finished season **once** and keep it;
- we wait 2 seconds between requests;
- we send a User-Agent that says who we are;
- we **never commit the data**: the repository holds the code, and each person
  downloads the files for their own use.

### 7. Half-written files

If the program crashes mid-download, a half-written CSV would look valid next
time and be reused forever. So we write to `SP1.csv.part` and rename it to
`SP1.csv` only at the end. Renaming is *atomic*: the file is either complete
or absent.

### 8. Which odds will we compare against?

The repo keeps several odds columns, but phase 3 needs one benchmark. Two
facts from the data narrow the choice: only the **2.5 line** has odds, and
Pinnacle (usually the sharpest bookmaker) became unreliable in July 2025. So
the **market average closing** odds are the natural benchmark. ADR-0010 records
this; phase 3 will confirm it.

## What the data looks like

| Season | Matches per league | Pre-closing O/U 2.5 | Closing O/U 2.5 | Pinnacle closing | xG |
|--------|--------------------|---------------------|-----------------|------------------|----|
| 2018-19 | 380 | yes | no | no | no |
| 2019-20 to 2024-25 | 380 | yes | yes | yes | no |
| 2025-26 | 380 | yes | yes | about half | no |
| 2026-27 (in progress) | growing | yes | yes | no | yes |

## Try it yourself

1. Run `uv run footballbot data build` and look at `data/raw/`. Open a CSV in
   a spreadsheet program and find the columns `AvgC>2.5` and `AvgC<2.5`.
2. In Python:
   ```python
   from pathlib import Path
   from footballbot.data.pipeline import load_matches

   m = load_matches(Path("data"))
   m.groupby("league")["total_goals"].mean()
   (m["total_goals"] > 2.5).mean()  # share of matches with 3+ goals
   ```
   Which league has more goals? How often does "over 2.5" happen?
3. Compute the bookmaker margin: `1 / m["over25_avg_close"] + 1 / m["under25_avg_close"]`.
   What is its average?
4. Break a test on purpose: in `tests/conftest.py`, change `17/08/2018` to
   `08/17/2018` and run `uv run pytest`. Read the error.
