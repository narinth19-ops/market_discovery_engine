# Market Discovery Engine

## Data Contract v1

### PRICE BAR

Every price bar MUST contain

| Column | Type | Required |
|----------|--------|-----------|
| symbol | TEXT | YES |
| timeframe | TEXT | YES |
| timestamp | TIMESTAMP UTC | YES |
| open | DOUBLE | YES |
| high | DOUBLE | YES |
| low | DOUBLE | YES |
| close | DOUBLE | YES |
| volume | DOUBLE | OPTIONAL |
| source | TEXT | YES |
| ingested_at | TIMESTAMP UTC | YES |

---

Rules

timestamp

- Market-data timestamps represent UTC instants.
- Application-supplied timezone-aware values MUST be converted to UTC before
  insertion into a timezone-naive DuckDB `TIMESTAMP` column.
- DuckDB stores the corresponding timezone-naive UTC wall-clock value.
- Application-supplied timezone-naive values are treated as already canonical
  UTC and remain unchanged.
- Canonicalization MUST occur exactly once at the DuckDB insertion boundary.
- Repository readers and downstream layers MUST NOT apply local-time
  compensation.
- DuckDB session timezone and host timezone MUST NOT change the persisted
  value.

The currently covered DuckDB market-data columns are:

- `price_bar.timestamp`;
- `dataset.first_bar`;
- `dataset.last_bar`.

Database-generated audit timestamps, research-run timestamps, annual
observation Parquet timestamps, and historical-row repair are outside this
contract decision. See
[ADR-0001](decisions/ADR-0001-canonical-utc-timestamp-storage.md).

OHLC

high >= open

high >= close

high >= low

low <= open

low <= close

Duplicates

(symbol,timeframe,timestamp)

must be unique

Timezone

UTC only

Missing bars

Never deleted

Gap is recorded

Source

Every row must know where it came from.
