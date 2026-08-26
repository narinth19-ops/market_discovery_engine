# Generation-2D D1 Target-Independent Implementation Authority

## Status

TARGET-INDEPENDENT IMPLEMENTATION AUTHORITY - FROZEN

This contract closes numerical and serialization details required to implement
the already frozen D1 synthetic method. No synthetic production execution was
performed to choose these details, and no Generation-2C or P3 outcome was used.

It does not select `P3_CALIBRATION_TARGET_VALUE`, authorize P3 calibration, or
authorize Generation-2D evaluation.

## Numerical representation

The synthetic generators and studentized D1 statistic use NumPy `float64`.
This matches the frozen NumPy PCG64 generator boundary and makes the exact
array representation explicit.

    D1_SYNTHETIC_NUMERICAL_REPRESENTATION = NUMPY_FLOAT64

    D1_SYNTHETIC_REDUCTION_ORDER = CHRONOLOGICAL_LEFT_TO_RIGHT

    D1_SYNTHETIC_HAC_LAG_ORDER = ASCENDING_1_THROUGH_3

    D1_SYNTHETIC_NONFINITE_BEHAVIOR = FAIL_CLOSED

No long-run variance floor, clipping, sign replacement, or other numerical
repair is authorized.

## Synthetic null boundary

Every ordinary primary generator is frozen with zero population mean. The
synthetic method validates the null-centered studentized reference law.

    D1_SYNTHETIC_NULL_BOUNDARY = 0

    D1_SYNTHETIC_STATISTIC = SAMPLE_MEAN_MINUS_ZERO_OVER_HAC_STANDARD_ERROR

This zero is a synthetic reference-law boundary. It is not a P3 calibration
target and must not be interpreted as one.

## G4 alternating phase

For the even T=36 lattice, G4 begins with the low-variance state and alternates
low/high thereafter:

    G4_VARIANCE_PATTERN = LOW_HIGH_ALTERNATING

    G4_T1_VARIANCE_STATE = LOW

    G4_ODD_MONTH_VARIANCE_STATE = LOW

    G4_EVEN_MONTH_VARIANCE_STATE = HIGH

With an even horizon, each state occurs exactly 18 times and the frozen unit
average variance identity is preserved exactly. Reversing phase after results
are observed is prohibited.

## Artifact canonicalization

Scientifically material `float64` values are represented in identity preimages
using Python's exact hexadecimal float representation. Artifact identities are:

    "sha256:" + SHA256(
        UTF8(
            JSON(
                preimage,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False
            )
        )
    )

    D1_ARTIFACT_FLOAT_REPRESENTATION = FLOAT64_HEX

    D1_ARTIFACT_NONFINITE_VALUE = PROHIBITED

The calibration artifact binds all 19 ordered cell quantiles and their maximum.
The validation artifact binds the calibration artifact identity and locked
critical value. Post-validation critical-value substitution is prohibited.

## Execution gates

    D1_FULL_CALIBRATION_EXECUTION = NOT_AUTHORIZED_BY_THIS_CONTRACT

    D1_FULL_VALIDATION_EXECUTION = NOT_AUTHORIZED_BY_THIS_CONTRACT

    P3_CALIBRATION_TARGET_VALUE = UNRESOLVED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
