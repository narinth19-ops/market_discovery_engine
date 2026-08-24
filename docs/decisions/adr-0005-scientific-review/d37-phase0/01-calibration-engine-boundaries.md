# D37 Phase 0 — Calibration engine boundaries

Status: **IMPLEMENTATION BOUNDARIES SELECTED**

Calibration tooling belongs under `research.statistics`, separate from
confirmation reporting/runtime. The boundaries are:

1. `self_normalized_mean`: deterministic statistic over an explicit calendar
   lattice; unsupported months are explicit `None` values mapped only to zero
   estimating-score contributions.
2. Brownian reference-law evaluator: fixed mathematical survival law with
   certified numerical bounds; not yet implemented.
3. `d37_validation` synthetic DGP and support generators: outcome-independent,
   design-identified validation inputs; not yet implemented.
4. validation-only RNG: deterministic stream from protocol, design and shard
   identities.
5. streaming calibration runner: chunked counters only; not yet implemented.
6. exact-binomial gate: exact one-sided Clopper–Pearson upper bound using
   confidence `1-0.01/M`.
7. result artifacts: aggregate counts, bounds, identities and failures; raw
   paths are diagnostic-only and never required for acceptance.

The statistic core, RNG and exact-binomial primitive are implemented and tested.
No p-value evaluator, synthetic DGP runner, confirmation evaluator or Holm
implementation has been created.

## Statistic contract

For explicit lattice length `T`, the core computes the frozen `Ubar`, centered
cumulative sums, `V` and `SN`. Non-finite supported scores are rejected;
non-positive or non-finite normalization is non-evaluable and cannot emit a
favorable statistic. Deterministic replay and gap preservation are tested.
