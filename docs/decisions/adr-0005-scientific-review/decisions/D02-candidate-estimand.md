# D02 — Candidate Estimand

- Decision ID: D02
- Status: **SELECTED / FORMAL_APPROVAL_PENDING**
- Approval: **NONE**

The earlier independent expanded-review protocol remained `NOT_ASSIGNED` and
was superseded by the authorized Meeting 1G solo-research adjudication. No
external-review approval is implied.

## Decision question

What exact population quantity `theta_c` is asserted for each frozen candidate,
given a D03b observation outcome, D05 within-month functional, D06 population
weighting, and frozen support interpretation?

## Evidence and readiness

Meeting 1E.2 proves that outcome quantity, estimand, monthly aggregation, and
month/occurrence weighting are mathematically coupled. Direction-bearing
alternatives additionally require D04. Twelve coherent pair families remain;
existing authority does not uniquely select one.

## Required joint package

`D02/D03b/D04/D05/D06`, plus explicit outcome horizon, normalization,
support-population interpretation, and referenced D07/source/missingness/
invalidation authorities.

Meeting 1E.3 prepared the coupled target families and confirmed that D05/D06
are first-class scientific decisions. At that historical checkpoint no model
was selected. Meeting 1G now records the joint selection below. Performance,
power, future outcomes, implementation convenience, and publication preference
remain prohibited decision sources.

Implementation gate: **CLOSED**.

## Meeting 1G solo-research decision

For `z_(c,i)=d_c*((P_i^10-P_i^0)/P_i^0)`, let `M_(c,m)` be the arithmetic
mean over valid supported observations in month `m`, and let `S_c` be the set
of months admitted by the separately frozen support rule. Select

```text
theta_c = E_m[M_(c,m) | m in S_c].
```

Supported months have equal population weight. This describes the typical
supported calendar month, not the pooled eligible occurrence. The scientific
hypotheses are `H0,c: theta_c <= 0` and `H1,c: theta_c > 0`. Inference method
and support thresholds remain separate decisions. Formal approval and ADR-0005
acceptance have not occurred.
