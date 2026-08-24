# D37 Level 1.1 — scientific consequence assessment

## Root-cause classification

**COMBINATION: FINITE_SAMPLE_REFERENCE_LAW_FAILURE_AT_T=36 AND
STRUCTURAL_METHOD_D10_INCOMPATIBILITY AT THE FROZEN HORIZON**

No implementation defect or statistic/reference-law scaling mismatch was
found. The certified `Q` evaluator remains correct for the intended asymptotic
law. The failure arises from using that asymptotic law at the frozen finite
horizon for allowed positive serial dependence.

## Required answers

1. Level-1 positive-AR failure reproducible: **YES, exactly**.
2. AR generator correct: **YES** within the frozen mathematical contract.
3. Statistic implementation correct: **YES**; independent pathwise agreement
   is at floating-point roundoff.
4. Certified Q evaluator correct for intended asymptotic law: **YES**.
5. Scaling mismatch: **NO**.
6. Anti-conservatism finite-sample: **YES**.
7. Diminishes with T: **YES** under the predeclared rule and distribution-level
   evidence; it is not fully resolved at the rarest tails by T=576.
8. Acceptable at frozen T=36: **NO**.
9. Current D09/D11 passes D37: **NO**.

The distinction is deliberate: asymptotic convergence explains the mechanism,
but cannot validate the 36-month confirmation experiment. Rho=.7 is inside the
frozen D10 short-range strong-mixing envelope, and full-support T=36 already
fails. Consequently, the selected primary method is not validated for its
frozen scientific use even though its asymptotic reference law is coherent.

## Governance consequences

- D09/D11 remain scientifically selected but have failed the current D37 gate.
- Full Level 2 remains blocked; executing 1,916 designs cannot cure a known
  in-envelope clear failure.
- The confirmation implementation gate remains closed.
- No D10, D14, support, critical-value, p-value, or sentinel change is made.
- No remediation is selected in this milestone.

## Next milestone

Open exactly one **D37 scientific remediation decision**. It must compare
predeclared candidate remedies against the frozen claim, D10 envelope, T=36
horizon, support policy, numerical certification needs, and feasible Level-2
validation burden before any replacement method or contract change is chosen.
