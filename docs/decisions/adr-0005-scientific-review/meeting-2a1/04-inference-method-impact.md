# Inference-method impact

The selected design supplies 36 complete calendar months, requires at least 24
supported months, preserves calendar gaps, and permits mean-stable finite-fourth-
moment short-range dependence with heteroskedasticity.

| Method | Status after Meeting 2A.1 | Reason |
|---|---|---|
| HAC-studentized inference | SCIENTIFICALLY_ADMISSIBLE but DISFAVORED | targets the mean under the envelope, but 24–36 units and Holm-relevant extreme tails make normal-reference calibration fragile |
| block bootstrap | SCIENTIFICALLY_ADMISSIBLE | can preserve calendar ordering, gaps and short-range dependence, but requires a fully frozen block/resample/finite-sample policy and strong D37 calibration |
| self-normalized inference | SCIENTIFICALLY_ADMISSIBLE | avoids direct long-run-variance bandwidth selection but remains asymptotic and needs exact finite-sample reference/calibration |

IID t, sign, sign-flip and block permutation remain rejected as primary for the
reasons recorded in Meeting 2A.

Meeting 2B must select one method and fully specify D11. If block bootstrap is
selected, D12/D13 become mandatory. No method may erase unsupported calendar
gaps, treat within-month observations as replicates, or tune dependence
parameters from future outcomes.

## Feasibility gate

With only 24–36 monthly units and 374 Holm hypotheses, extreme-tail resolution
and Type-I calibration may be limiting. D37 must test null calibration at all
Holm-relevant thresholds; D38 must evaluate power using synthetic effect grids.
Failure may block the confirmation design but may not trigger result-dependent
horizon or support-threshold changes.
