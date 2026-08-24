# F3 Model Comparison

No model is selected.

## Option roles

- P-A/P-B describe scientific behavior.
- P-C is an authority carrier for state chosen under P-A or P-B.
- P-D is the normative ADR/statistical-contract expression of that choice.
- P-E is the fail-closed fallback.

P-C and P-D are required mechanisms, not substitutes for choosing behavior.

## Regime model comparison

| model | meaning/comparability | leakage | adaptation risk | state/identity | unresolved scientific cost |
|---|---|---|---|---|---|
| R1 reuse recovered boundaries | strongest fixed Generation 1 category scale | none from future fitting | low; possible temporal misclassification under drift | one immutable recovered-state authority | assumes historical thresholds remain scientifically meaningful |
| R2 initialize historical, update | starts comparable, then changes scale | causal if prior-only | semantic drift unless update rule is explicitly part of meaning | initial + transition + snapshot identities | mixes fixed and evolving category interpretations |
| R3 refit on pre-confirmation data | current pre-lock calibration | none after sealing | changes thresholds before confirmation | pre-lock dataset and fitted-state authority | chooses calibration population and cutoff |
| R4 frozen prospective past-only update | preserves historical algorithm and causality | low under strict timing | expected prospective evolution, but less fixed comparability | transition contract plus sealed state sequence | chooses initialization and whether current input updates state |
| R5 other | unknown | unknown | unknown | new authority | unsupported without separate rationale |

R1 and R4 remain scientifically plausible. R1 emphasizes invariant category
scale; R4 emphasizes causal application of the historically expanding
algorithm. They imply different confirmation populations and stationarity
assumptions. Repository provenance cannot rank them.

## Candidate adaptation test

- changing predicate tokens or fitting rules after exposure: **CANDIDATE_ADAPTATION**;
- applying a preregistered R4 transition: **EXPECTED_PROSPECTIVE_APPLICATION**;
- applying fixed R1 boundaries: no adaptation, but a scientific stationarity
  assumption;
- switching R1/R4 after observing support or outcomes: **CANDIDATE_ADAPTATION**.

F3 scientific status: **MULTIPLE_MODELS_SCIENTIFICALLY_PLAUSIBLE**.
