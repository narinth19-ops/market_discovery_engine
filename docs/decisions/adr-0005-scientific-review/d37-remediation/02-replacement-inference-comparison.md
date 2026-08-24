# Replacement candidate-level inference comparison

Status: **DESIGN-LEVEL COMPARISON — NO REPLACEMENT SELECTED**

## Frozen evaluation criteria

A survivor must target the equal-weight supported-month mean, allow both signs
of D10 dependence, preserve the complete calendar lattice and gaps, work with
24–36 supported months, issue deterministic one-sided marginal p-values down
to `.05/374`, fail closed, avoid future-result tuning, and admit
outcome-independent D37 calibration without narrowing D10 or lengthening D14.
Finite-T=36 Type-I behavior has priority over asymptotic elegance.

## Architecture assessment

| architecture | scientific fit | T=36 concern | Holm-tail route | disposition |
|---|---|---|---|---|
| HAC-studentized | targets the mean and permits weak serial dependence | bandwidth/kernel/reference choices materially affect small-sample size | analytic reference reaches arbitrary tail | SURVIVES TO BOUNDED BAKEOFF |
| moving/circular/stationary block bootstrap | preserves local dependence when block rules are valid | very few observations identify blocks; null imposition and block length dominate | at least 7,480 resamples merely to make the p-grid reach `.05/374`; nested D37 is prohibitive | REJECTED FOR THIS REMEDIATION |
| dependence-aware subsampling | weak-assumption asymptotic theory is attractive | at most 36 overlapping starting positions before choosing a shorter block | attainable p-grid is far coarser than `.05/374` | REJECTED FOR THIS REMEDIATION |
| fixed-b HAC inference | retains bandwidth/kernel in a nonstandard reference law and may better represent finite-sample distortion | still asymptotic and must be numerically evaluated at the extreme tail | universal method-specific law can be certified directly | SURVIVES TO BOUNDED BAKEOFF |
| AR/sieve/parametric bootstrap | computationally more focused | imposes a narrower data-generating model than D10 | resampling resolution and model risk remain | REJECTED |

The conventional HAC literature explicitly acknowledges size distortion in
automatic-lag procedures; convention is not evidence of T=36 validity. Fixed-b
theory instead holds the bandwidth/sample ratio fixed so the reference law
retains kernel and bandwidth effects, but does not guarantee improvement for
this experiment. Block bootstrap and subsampling have valid large-sample
theories under suitable conditions, yet those results do not create extreme
tail information at T=24–36.

Primary references:

- [Newey and West (1994), automatic lag selection](https://doi.org/10.2307/2297912)
- [Kiefer and Vogelsang (2005), fixed-b HAC theory](https://doi.org/10.1017/S0266466605050565)
- [Politis and Romano (1994), stationary bootstrap](https://doi.org/10.1080/01621459.1994.10476870)
- [Politis and Romano (1994), large-sample subsampling regions](https://projecteuclid.org/journals/annals-of-statistics/volume-22/issue-4/Large-Sample-Confidence-Regions-Based-on-Subsamples-under-Minimal-Assumptions/10.1214/aos/1176325770.full)

## Frozen bounded-bakeoff candidates

No outcome may expand or mutate this inventory.

### R1 — deterministic small-b Bartlett HAC

- score: frozen calendar score `U_m=A_m X_m`;
- null boundary: zero;
- long-run variance: Bartlett HAC including zero-score gap positions;
- bandwidth: `L(T)=floor(4*(T/100)^(2/9))`, with minimum 1;
- no prewhitening and no data-dependent bandwidth fitting;
- finite-sample covariance divisor: `T` consistently for all autocovariances;
- statistic: `sqrt(T)*Ubar/sqrt(LRV_hat)`;
- one-sided reference: standard normal survival;
- nonpositive/nonfinite LRV: `NON_EVALUABLE`;
- no RNG or resampling.

This rule is frozen as a transparent representative of conventional small-b
HAC, not because its normal tail is presumed valid at T=36.

### R2 — Bartlett fixed-b HAC with b=1

- identical score, null boundary, gap treatment, and fail-closed semantics;
- Bartlett kernel with bandwidth `L=T-1`, so `L/T -> 1`;
- statistic uses the corresponding HAC long-run variance estimate;
- one-sided p-value uses the method-specific b=1 Brownian fixed-b reference
  distribution, not normal or Student-t;
- the reference survival and critical values must be numerically certified at
  every Holm tail before calibration;
- no RNG or resampling.

The b=1 Kiefer–Vogelsang-style endpoint is frozen to avoid calibration-driven
bandwidth search. No additional b or kernel is permitted in the bakeoff.

## Bakeoff selection rule

Both candidates must first pass implementation-equivalence and numerical-law
certification gates. They then face the same frozen Level-1 sentinel inventory,
replication counts, tail set, and clear-failure rule used for the failed method.

- Any candidate with a clear-fail cell is rejected.
- If exactly one has no clear-fail cell, it alone may advance to a newly frozen
  full D37 plan.
- If both clear-fail, remediation is blocked and a new scientific decision is
  required.
- If both avoid clear failure, do not select by lowest observed rejection
  rate. Prefer the architecture with fewer tuning authorities only if one is
  strictly simpler; otherwise report `BAKEOFF_INCONCLUSIVE` and require a
  predeclared discriminator before further simulation.

No Level-1 or Level-2 calibration is executed in this decision milestone.

## Computational feasibility

| architecture | per-vector order | p resolution | Level-1 implication | full D37 implication |
|---|---:|---|---|---|
| R1 HAC | `O(TL)`, L=3 at T=36 | analytic | vectorizable and shardable | base calibration dominates |
| R2 fixed-b | `O(T^2)` direct; optimizable | certified numerical law | feasible at T=36 with vectorization | materially costlier, shardable |
| block bootstrap | at least `O(B_boot*T)` | `1/(B_boot+1)` | nested multiplier >=7,480 | computationally indefensible |
| subsampling | `O(T*b)` | no finer than available blocks | cheap but tail-ineligible | tail-ineligible |

The frozen Level-2 minimum of 74,800,000 replications per mandatory design
already implies about 143.3 billion synthetic vectors over 1,916 designs.
Neither surviving candidate adds a nested resampling multiplier. Exact cost
must be benchmarked before a new Level-2 plan is authorized.
