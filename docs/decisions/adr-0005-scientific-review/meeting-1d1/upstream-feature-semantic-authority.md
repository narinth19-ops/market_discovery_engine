# Upstream Feature Semantic Authority

Overall state: **FEATURE_SEMANTICS_PARTIALLY_FROZEN** historically and
**UNRESOLVED** for prospective confirmation authority.

| dimension | historical producer evidence | unresolved authority fact | classification |
|---|---|---|---|
| `atr_regime` | incremental prior-state quantiles at 1/3 and 2/3; labels `low_atr/mid_atr/high_atr` | ATR source/version, fitting population, duplicate-boundary and null policy as confirmation contract | FEATURE_SEMANTICS_PARTIALLY_FROZEN |
| `range_compression_regime` | same prior-state quantile mechanism over `range_compression_ratio_20` | source-feature formula/version and training population | FEATURE_SEMANTICS_PARTIALLY_FROZEN |
| `parkinson_volatility_regime` | prior-state quantiles over `parkinson_volatility_20` | source formula/version and possible artifact-state path | FEATURE_SEMANTICS_PARTIALLY_FROZEN |
| `breakout_strength_bucket` | fixed intervals: nonpositive/`Q1`–`Q4`, with right-inclusive boundaries shown in code | exact breakout-strength producer/version, null and floating-point policy | SELECTION_NAME_FROZEN_BUT_FEATURE_SEMANTICS_EXTERNAL |
| `pdh_distance_bucket` | previous daily high, ATR-normalized distance, fixed `-0.5/0.5` cuts | timezone/day boundary, ATR version, resample/null behavior | FEATURE_SEMANTICS_PARTIALLY_FROZEN |
| `pdl_distance_bucket` | previous daily low, ATR-normalized distance, same cuts | timezone/day boundary, ATR version, resample/null behavior | FEATURE_SEMANTICS_PARTIALLY_FROZEN |
| `session` | traced validation normalization plus hour-derived lowercase labels | authoritative UTC/timezone source and competing historical hour conventions | FEATURE_SEMANTICS_UNRESOLVED |
| `weekday` | timestamp day-name derivation | timezone conversion and locale/version assumptions | SELECTION_NAME_FROZEN_BUT_FEATURE_SEMANTICS_EXTERNAL |

## Quantile boundary behavior

Historical code fits tertiles on accumulated prior observations, applies fixed
boundaries with right-inclusive bins, and updates state after transforming the
test year. It contains special handling for non-strict duplicate boundaries.
These facts are reconstructable from the traced commit but are not named as
prospective confirmation scientific authority.

## Why this blocks D03a

Two implementations can agree on every canonical predicate token while
disagreeing on session assignment, learned quantile boundaries, ATR-normalized
distance, or null/dtype handling. Those differences change candidate support
and therefore the scientific sample.

The next authority review must bind source features, temporal fitting order,
boundary inclusion, timezone, normalization, numeric representation, nulls,
unknowns, and failure behavior. It must preserve historical meaning rather than
select whichever current module is convenient.
