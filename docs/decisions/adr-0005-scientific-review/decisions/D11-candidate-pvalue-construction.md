# D11 — Candidate-Level P-Value Construction

- Decision ID: D11
- Status: **REMEDIATION_IN_REVIEW**
- Approval: **NONE**

## Required contract

For the one-sided composite null `H0,c: theta_c <= 0`, the selected construction
must provide a marginally super-uniform p-value suitable for the frozen Holm
family. It must use ordered supported-month units, preserve all 374 hypotheses,
fail closed for non-evaluable/invalid candidates and define deterministic
method-specific statistic, reference distribution, corrections, ties and
degenerate behavior.

## Meeting 2A decision

At the Meeting 2A checkpoint no mathematical p-value construction was selected
because D09 and D10 remained unresolved. Cross-candidate independence is not
required once marginal validity is established. Meeting 2B resolves the method
below; D37 must still validate all Holm-relevant tail thresholds without
confirmation outcomes.

Implementation gate: **CLOSED**.

## Meeting 2B p-value decision

For `T=36`, define supported-month score `U_m=A_m X_m`, its mean `Ubar`,
centered cumulative sums `C_t=sum_(m<=t)(U_m-Ubar)`, and

```text
V = T^(-2) * sum_(t=1)^T C_t^2
SN = sqrt(T) * Ubar / sqrt(V).
```

Let `Q=B(1)/sqrt(integral_0^1(B(r)-rB(1))^2 dr)` for standard Brownian motion.
Select `p=Pr(Q>=SN)`, with equality included. `SN=0` gives `p=0.5`.
Fewer than 24 supported months, non-finite evidence, invalid lineage, or
non-positive/non-finite V yields `NON_EVALUABLE` and no favorable p-value.

D12/D13 are `NOT_APPLICABLE`. D37 must establish marginal super-uniformity at
every `{0.05/j: j=1,...,374}` threshold before scientific freeze.

Meeting 2C freezes that validation gate: every mandatory null/support/dependence
design must satisfy the simultaneous exact-binomial acceptance bound, and the
Brownian-functional survival law must meet certified Holm-tail numerical error
requirements. At that checkpoint D11 remained
`SCIENTIFICALLY_SELECTED_PENDING_D37`; the D37 disposition below supersedes
that status.

## D37 Level 1 disposition and remediation

The Brownian-functional p-value is
`REJECTED_AS_PRIMARY_BY_D37_LEVEL1` at the frozen T=36 horizon. It remains
historical, non-decision-bearing evidence only.

No replacement p-value is selected. The bounded remediation bakeoff contains
one standard-normal HAC construction and one method-specific certified fixed-b
construction. Both must fail closed and independently establish every
Holm-relevant tail before either can become primary. D12/D13 remain
`NOT_APPLICABLE` because no resampling architecture survives to the bakeoff.
The implementation gate and Level 2 remain blocked.
