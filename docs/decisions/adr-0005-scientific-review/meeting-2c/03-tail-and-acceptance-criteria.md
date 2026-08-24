# Tail and acceptance criteria

## Holm grid

Acceptance covers every threshold

```text
U_Holm = {0.05/j : j=1,...,374}
u_min = 0.05/374 = 0.0001336898395721925...
```

Reports must explicitly show `0.05`, `0.01`, `0.005`, `0.001`, `0.05/100`,
`0.05/200`, and `0.05/374`.

## Replication rule

Each mandatory design receives at least

```text
B_extreme = ceil(10,000/u_min) = 74,800,000
```

independent synthetic replications. One replication set evaluates all 374
thresholds. This yields at least 10,000 expected rejection events at the
smallest threshold under exact calibration. More replications are required if
the simultaneous confidence criterion below cannot be decided.

Ten million replications would yield only about 1,337 expected events at
`u_min`; it is useful for screening but insufficient as the frozen all-design
acceptance run.

## Type-I gate

Let `M` be the predeclared number of mandatory design-threshold cells. For each
cell, compute the one-sided exact Clopper–Pearson upper bound at confidence
level `1-0.01/M`. The complete protocol passes only when

```text
upper_(1-0.01/M) <= 1.10*u
```

for every mandatory cell. This simultaneous Bonferroni confidence rule replaces
unadjusted per-cell 99% bounds because many calibration designs are assessed.
No averaging, compensation, cherry-picking or exclusion of failed mandatory
designs is permitted. **ALL_MUST_PASS**.

Negative-mean null cases must not be more rejection-prone than their boundary
counterparts. Exact-zero/degenerate cases must fail closed rather than reject.
