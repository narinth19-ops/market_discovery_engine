# Phase 3A Segmentation Contract

Regime diagnostics partition executed trades; they never alter which trades
execute. A trade is owned by the unique bound Phase 2B observation at its exact
signal timestamp.

Frozen diagnostic dimensions:

- `atr_regime`;
- `session`;
- `weekday`;
- `range_compression_regime`;
- `parkinson_volatility_regime`;
- `breakout_strength_bucket`.

Static values come from the immutable observation partitions. Walk-forward
regimes must be reconstructed with the frozen incremental transform using
prior-year state only, including 2015 as training state and 2016–2026 as the
evaluated period. No future-year information may enter a prior-year regime.

Every observed cell is reported. Missing feature values form an explicit
`MISSING` cell. Cells with fewer than 30 trades or fewer than three active
years are flagged as insufficient and remain visible. A missing or non-unique
timestamp join fails closed.

The common `atr_regime=high` predicate may make ATR segmentation degenerate;
it remains as an authority audit rather than being replaced by a new regime.
No PDH/PDL, calendar, or newly derived segmentation may be added in Phase 3B.
