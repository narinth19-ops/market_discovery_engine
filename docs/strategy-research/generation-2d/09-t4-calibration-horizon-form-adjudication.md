# Generation-2D T4 Calibration Horizon Form Adjudication

## Status

SCIENTIFIC DESIGN ADJUDICATION - NO NUMERICAL HORIZON

The Generation-2D T4 calibration horizon form is selected as:

    CALIBRATION_HORIZON_FORM =
        FIXED_COMPLETE_MONTH_COUNT

No numerical month count is selected by this contract.

## Alternatives

### FIXED_CALENDAR_DURATION

Rejected as primary because terminal partial periods may create ambiguous
support and unequal completeness.

### FIXED_COMPLETE_MONTH_COUNT

Selected as primary because it:

- has explicit calendar ownership;
- excludes incomplete terminal months;
- provides deterministic evidence units;
- avoids result-dependent stopping;
- does not depend on trade or observation frequency;
- preserves clean calibration/evaluation separation.

### FIXED_OBSERVATION_COUNT

Rejected as primary because calendar duration would become endogenous to market
activity and strategy support frequency.

## Stopping semantics

The calibration run must use:

    CALIBRATION_STOPPING_ARCHITECTURE =
        FIXED_HORIZON_NO_EARLY_STOPPING

and:

    RESULT_DEPENDENT_EARLY_STOPPING =
        PROHIBITED

The numerical complete-month count remains unresolved.

## Partial-period rule

Only complete calendar months may count toward the calibration horizon.

Therefore:

    PARTIAL_TERMINAL_MONTH =
        EXCLUDED_FROM_CALIBRATION_HORIZON

A partial terminal month must not be promoted to a complete month because of
favorable or unfavorable observed outcomes.

## Current disposition

    CALIBRATION_HORIZON_FORM =
        FIXED_COMPLETE_MONTH_COUNT

    CALIBRATION_MONTH_COUNT =
        UNRESOLVED

    CALIBRATION_ELIGIBILITY_CUTOFF =
        UNRESOLVED

    CALIBRATION_STOPPING_ARCHITECTURE =
        FIXED_HORIZON_NO_EARLY_STOPPING

    RESULT_DEPENDENT_EARLY_STOPPING =
        PROHIBITED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    P3_EVALUATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED
