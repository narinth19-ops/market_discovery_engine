# D06 — Across-Month Aggregation and Weighting

- Decision ID: D06
- Status: **SELECTED / FORMAL_APPROVAL_PENDING**
- Approval: **NONE**

The earlier independent expanded-review protocol remained `NOT_ASSIGNED` and
was superseded by the authorized Meeting 1G solo-research adjudication. No
external-review approval is implied.

D06 owns the population weighting that turns candidate-month evidence into the
primary estimand. Equal supported months and pooled eligible observations are
different estimands whenever monthly observation counts vary.

At the pre-Meeting-1G checkpoint no weighting or support population was
selected. Meeting 1G adjudicates D06 jointly with D02/D03b/D05 below.
Implementation gate: **CLOSED**.

## Meeting 1G solo-research decision

Select equal weighting over months in the frozen supported-month population:

```text
theta_c = E_m[M_(c,m) | m in S_c].
```

The finite descriptive counterpart is `|S_c|^(-1) * sum_(m in S_c) M_(c,m)`.
Observation-rich months do not receive additional across-month weight. Missing
or unsupported months are not silently encoded as zero; D15–D18 later govern
support and missingness. Formal approval remains pending.
