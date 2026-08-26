# Generation-2D M1 D1 Critical-Value Calibration Seed Namespace Adjudication

## Status

PROSPECTIVE AUTHORITY ADJUDICATION - PASSED

This adjudication closes only the deterministic random-stream domain used by
ordinary-cell critical-value calibration.

It does not authorize calibration, validation, P3 calibration, or
Generation-2D evaluation.

No synthetic or P3 outcomes were inspected to make this decision.

## Existing authority

The validation stream already freezes:

    D1_SYNTHETIC_MASTER_SEED = 1

    D1_SYNTHETIC_CELL_SEED_DERIVATION =
        SHA256_DOMAIN_SEPARATED_CANONICAL_CELL_ID_V1

    D1_SYNTHETIC_CELL_SEED_WIDTH_BITS = 128

    D1_SYNTHETIC_CELL_SEED_DIGEST_SLICE = FIRST_16_BYTES

    D1_SYNTHETIC_CELL_SEED_BYTE_ORDER = BIG_ENDIAN

    D1_SYNTHETIC_RNG_ALGORITHM = NUMPY_PCG64

    D1_SYNTHETIC_VALIDATION_SEED_NAMESPACE =
        MDE_GENERATION_2D_D1_SYNTHETIC_CELL_SEED_V1

The critical-value architecture independently freezes calibration and
validation sample roles. Draw reuse and namespace reuse are prohibited.

## Candidate namespace architectures

### N1 - Reuse the validation namespace

Disposition:

    PROHIBITED

With the same master seed, canonical cell identity, digest rule, and namespace,
calibration and validation would reproduce the same cell seed. This violates
the frozen independent-stream architecture.

### N2 - Change only the master seed

Disposition:

    PROHIBITED_FOR_PRIMARY

A second magic seed could produce different draws but would encode stream role
implicitly. It would weaken auditability and depart unnecessarily from the
frozen public master-seed authority.

### N3 - Use cell index, Python hash, host, date, commit, or random derivation

Disposition:

    PROHIBITED

These alternatives violate the frozen canonical-cell, deterministic, and
environment-independent seed architecture.

### N4 - Reuse the frozen derivation with a calibration-specific namespace

Disposition:

    SELECTED

This preserves every frozen numerical primitive while making the scientific
sample role explicit in the SHA-256 preimage. For every canonical ordinary
cell, the calibration and validation preimages differ before hashing.

## Frozen authority

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_SEED_NAMESPACE =
        MDE_GENERATION_2D_D1_CRITICAL_VALUE_CALIBRATION_CELL_SEED_V1

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_MASTER_SEED = 1

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_CELL_SEED_DERIVATION =
        SHA256_DOMAIN_SEPARATED_CANONICAL_CELL_ID_V1

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_CELL_SEED_WIDTH_BITS = 128

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_CELL_SEED_DIGEST_SLICE =
        FIRST_16_BYTES

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_CELL_SEED_BYTE_ORDER =
        BIG_ENDIAN

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_RNG_ALGORITHM =
        NUMPY_PCG64

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_SEED_CANONICAL_BYTES =
        UTF8(
            calibration_namespace
            + "|"
            + master_seed_decimal
            + "|"
            + canonical_primary_cell_id
        )

    D1_SYNTHETIC_CRITICAL_VALUE_CALIBRATION_VALIDATION_SEED_EQUALITY =
        PROHIBITED_FOR_EVERY_CANONICAL_ORDINARY_CELL

## Deterministic preflight result

For an identical master seed and canonical ordinary-cell identity:

- calibration and validation canonical byte preimages differ;
- their SHA-256 digests therefore derive from distinct domain-separated
  identities;
- the first 16 bytes are converted independently as unsigned big-endian
  integers;
- each integer initializes its own NumPy PCG64 instance;
- neither stream depends on outcomes or execution environment.

Result:

    PASS

## Remaining authority

    M1_CONFIDENCE_LEVEL = UNRESOLVED

    D1_CRITICAL_VALUE = UNRESOLVED

    SYNTHETIC_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    SYNTHETIC_VALIDATION_EXECUTION = NOT_AUTHORIZED

    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED

    GENERATION_2D_EVALUATION = NOT_AUTHORIZED
