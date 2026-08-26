# Generation-2D M1 D1 Exact Studentized Statistic Semantics

## Status

DESIGN CONTRACT - EXACT D1 STATISTIC SEMANTICS FROZEN

This contract defines the exact scientific form of the D1 deterministic
small-bandwidth HAC studentized statistic.

It does not select the final bandwidth value.

It does not select the final critical value.

It does not authorize synthetic validation execution.

It does not authorize P3 calibration or Generation-2D evaluation.

## Observation object

Let the complete calibration-month lattice be:

    X_1, X_2, ..., X_T

where each X_t is the frozen month-level M1 capacity-exceedance quantity used
by the later Generation-2D calibration experiment.

The exact observation identity and support treatment remain governed by the
separate calibration evidence contracts.

## Sample mean

The D1 numerator location estimator is:

    X_bar =
        (1 / T) * sum(
            X_t
            for t = 1, ..., T
        )

No trimming, winsorization, weighting, or result-dependent transformation is
permitted.

## Centered observations

Define:

    Z_t = X_t - X_bar

for every admitted month t.

## HAC kernel

The D1 HAC kernel is:

    BARTLETT

For lag k and bandwidth L:

    w(k, L) =
        1 - k / (L + 1)

for:

    k = 1, ..., L

The bandwidth rule class remains prospectively frozen as:

    B2_DETERMINISTIC_HORIZON_RULE

The exact function L = f(T) remains unresolved.

## HAC autocovariance semantics

Define the lag-zero term:

    gamma_0 =
        (1 / T) * sum(
            Z_t^2
            for t = 1, ..., T
        )

For each k = 1, ..., L:

    gamma_k =
        (1 / T) * sum(
            Z_t * Z_(t-k)
            for t = k+1, ..., T
        )

The divisor is T for every lag.

No lag-specific divisor such as T-k is permitted in the primary D1
construction.

## Long-run variance estimator

Define:

    V_hat =
        gamma_0
        + 2 * sum(
            w(k, L) * gamma_k
            for k = 1, ..., L
        )

The primary D1 standard error of X_bar is:

    SE_hat =
        sqrt(V_hat / T)

## Degenerate variance behavior

The D1 statistic fails closed if:

    V_hat <= 0

or if any scientifically material intermediate quantity is non-finite.

Therefore:

    D1_NONPOSITIVE_LONG_RUN_VARIANCE = FAIL_CLOSED

No epsilon floor, clipping, absolute-value substitution, or variance repair is
permitted.

## Studentized statistic

For a candidate null or boundary value theta_0, define:

    D1_statistic(theta_0) =
        (X_bar - theta_0) / SE_hat

when and only when the long-run variance construction is valid.

The statistic is not issued when the fail-closed variance rule is triggered.

## One-sided upper-bound inversion

The primary scientific object is an upper confidence bound for the underlying
M1 mean-like capacity-exceedance quantity.

Let:

    c_alpha(T)

denote the prospectively validated one-sided critical value from the selected
finite-horizon reference-law architecture.

Then define:

    D1_upper_bound =
        X_bar + c_alpha(T) * SE_hat

The exact critical value remains:

    D1_CRITICAL_VALUE = UNRESOLVED

The exact confidence level remains:

    M1_CONFIDENCE_LEVEL = UNRESOLVED

## Scale transformation

For a common positive scale a:

    Y_t = a * X_t

the exact D1 construction implies:

    Y_bar = a * X_bar

    gamma_k(Y) = a^2 * gamma_k(X)

    V_hat(Y) = a^2 * V_hat(X)

    SE_hat(Y) = a * SE_hat(X)

For a correspondingly scaled boundary:

    theta_0(Y) = a * theta_0(X)

the studentized statistic satisfies:

    D1_statistic_Y =
        D1_statistic_X

and the upper bound satisfies:

    D1_upper_bound_Y =
        a * D1_upper_bound_X

Therefore the exact D1 construction is positively scale-invariant in its
studentized statistic and positively scale-equivariant in its bound.

## Ordering and numerical semantics

The later implementation must:

- preserve chronological month order;
- use the exact frozen month lattice;
- use a deterministic summation order;
- use the separately frozen numerical representation;
- prohibit result-dependent bandwidth, kernel, or reference-law changes.

## Current disposition

    D1_NUMERATOR =
        ARITHMETIC_MEAN_OF_COMPLETE_MONTH_LATTICE

    D1_CENTERING =
        SAMPLE_MEAN_CENTERING

    D1_KERNEL =
        BARTLETT

    D1_HAC_AUTOCOVARIANCE_DIVISOR =
        T_FOR_ALL_LAGS

    D1_BANDWIDTH_RULE =
        B2_DETERMINISTIC_HORIZON_RULE

    D1_BANDWIDTH_VALUE =
        UNRESOLVED

    D1_LONG_RUN_VARIANCE_ESTIMATOR =
        BARTLETT_HAC

    D1_STANDARD_ERROR =
        SQRT_LONG_RUN_VARIANCE_OVER_T

    D1_NONPOSITIVE_LONG_RUN_VARIANCE =
        FAIL_CLOSED

    D1_STUDENTIZED_STATISTIC =
        MEAN_MINUS_BOUNDARY_OVER_HAC_STANDARD_ERROR

    D1_ONE_SIDED_BOUND_TRANSFORMATION =
        MEAN_PLUS_CRITICAL_VALUE_TIMES_HAC_STANDARD_ERROR

    D1_SCALE_EQUIVARIANCE_STATUS =
        PROVEN_BY_EXACT_CONSTRUCTION

    D1_CRITICAL_VALUE =
        UNRESOLVED

    M1_CONFIDENCE_LEVEL =
        UNRESOLVED

    M1_DEPENDENCE_AWARE_CONSTRUCTION =
        UNRESOLVED

    P3_CALIBRATION_EXECUTION =
        NOT_AUTHORIZED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No bandwidth value is selected.

No critical value is selected.

No synthetic execution is authorized.
