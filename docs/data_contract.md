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

- UTC only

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
