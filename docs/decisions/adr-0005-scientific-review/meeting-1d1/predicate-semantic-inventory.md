# Predicate Semantic Inventory

Scope: exact 374-member S04 cohort. Outcome fields were not used to construct
this inventory.

## Dimensions actually present

| dimension | values present in 374 | historical equality token | upstream derived | evidence classification |
|---|---|---|---|---|
| `atr_regime` | `high` | normalized to `high_atr`, then exact equality | yes, prior-state ATR tertiles | PARTIALLY_PROVEN |
| `breakout_strength_bucket` | `Q1`, `Q2`, `Q3`, `Q4` | exact string equality | yes, breakout strength thresholds | PARTIALLY_PROVEN |
| `parkinson_volatility_regime` | `low`, `normal`, `high` | exact string equality | yes, prior-state tertiles | PARTIALLY_PROVEN |
| `pdh_distance_bucket` | `below`, `near`, `above` | exact string equality | yes, previous-day high distance divided by ATR | PARTIALLY_PROVEN |
| `pdl_distance_bucket` | `below`, `near`, `above` | exact string equality | yes, previous-day low distance divided by ATR | PARTIALLY_PROVEN |
| `range_compression_regime` | `compressed`, `normal`, `expanded` | exact string equality | yes, prior-state tertiles | PARTIALLY_PROVEN |
| `session` | `Asia`, `London`, `NewYork` | normalized to lowercase historical labels, then exact equality | yes, timestamp-hour partition | PARTIALLY_PROVEN |
| `weekday` | Monday–Friday | exact string equality | yes, timestamp day name | PARTIALLY_PROVEN |

`hour_bucket` and other seasonality fields occur in broader candidate/config
infrastructure but do not occur in the frozen 374 names.

## Shared predicate behavior

- Every canonical name parses to unique `key=value` predicates.
- Candidate membership uses conjunction across all predicates.
- The historical streaming validation path uses pandas equality.
- Missing feature columns fail by exception.
- Null comparison normally produces non-selection, but nullable dtype behavior
  is not an accepted confirmation contract.
- No candidate syntax contains range, inequality, negation, direction, signal
  name, horizon, or outcome filters.
- Canonical predicate order does not affect conjunction, but does affect stable
  serialization.

## Historical-change and ambiguity findings

Repository history contains more than one session boundary convention and more
than one generic filtering path. The traced S04 validation path is identifiable
through its workflow commit and provenance, but current implementation alone is
not normative confirmation authority. Upstream feature algorithms and library
dtype behavior can change selected rows even when the name is unchanged.

For each of the eight dimensions, the candidate name uniquely determines its
predicate token. For none of the eight does the name alone bind the complete
future feature producer/version.

## Counts

- exact canonical-name to predicate-set mappings: **374/374**;
- ambiguous predicate-token mappings: **0/374**;
- missing predicate-token mappings: **0/374**;
- dimensions present: **8**.
