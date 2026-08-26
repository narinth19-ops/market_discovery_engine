# Generation-2D T4 Calibration Month-Count Decision Surface

## Status

SCIENTIFIC DECISION SURFACE - PRE-CALIBRATION

This document defines the decision surface for selecting the fixed number of
complete calendar months used by the Generation-2D T4 calibration phase.

It does not select the numerical month count.

It does not authorize calibration execution.

It does not authorize evaluation execution.

It does not authorize consumption of future calibration or evaluation data.

## Governing temporal form

The already adjudicated calibration horizon form is:

    CALIBRATION_HORIZON_FORM =
        FIXED_COMPLETE_MONTH_COUNT

Only complete calendar months are admissible.

A partial terminal month must not be included.

Early stopping is prohibited.

The numerical month count remains:

    CALIBRATION_MONTH_COUNT =
        UNRESOLVED

## Scientific objective

The calibration month count must be long enough to support a scientifically
defensible threshold-calibration procedure while remaining prospectively fixed
before calibration evidence is inspected.

The selected count must not be chosen because a shorter or longer horizon
produces a preferred P3 numerical threshold.

The month count is therefore a design parameter, not a result-dependent tuning
parameter.

## Required decision dimensions

The numerical month count must be adjudicated using prospectively defined
considerations including:

1. expected calibration-event support;
2. expected temporal diversity;
3. expected variation in strategy concurrency;
4. expected variation in arithmetic full-ATR risk-budget demand;
5. precision required by the threshold-calibration method;
6. robustness to unusually sparse months;
7. robustness to concentrated market regimes;
8. exposure to calendar seasonality;
9. protection against one-period dominance;
10. operational delay introduced before independent evaluation can begin.

No one criterion may be optimized using realized calibration outcomes.

## Support adequacy

A candidate month count must define an expected minimum evidence standard before
calibration begins.

The later calibration contract must specify at minimum:

- minimum number of complete supported months;
- minimum number of eligible calibration events where applicable;
- handling of zero-support months;
- handling of structurally missing months;
- handling of invalid evidence;
- whether support failure produces extension prohibition, invalid calibration,
  or another preregistered disposition.

Observed weak support must not trigger an unplanned horizon extension.

## Temporal diversity

The calibration horizon should contain sufficient temporal breadth to reduce
dependence on a narrow market regime.

However, historical Generation-2C regime frequencies must not be used to choose
the exact future month count.

Temporal-diversity criteria must therefore be defined structurally rather than
by fitting to Generation-2C outcomes.

Possible structural considerations include:

- coverage of multiple calendar quarters;
- coverage across year boundaries where scientifically required;
- complete-month continuity;
- explicit treatment of unavailable months.

No specific numerical rule is selected here.

## Calibration precision

The selected month count must be compatible with the future threshold-selection
method.

If threshold calibration depends on empirical quantiles, exceedance rates,
constraint-violation frequencies, or another sampling quantity, the later
method contract must define the precision requirement prospectively.

The month count must not be reverse-engineered from an observed favorable
threshold.

## Candidate horizon classes

The admissible decision surface may compare prospectively justified fixed
month-count classes.

Examples may include:

    SHORT_FIXED_HORIZON

    MEDIUM_FIXED_HORIZON

    LONG_FIXED_HORIZON

These are conceptual classes only.

This document does not bind them to numerical month counts.

The following remain explicitly unselected:

    CALIBRATION_MONTH_COUNT = 36

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS = UNRESOLVED

    CALIBRATION_MINIMUM_EVENT_SUPPORT = UNRESOLVED

## Anti-adaptation rule

After calibration begins, the fixed month count must not change because:

- the estimated P3 threshold appears too restrictive;
- the estimated P3 threshold appears too permissive;
- support is lower than hoped;
- observed concurrency is unusual;
- observed risk-budget demand is unusual;
- the resulting policy would reject too many trades;
- the resulting policy would admit too many trades;
- anticipated portfolio performance appears unfavorable.

Any such result-dependent extension or shortening is prohibited.

## Relationship to evaluation evidence

The calibration month count must be frozen before calibration evidence is
consumed.

The independent evaluation population must begin only under the separately
frozen calibration-to-evaluation transition rule.

Calibration evidence must remain permanently excluded from independent
Generation-2D evaluation.

The month-count decision must not consume evaluation evidence.

## Required downstream adjudication

Before selecting the numerical month count, a later adjudication must compare
candidate fixed horizons against prospectively defined criteria covering:

- expected support adequacy;
- temporal breadth;
- calibration precision;
- scientific independence;
- operational delay;
- fail-closed behavior.

The adjudication must document why the selected count is sufficient without
claiming that it is statistically optimal.

## Current disposition

At this boundary:

    CALIBRATION_HORIZON_FORM =
        FIXED_COMPLETE_MONTH_COUNT

    CALIBRATION_MONTH_COUNT =
        UNRESOLVED

    CALIBRATION_MINIMUM_SUPPORTED_MONTHS =
        UNRESOLVED

    CALIBRATION_MINIMUM_EVENT_SUPPORT =
        UNRESOLVED

    CALIBRATION_EARLY_STOPPING =
        PROHIBITED

    CALIBRATION_PARTIAL_TERMINAL_MONTH =
        EXCLUDED

    CALIBRATION_RESULT_DEPENDENT_EXTENSION =
        PROHIBITED

    P3_NUMERICAL_RISK_BUDGET_LIMIT =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    P3_EVALUATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical month count is selected.

No calibration evidence is consumed.

No evaluation evidence is consumed.

No P3 numerical threshold is selected.

No production execution is authorized.
