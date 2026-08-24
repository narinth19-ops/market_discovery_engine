# Direction Reconstruction Feasibility

`DIRECTION_INVENTORY`: **EXACTLY_RECONSTRUCTABLE**

`DIRECTION_PROVENANCE`: **FULLY_PROVABLE**

## Direction sources examined

- the immutable Generation 1 `focused_validated_edge_report.csv`;
- its validation provenance sidecar;
- the Generation 2 temporal-stability preregistration R3 contract;
- the R3 input inventory and authoritative source contract;
- the S01/S07 `reference_direction` schemas;
- ADR-0004;
- candidate syntax and confirmation manifest code.

Candidate syntax and confirmation manifest membership contain no direction.
The decisive historical source is the frozen Generation 1 validation field
`mean_return`, used under an explicit preregistered rule.

## Historical derivation rule

The Generation 2 temporal-stability preregistration states that reference
direction is the sign of frozen validation `mean_return`. Its machine-readable
R3 contract resolves:

- finite value greater than zero → `1`;
- finite value less than zero → `-1`;
- positive/negative zero, null, NaN, and positive/negative infinity → `null`.

The same contract retains null-direction candidates and assigns the temporal
study's insufficient-evidence state. That downstream classification is not a
confirmation disposition and is not adopted here.

## Frozen source and timing provenance

The R3 input inventory names `focused_validated_edge_report.csv` as the required
“cohort and reference direction” input and binds it by artifact content SHA-256
`940c9feb9d3224f7bc1055dead2c42d71bbb990334f92683a145bd5322224a2a`.
The source registry also classifies S04 as persisted, immutable physical input
included in scientific and run identities.

Filesystem/repository chronology supports this order:

1. focused validation artifact: 2026-07-27;
2. completed Generation 2 R3 preregistration contract: 2026-07-30;
3. ADR-0004 acceptance: 2026-08-01;
4. confirmation manifest boundary introduced: 2026-08-17.

Thus direction was outcome-derived from Generation 1 evidence, and its explicit
derivation rule was frozen before ADR-0004 and before the confirmation manifest
implementation. This proves historical provenance, not confirmation authority.

## Read-only 374 coverage check

The check selected only the 374 rows already marked as the frozen historical
cohort and applied the preregistered sign/null rule. It did not rank candidates,
inspect future data, or expose outcome magnitudes.

| result | count |
|---|---:|
| cohort rows | 374 |
| direction `1` | 374 |
| direction `-1` | 0 |
| zero | 0 |
| unavailable/non-finite | 0 |
| duplicate candidate names | 0 |

Every historical canonical name therefore receives exactly one reproducible
historical direction. There are no observed zero, null, missing, tie, or
duplicate cases under the frozen rule.

## Remaining authority blocker

The inventory cannot yet be keyed to opaque confirmation SHA identities because
that mapping is unavailable. Scientific authority must also decide whether
ADR-0004's prohibition on changing candidate direction incorporates this
pre-existing T1-derived/T2-frozen mapping. Materializing the direction values
before that interpretation would improperly bootstrap authority.

Historical direction outcome-derived: **YES**.
