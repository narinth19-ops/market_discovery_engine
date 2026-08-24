# Semantic Continuity and Counterfactual Review

## Outcome-independent replay test

Given identical historical inputs and the exact historical state:

- R1: **EXACT_REPLAY_COMPATIBLE** for the boundary state it freezes;
- R4-A: **REPLAY_COMPATIBLE_UNDER_INITIAL_STATE** and historical transition
  schedule; later prospective classifications intentionally evolve;
- R4-B/C: **NOT_DETERMINABLE** until lookback/schedule are specified.

## Structural-doubling counterfactual

If future volatility doubles:

- under R1, `atr_regime=high` means above the frozen historical numerical
  threshold and may describe most future observations;
- under R4, it means high relative to the evolving past-only distribution and
  tends to retain relative-rank semantics.

For range compression, R1 preserves absolute historical compression-ratio
boundaries while R4 preserves relative historical-rule tertiles. For Parkinson
volatility, R1 preserves absolute historical estimator boundaries while R4
preserves relative state-conditioned regimes.

## Claim interpretation

R1 more directly answers whether the exact historical numerical market-state
candidate survives. R4 more directly answers whether the historically used
relative transformation rule continues to identify a persistent conditional
pattern.

Neither claim is intrinsically more correct. ADR-0004 does not specify which is
the intended independent-confirmation claim. Selecting based on occupancy,
support, power or expected confirmations is prohibited.

Candidate adaptation remains **UNRESOLVED AT MODEL INTERPRETATION LEVEL**. A
model frozen before exposure is not operational adaptation; the unresolved
question is whether R4 constitutes semantic change relative to ADR-0004.
