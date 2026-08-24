# R1 Adjudication Case

This document presents R1 without recommendation.

## Definition

For each of ATR, range compression and Parkinson volatility, one exact
content-verified recovered historical boundary state is selected before the
eligibility lock. Those numerical values remain identical throughout the
confirmation run. Future point-in-time F1 values use historical F1 definitions
and are classified against the fixed thresholds. No regime refitting or regime
state transition occurs.

`atr_regime=high` therefore means membership in the numerical region historically
classified as high under the selected frozen Generation 1 state.

## Strengths

- literal numerical-region continuity;
- simple, immutable, candidate-independent state;
- exact replay and strong auditability;
- minimal revision propagation;
- low post-freeze discretion;
- distribution shift remains visible rather than normalized away.

## Assumptions and limitations

- one historical boundary snapshot must be justified as the authority;
- absolute thresholds remain the intended scientific meaning;
- future regime occupancy may become extreme;
- rare occurrence may produce unavailable/insufficient evidence;
- fixed scale may become less descriptive of contemporary relative regimes.

Extreme occupancy is not itself invalidity. It may show that the historical
state region rarely recurs. Downstream insufficiency policy must not rewrite
the boundary.

## Identity and initialization

R1 requires feature semantics, selected historical-state, source artifact and
observation-selection identities. Initialization is naturally INIT-B, but the
reviewer must identify which recovered snapshot is constitutive and why.
Additional raw history is unnecessary for regime thresholds, though causal F1
warm-up remains required.

## Adaptation conclusion requested

Does fixed-state application best preserve ADR-0004 mask meaning, and is the
stationarity burden a claim limitation rather than semantic invalidity?
