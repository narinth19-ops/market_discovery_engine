# Regime Threshold Application Review

## Common facts

ATR, range compression and Parkinson volatility share an expanding,
prior-observation tertile algorithm historically. Exact annual historical state
is recovered. All acceptable prospective models must use one common state per
dimension across 374 candidates and may not inspect candidate outcomes.

## Initialization alternatives

| option | permitted information | scientific meaning | status |
|---|---|---|---|
| INIT-A pre-eligibility raw market data only | content-identified source strictly before eligibility start | new causal calibration | scientifically plausible, cutoff open |
| INIT-B recovered Generation 1 state | historical feature state, no outcomes needed for fitting | preserves historical category scale/state | scientifically plausible |
| INIT-C content-identified pre-confirmation dataset | explicit sealed calibration population | reproducible new calibration | scientifically plausible, requires custody |
| INIT-D recovered state plus later pre-lock market data | combined historical and pre-lock state | continued expanding history | scientifically plausible, transition/cutoff open |

Historical market input is not itself prohibited outcome evidence. Its use must
be justified and frozen; candidate outcome statistics must not select among
these options.

## Self-influence

- regime threshold state: **MUST_USE_PRIOR_STATE_ONLY** for the observation
  being classified under the historical expanding algorithm;
- ATR/range/Parkinson point value: current completed bar inputs are
  **SELF_INPUT_IS_PART_OF_FEATURE_DEFINITION** when available at the declared
  classification time;
- state update with the current observation must occur after its category is
  assigned if R4 is chosen.

## Finding

Exact state availability does not choose reuse or updating. Regime threshold
model remains **NO_MODEL_SELECTED** pending outcome-independent scientific
comparison.
