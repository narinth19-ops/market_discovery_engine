# Generation-2D P3 Calibration Minimum Support Contract

## Status

DESIGN CONTRACT - PRE-CALIBRATION SUPPORT AUTHORITY

This contract freezes the semantic form of minimum calibration support required
for the Generation-2D P3 threshold-calibration experiment.

It does not select the numerical calibration month count.

It does not select the numerical P3 risk-budget limit.

It does not select the exceedance-rate target.

It does not authorize calibration execution.

It does not authorize Generation-2D evaluation.

## Governing metric

The frozen primary calibration metric is:

    P3_CALIBRATION_PRIMARY_METRIC =
        CAPACITY_EXCEEDANCE_RATE

The canonical observation unit is:

    ONE_CANONICAL_EXPOSURE_MINUTE

The canonical exceedance comparison is:

    STRICTLY_GREATER_THAN

## Supported calendar month

A calendar month is a supported calibration month only when all applicable
evidence-authority, custody, completeness, validity, and support requirements
are satisfied.

The month must be a complete calendar month under the later frozen calibration
window contract.

Partial boundary months are not supported.

Therefore:

    PARTIAL_CALENDAR_MONTH_SUPPORT =
        PROHIBITED

## Month ownership

Each canonical eligible exposure minute belongs to exactly one UTC calendar
month according to its canonical exposure-minute timestamp.

No exposure minute may:

- belong to more than one month;
- be reassigned between months;
- be shifted to improve support;
- be removed because its demand is inconvenient.

## Minimum supported months

The calibration experiment requires a prospectively frozen minimum number of
supported calendar months.

The numerical requirement remains:

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

This value must be selected before calibration evidence is consumed.

It must not be selected after observing calibration support or threshold
behavior.

## Minimum eligible exposure-minute support

The calibration experiment also requires a prospectively frozen minimum number
of eligible canonical exposure minutes.

The numerical requirement remains:

    CALIBRATION_MINIMUM_ELIGIBLE_EXPOSURE_MINUTES =
        UNRESOLVED

This requirement applies to the complete calibration population after all
prospectively authorized evidence-validity rules are applied.

## Per-month exposure support

Whether each supported calendar month must independently satisfy a minimum
eligible-exposure-minute count remains:

    CALIBRATION_MINIMUM_EXPOSURE_MINUTES_PER_SUPPORTED_MONTH =
        UNRESOLVED

This decision must be frozen before calibration evidence is inspected.

## Minimum event support

The earlier unresolved term:

    CALIBRATION_MINIMUM_EVENT_SUPPORT

is now semantically defined as support in canonical eligible exposure-minute
observations, not trade count.

Therefore:

    CALIBRATION_EVENT_SUPPORT_UNIT =
        ELIGIBLE_EXPOSURE_MINUTES

The numerical event-support requirement remains unresolved.

## Zero-exposure month

A complete calendar month containing zero eligible exposure minutes is not a
supported calibration month.

Therefore:

    ZERO_ELIGIBLE_EXPOSURE_MONTH =
        UNSUPPORTED_MONTH

It must not be counted toward minimum supported months.

It must not be assigned an exceedance rate of zero.

## Invalid-demand month

If a required canonical exposure minute contains invalid or non-finite
simultaneous full-ATR risk-budget demand, the affected calibration evidence must
fail closed.

The observation must not be silently removed to preserve month support.

Therefore:

    INVALID_RISK_BUDGET_DEMAND =
        FAIL_CLOSED

The later calibration disposition contract must define whether this produces an
INVALID calibration run or another preregistered fail-closed disposition.

## Insufficient support

If the prospectively frozen minimum support requirements are not met, the
calibration experiment must not produce a numerical P3 threshold.

Therefore:

    INSUFFICIENT_CALIBRATION_SUPPORT =
        NO_THRESHOLD

Insufficient support must not trigger:

- automatic horizon extension;
- early stopping changes;
- lowering the support requirement;
- reuse of Generation-2C evidence;
- switching calibration method;
- switching calibration metric.

## No adaptive extension

Calibration support must be judged against the frozen horizon and frozen
support requirements.

The experiment must not extend the calibration window because observed support
is inconvenient.

Therefore:

    CALIBRATION_RESULT_DEPENDENT_EXTENSION =
        PROHIBITED

## No adaptive shortening

The experiment must not stop early because support or threshold behavior appears
convenient.

Therefore:

    CALIBRATION_EARLY_STOPPING =
        PROHIBITED

## Temporal breadth

Minimum supported months and minimum exposure-minute support are distinct
requirements.

A large number of exposure minutes concentrated in too few supported calendar
months must not automatically satisfy the temporal-breadth requirement.

Likewise, many supported months with inadequate exposure-minute support must not
automatically satisfy event-support requirements.

Both dimensions must be checked independently once their numerical values are
frozen.

## Input-order invariance

Support classification must be deterministic and independent of:

- trade input order;
- exposure-minute insertion order;
- filesystem traversal order;
- strategy ordering;
- mapping ordering.

## Evidence-role preservation

Generation-2C remains:

    DESIGN_EVIDENCE_ONLY

Generation-2C historical exposure minutes must not be silently inserted into
the future T4 calibration population.

Researcher-exposed historical evidence must not be relabeled as future
calibration evidence unless separately authorized under a new explicit
calibration-evidence contract.

## Current support state

At this boundary:

    CALIBRATION_SUPPORT_TIME_UNIT =
        COMPLETE_UTC_CALENDAR_MONTH

    PARTIAL_CALENDAR_MONTH_SUPPORT =
        PROHIBITED

    CALIBRATION_EVENT_SUPPORT_UNIT =
        ELIGIBLE_EXPOSURE_MINUTES

    ZERO_ELIGIBLE_EXPOSURE_MONTH =
        UNSUPPORTED_MONTH

    INVALID_RISK_BUDGET_DEMAND =
        FAIL_CLOSED

    INSUFFICIENT_CALIBRATION_SUPPORT =
        NO_THRESHOLD

    CALIBRATION_RESULT_DEPENDENT_EXTENSION =
        PROHIBITED

    CALIBRATION_EARLY_STOPPING =
        PROHIBITED

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

    CALIBRATION_MINIMUM_ELIGIBLE_EXPOSURE_MINUTES =
        UNRESOLVED

    CALIBRATION_MINIMUM_EXPOSURE_MINUTES_PER_SUPPORTED_MONTH =
        UNRESOLVED

    CALIBRATION_MONTH_COUNT =
        UNRESOLVED

    P3_CALIBRATION_TARGET_VALUE =
        UNRESOLVED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical support threshold is selected.

No numerical calibration horizon is selected.

No calibration evidence is consumed.

No evaluation evidence is consumed.

No production execution is authorized.
