# Phase 3B RED/GREEN Execution Plan

Phase 3B must consume the nine immutable Phase 2B ledgers. It must not rerun
the market simulation.

## Source map

Ledger-only diagnostics:

- cost-grid and analytical break-even calculations;
- annual, half-period, fixed-segment, and rolling-window metrics;
- concentration and winner-removal sensitivity;
- drawdown path, duration, losing streak, and recovery status;
- signal, entry, and exposure-time overlap.

Observation-dependent diagnostics:

- ATR, range-compression, and Parkinson walk-forward regimes;
- session, weekday, and breakout-strength partitions.

These require only the already-bound Phase 2B observation partitions and an
exact signal-timestamp join. Raw bars are not required. No Phase 2B trade may
be regenerated.

## Implementation sequence

1. RED identity tests for all six contract/run identities and exact grid
   decimal parsing.
2. GREEN immutable Phase 3 authority carriers and verifiers.
3. RED ledger-ingress tests: exact schema, nine identities, no missing or
   extra edge, and immutable Phase 2B hash verification.
4. GREEN ledger reader that rejects mutation before calculation.
5. RED/GREEN pure cost, temporal, concentration, path, and overlap evaluators.
6. RED/GREEN observation lineage and prior-year-only regime reconstruction.
7. RED/GREEN evidence-table classification with the frozen precedence.
8. Execute all nine edges as one fixed analysis batch; preserve all results.
9. Verify artifact identities and deterministic replay before interpretation.
10. Run focused strategy/data tests and broader research regression.

Any missing authority, ledger mutation, non-unique observation join,
calculation failure, identity mismatch, or incomplete edge inventory fails the
batch closed. No Phase 3 calculation, historical PnL generation, strategy
adaptation, future confirmation access, or D37 execution is authorized by
Phase 3A.
