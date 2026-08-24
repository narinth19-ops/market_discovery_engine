# Frozen Predicate Feature Inventory

Scope: the eight dimensions actually present in the frozen 374-candidate set.

| dimension | candidate values | source feature | transformation | temporal class | state/timezone need | historical authority |
|---|---|---|---|---|---|---|
| `atr_regime` | `high` | ATR-14 / historical `atr` | expanding prior-observation tertiles; `high→high_atr` alias | FITTED_EXPANDING_FEATURE | prior training state | exact historical algorithm and persisted annual boundaries |
| `range_compression_regime` | `compressed`, `normal`, `expanded` | 20-bar range-compression ratio | expanding prior-observation tertiles | FITTED_EXPANDING_FEATURE | prior training state | exact historical algorithm and persisted annual boundaries |
| `parkinson_volatility_regime` | `low`, `normal`, `high` | 20-bar Parkinson volatility | expanding prior-observation tertiles | FITTED_EXPANDING_FEATURE | prior training state or artifact state | exact historical algorithm and persisted annual boundaries |
| `breakout_strength_bucket` | `Q1`–`Q4` | close beyond previous high divided by ATR-14 | fixed cuts at 0, .25, .50, 1.00 | ROLLING_PAST_ONLY_FEATURE | rolling ATR and previous bar | exact historical F1/F2 code; no fitted state |
| `pdh_distance_bucket` | `below`, `near`, `above` | close minus previous daily high divided by ATR-14 | fixed cuts at -0.5 and 0.5 | ROLLING_PAST_ONLY_FEATURE | prior day, UTC calendar, rolling ATR | exact historical F1/F2 code; no fitted state |
| `pdl_distance_bucket` | `below`, `near`, `above` | close minus previous daily low divided by ATR-14 | fixed cuts at -0.5 and 0.5 | ROLLING_PAST_ONLY_FEATURE | prior day, UTC calendar, rolling ATR | exact historical F1/F2 code; no fitted state |
| `session` | `Asia`, `London`, `NewYork` | timestamp hour | historical 00–08, 08–13, 13–22 UTC buckets plus title/lowercase alias | STATIC_CALENDAR_FEATURE | UTC timestamp | historical path exact; prospective boundaries not approved |
| `weekday` | Monday–Friday | timestamp day name | calendar day-name string | STATIC_CALENDAR_FEATURE | UTC timestamp and locale vocabulary | historical path exact; prospective vocabulary not approved |

All source features can contain missing values through rolling warm-up, absent
prior levels, invalid arithmetic, or input gaps. Candidate filtering historically
treated unmatched categories as false and missing columns as errors, but no
confirmation consequence is yet authorized.

`hour_bucket` and all other supported dimensions are excluded because they do
not occur in this 374-member family.
