# Aggregation, Support, and Missingness Coupling

## D05 coupling

| Functional | Scientific effect | D05 classification |
|---|---|---|
| arithmetic mean | targets average magnitude | PART_OF_ESTIMAND_DEFINITION for E-M |
| median | targets central quantile, not mean effect | PART_OF_ESTIMAND_DEFINITION |
| trimmed/robust location | changes population functional and trimming authority | PART_OF_ESTIMAND_DEFINITION |
| support-weighted functional | mixes outcome and evidence-frequency meaning | PART_OF_ESTIMAND_DEFINITION |
| sign balance | discards magnitude | PART_OF_ESTIMAND_DEFINITION |

For E-O, D05 may be bypassed as a scientific transformation, but any monthly
intermediate must preserve exact occurrence weighting. Thus D05 is
`CONSTRAINED_BY_ESTIMAND`, not a free choice.

## D15–D18 dependencies

The joint decision must state whether `theta_c` describes:

- all calendar months with an explicit missing-evidence model;
- only months satisfying a preregistered support condition; or
- eligible occurrences independent of month support.

Excluding unsupported months can condition the target on candidate-dependent
evidence availability. Support may itself vary with the frozen candidate state,
so it can change the population rather than merely reduce precision. D15–D18
must later freeze observation/month thresholds, partial-month treatment,
missingness assumptions, and non-evaluable semantics without mapping
UNAVAILABLE/INVALID to zero.

These policies are not selected, but their **population interpretation must be
frozen jointly with D02** before D15–D18 can supply thresholds.
