# Phase 2B-R1 Edge Classification

Classification used only the rules frozen before PnL exposure.

- S1 — Strategy research priority: 8
- S2 — Promising but unstable: 1
- S3 — No strategy evidence: 0
- S4 — Insufficient execution support: 0

## Primary robustness set

- STRAT_G1_0001_V1
- STRAT_G1_0013_V1
- STRAT_G1_0002_V1
- STRAT_G1_0016_V1
- STRAT_G1_0019_V1
- STRAT_G1_0024_V1
- STRAT_G1_0027_V1
- STRAT_G1_0022_V1

All eight are `PRESERVED_EDGE` translations under the frozen historical
sign-and-consistency rule.

## Secondary diagnostic set

- STRAT_G1_0023_V1

This edge is `WEAKENED_EDGE`: aggregate gross economics are positive, but the
EARLY segment is negative, so temporal sign consistency does not satisfy S1.

## Stop and support-review sets

- S3 stop set: empty.
- S4 support-review set: empty.

These categories prioritize later research only. They do not confirm an edge
independently and do not authorize deployment or parameter changes.
