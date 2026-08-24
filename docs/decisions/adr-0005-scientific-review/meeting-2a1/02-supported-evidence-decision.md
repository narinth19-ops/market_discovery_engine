# Supported evidence decision

Status: **D15 SELECTED; D16 SELECTED**

```text
MIN_OBSERVATIONS_PER_SUPPORTED_MONTH = 1
MIN_SUPPORTED_MONTHS = 24
```

## D16 — Monthly support

A complete month is supported for candidate `c` when it contains at least one
valid eligible observation contributing to `M_(c,m)`. One observation is the
smallest population that defines the selected arithmetic monthly mean. Choosing
a larger K would introduce an unapproved precision threshold; overlap and
within-month dependence are handled by treating the month as one inferential
unit, not by inflating K.

K=1 does not assert that a one-observation monthly mean is precise or stable.
Monthly observation count remains identity-bound evidence and must be included
in validation and sensitivity diagnostics without outcome-driven exclusion.

## D15 — Candidate evaluability

A candidate is evaluable only with at least 24 supported months among the fixed
36 complete months. Twenty-four months supplies two full annual cycles of
monthly evidence in count terms and leaves bounded room for genuinely
unsupported candidate months without enabling candidate-specific extension.
It is a minimum temporal-evidence design requirement, not a power-tuned cutoff.

Count alone does not erase time. Each supported month retains its original UTC
calendar index. Unsupported months remain explicit gaps and are never zeros or
compressed into adjacent pseudo-months. D17/D18 own additional missingness and
partial-month consequences.

The 24-month threshold does not guarantee adequate extreme-tail calibration or
power. D37/D38 must test feasibility synthetically before ADR acceptance.
