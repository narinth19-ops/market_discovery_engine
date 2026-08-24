# Feature Producer Authority Trace

## F1 and F2 trace

| dimension | F1 producer and inputs | F2 producer | deterministic historical behavior |
|---|---|---|---|
| ATR regime | `ATRFeature(14)`: true range from high/low/previous close, 14-row rolling mean | `IncrementalWalkForward` + `QuantileBucketFeature` | yes for fixed input bytes, order, code and state |
| range compression | `RangeCompressionRatioFeature(20)`: current high-low divided by 20-row rolling mean range | expanding tertile state | yes |
| Parkinson regime | `ParkinsonVolatilityFeature(20)`: rolling high/low log-range estimator | expanding tertile or explicit artifact state | yes once state path is fixed |
| breakout bucket | `BreakoutStrengthFeature`: `(close - previous_high)/ATR14` | `BreakoutStrengthBucketFeature` fixed intervals | yes |
| PDH bucket | previous UTC daily high, shifted one day; `(close-PDH)/ATR14` | `pd.cut` with `[-inf,-.5,.5,inf]` | yes under fixed timezone/dtype/library semantics |
| PDL bucket | previous UTC daily low, shifted one day; `(close-PDL)/ATR14` | same fixed cuts | yes under same conditions |
| session | prepared observation timestamp hour | `other`, `asia`, `london`, `new_york` intervals | yes for canonical UTC timestamp and traced boundaries |
| weekday | prepared observation timestamp | pandas day-name | yes under fixed UTC and English vocabulary |

The historical S04 validation provenance binds the workflow, source commit,
observation column inventory, and partition hashes. `configs/features.yaml`
fixes the historical feature pipeline sequence. These facts make F1/F2
descriptively exact for the traced run.

## Historical versus confirmation authority

Historical determinism is not F3 authority. Current HEAD contains alternative
session conventions and generic filter paths. Only the provenance-bound
historical path may describe Generation 1. A future confirmation contract must
choose and identity-bind its prospective application rather than follow the
currently imported implementation.

Exact historical F1 definitions: **8/8**.

Exact historical F2 transformations: **8/8**.

Exact prospective F3 rules: **0/8**.
