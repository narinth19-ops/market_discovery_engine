# Data Model and Contracts

## Price-bar Contract

`docs/data_contract.md` defines the durable price-bar fields:

| Field | Contract |
|---|---|
| `symbol` | Required text |
| `timeframe` | Required text |
| `timestamp` | Required UTC timestamp |
| `open`, `high`, `low`, `close` | Required doubles |
| `volume` | Optional double |
| `source` | Required text |
| `ingested_at` | Required UTC timestamp |

Bar identity is `(symbol, timeframe, timestamp)`. High must be at least open,
close, and low; low must be no greater than open or close. Missing bars are
recorded rather than silently deleted. Every row retains provenance through
`source`.

## DuckDB Model

`database/sql/schema.sql` defines:

### `dataset`

Catalog fields: integer ID, symbol, timeframe, source, timezone, first/last
bar, row count, and creation time. `first_bar` and `last_bar` are
timezone-naive DuckDB `TIMESTAMP` values whose wall-clock fields represent UTC.

### `price_bar`

Canonical price-bar fields matching the data contract. The table schema does
not declare a uniqueness constraint even though the documentation requires
unique bar identity. `timestamp` is a timezone-naive DuckDB `TIMESTAMP` whose
wall-clock fields represent UTC.

Application-supplied aware market timestamps are converted to UTC and stripped
of timezone metadata exactly once at the DuckDB insertion boundary. Already
naive values are treated as canonical UTC. Repository readers do not apply a
second conversion. See
[ADR-0001](../decisions/ADR-0001-canonical-utc-timestamp-storage.md).

This contract currently covers `price_bar.timestamp`, `dataset.first_bar`, and
`dataset.last_bar`. It does not declare database-generated audit timestamps,
research-run timestamps, standalone direct SQL import paths, or historical
rows compliant without separate evidence.

### `research_run`

Run ID, research-question ID, module, start/finish timestamps, status, and
notes. The inspected table is empty.

At inspection time `price_bar` contained 9,668 XAUUSD 1h rows from two
differently spelled TwelveData source identifiers. `dataset` was empty. See
[12_CURRENT_STATE.md](12_CURRENT_STATE.md).

## HistData Annual Source Frame

The primary discovery loader expects semicolon-delimited, headerless annual
files with:

```text
timestamp, open, high, low, close, volume
```

The loader assigns column names, parses timestamp, and uses timestamp as the
index before feature construction. The active research loader produces a
timezone-naive `DatetimeIndex`. This is distinct from the DuckDB insertion
contract.

## Observation Model

Annual Parquet observation files contain 47 columns. They combine:

Observation DataFrames and the current annual Parquet files use
timezone-naive timestamp values. They are consumed without timezone conversion
by the annual cache repository and statistical pipeline. ADR-0001 does not
migrate, reinterpret, or declare these files equivalent to DuckDB storage.

### Core event identity

- `timestamp`
- `signal_name`
- `direction`

### Outcome

- `outcome_value`
- `horizon`
- `event_metadata`
- `outcome_metadata`

### Event and market state

- `breakout_level`
- `atr`
- `session`
- `weekday`
- `atr_regime`
- `breakout_strength`
- `breakout_strength_bucket`
- `range_compression_ratio_20`
- `parkinson_volatility_20`

### Previous-day price location

- previous-day high/low;
- ATR-normalized distance from high/low;
- PDH/PDL distance buckets;
- sweep and recovery distance values and buckets;
- previous-day high/low rejection flags.

### Flattened outcome metadata

- outcome type;
- entry price;
- outcome ATR;
- take-profit and stop-loss values;
- exit reason;
- bars held;
- trade direction;
- TP and SL multiples.

### Calendar context

- hour of day and hour bucket;
- day of month;
- week of month;
- month.

Schema subsets in `src/research/observations/schema.py` define the columns
needed for statistical validation and expansion so readers can avoid loading
all 47 columns.

## Candidate Model

A candidate is a deterministic name plus a mapping of dimension predicates.
Serialized names join sorted/constructed `dimension=value` tokens with `__`.
Examples in artifacts include:

```text
atr_regime=high__breakout_strength_bucket=Q4
```

Candidate configuration distinguishes base filters from generated dimensions.
Candidate identity is used as the join key across fold, ranking, statistical,
stability, survival, selection, and registry artifacts.

## Fold and Aggregate Models

A walk-forward fold records outcome summary, training interval, test year,
quantile boundaries, and candidate. Ranking aggregates folds into years
tested, trades, profit factors, mean R, profitable years, consistency, and
robustness.

Statistical validation adds sample size, mean return, effect size, power,
p-values, FDR fields, and significance. Stability adds fold distribution and
reliability. Registry rows join historical, forward, statistical, stability,
and survival evidence.

## Boundary Model

Boundary JSON contains feature name, quantile probabilities, numeric
boundaries, and training years. `ArtifactQuantileState` consumes stored
boundaries; `WalkForwardQuantileState` derives them incrementally.

## Data Lifecycle

```text
provider archive/download
  -> extracted/monthly CSV
  -> annual CSV
  -> canonical feature frame
  -> annual observation Parquet
  -> CSV/JSON/Markdown research artifacts
```

`data/raw`, `downloads`, `unzipped`, `backups`, `checkpoints`, and `cache` have
active evidence. `bronze`, `silver`, and `gold` are empty and have no evidenced
runtime role.

## Contract Gaps

The repository lacks:

- a human-readable 47-column observation contract;
- schema versions and migrations;
- artifact schemas beyond headers/code;
- a cache invalidation policy;
- a data-retention or licensing policy;
- enforced UTC behavior for the annual CSV loader;
- consistent datasource naming.
