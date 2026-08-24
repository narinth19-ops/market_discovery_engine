# Observation Outcome Authority Trace

Status: **READ-ONLY TRACE COMPLETE — NO SCIENTIFIC MODEL SELECTED**

## Decision boundary

D03b asks: what canonical numerical quantity does one eligible future
observation contribute after D03a selects it and before D05 aggregates it
within a month?

```text
D03a candidate observation selection
  -> D03b observation-level outcome transformation
  -> D05 within-month aggregation
  -> D02 candidate estimand
  -> candidate-level inference
```

D03b owns only the transformation. It does not own selection, monthly
aggregation, estimand, inference, support, or multiplicity.

## Narrow authority chain

| Source | Recovered rule | Classification |
|---|---|---|
| `signals/models.py` | `ForwardOutcome` carries timestamp, float value, positive integer horizon, and optional metadata; value is intentionally generic | HISTORICALLY_PROVEN |
| `signals/forward_return.py` | One implementation computes `(future_close-entry_close)/entry_close` at configurable bar horizon and skips unavailable endpoints | HISTORICALLY_PROVEN |
| `signals/triple_barrier.py` | One implementation emits `-1, 0, 1` from ATR barriers, timeout, and separate trade direction | HISTORICALLY_PROVEN |
| `signals/observation_builder.py` | Events and outcomes join by timestamp; events without an outcome disappear | HISTORICALLY_PROVEN |
| `signals/dataset.py` and `observations/schema.py` | Dataset exports `outcome_value`, `horizon`, direction, timestamps, and metadata, but validation schemas often retain only subsets | HISTORICALLY_PROVEN |
| `statistics/validation/candidate_outcome_extractor.py` | Candidate filtering precedes extraction; generic extractor drops null outcome values | HISTORICALLY_PROVEN |
| streaming/cache validation paths | Walk-forward-transformed masks feed `outcome_value` into historical statistics; no generator identity travels with each value | HISTORICALLY_PROVEN |
| ADR-0001 | Covered timestamps use canonical UTC storage semantics | ADR_NORMATIVE_AUTHORITY |
| ADR-0004 | Direction/mask may not change after exposure; confirmation outcome, horizon, and direction inventory remain deferred | ADR_NORMATIVE_AUTHORITY |
| Current-state/spec descriptions | Main pipeline is described as short-direction 1-ATR/1-ATR, 10-bar triple barrier, explicitly not constitutional | RECONSTRUCTABLE_BUT_NOT_FROZEN |

## Authority conclusion

The repository proves several historical generators and consumers, but not a
single canonical generator/parameter/horizon mapping for every frozen family
member. A column name cannot supply that missing scientific authority.
Confirmation inheritance therefore requires an explicit D03b choice whose
provenance is independent of performance and future outcomes.
