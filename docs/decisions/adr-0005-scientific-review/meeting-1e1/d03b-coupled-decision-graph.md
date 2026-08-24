# D03b Coupled Decision Graph and Ownership

```text
D03a eligible occurrence (frozen; independent review pending)
        |
        v
D03b base market quantity + price reference + outcome horizon
        |                         |
        |                         +--> D19 revision / D32 custody source facts
        v
direction composition <---------- D04 candidate direction
        |
        v
D03b scientific normalization ----> D07 canonical numeric encoding
        |
        +--> D17 unavailable consequences / D25 invalidation consequences
        v
D02 population estimand
        v
D05 within-month aggregation
        v
D06 across-month aggregation
        v
D09/D10 dependence-aware inference (including overlap)
```

## Decisions that must be joint

- D03b outcome model and D02 estimand/claim interpretation;
- any direction-bearing D03b model and D04;
- scientific normalization and the D02/D05/D06 unit and weighting meaning;
- outcome horizon and endpoint/unavailable rule;
- D03b mathematical invariants and D07 representation requirements.

## Canonical ownership

| Fact | Sole normative owner |
|---|---|
| observation-level market/path quantity, price functional, outcome horizon, scientific normalization | D03b |
| candidate direction fact | D04 |
| population estimand and direction composition if DIR-C | D02 |
| within-month aggregation | D05 |
| across-month aggregation | D06 |
| numeric encoding/serialization | D07 |
| missingness consequences | D17 |
| revision policy / future-data custody | D19 / D32 |
| invalidation scope | D25 |
| overlap/dependence treatment in inference | D09/D10 |

No downstream owner may silently redefine an upstream scientific fact.
