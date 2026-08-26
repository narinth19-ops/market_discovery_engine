# Generation-2D Prospective Evidence Custody Activation Contract

## Status

DESIGN AUTHORITY - STRUCTURALLY READY / NOT ACTIVATED

This contract defines the immutable authority objects and fail-closed verifier
required before any future XAUUSD evidence may become Generation-2D P3
calibration evidence. It does not activate custody, select an eligibility
cutoff, authorize calibration, or authorize Generation-2D evaluation.

## Scientific namespace and version

    CUSTODY_SCIENTIFIC_NAMESPACE =
        MDE_GENERATION_2D_PROSPECTIVE_EVIDENCE_CUSTODY_V1

    CUSTODY_CONTRACT_VERSION = 1

The namespace and version are identity-bearing and immutable.

## Researcher exposure declaration

The canonical declaration binds exactly:

- schema version;
- latest manually exposed XAUUSD market-observation timestamp in UTC;
- whether any later observations have been exposed;
- whether unrecorded external files, notebooks, exports, terminals, or storage
  contain later exposed observations;
- declaration owner;
- declaration timestamp in UTC; and
- declaration identity.

The declaration must be complete before materialization. Unknown facts must
remain unresolved outside an authoritative declaration; they must not be
represented by placeholders, inferred timestamps, repository timestamps, or
the repository-provable boundary.

Any later-exposure or unrecorded-external-evidence status other than an
explicit negative disposition fails closed. A declaration cannot be mutated
after it is identity-bound. A new fact requires a new declaration identity and
a new, later custody activation.

Current state:

    LAST_MANUAL_EXPOSURE_TIMESTAMP = UNRESOLVED
    POST_DECLARED_TIMESTAMP_EXPOSURE_STATUS = UNRESOLVED
    UNRECORDED_EXTERNAL_EVIDENCE_STATUS = UNRESOLVED
    DECLARATION_OWNER = UNRESOLVED
    DECLARATION_TIMESTAMP_UTC = UNRESOLVED
    RESEARCHER_EXPOSURE_DECLARATION_IDENTITY = UNRESOLVED

## Repository-provable exposure boundary

The audit-established lower bound is:

    REPOSITORY_PROVABLE_EXPOSURE_BOUNDARY =
        2026-06-26T16:58:00Z

This boundary is not a substitute for the owner declaration. The custody
contract must reject a declared latest exposure timestamp earlier than this
repository-provable boundary.

## Custody activation authority

The canonical custody contract binds exactly:

- contract version and scientific namespace;
- researcher exposure declaration identity;
- repository-provable exposure boundary;
- formal custody activation timestamp in UTC;
- governed source family and governed population definition;
- pre-cutoff rejection and complete-UTC-month rules;
- partial-month rejection;
- provenance, source-identity, revision, and access-ledger policies;
- accidental-exposure invalidation;
- calibration/evaluation evidence separation;
- result sealing; and
- custody identity.

The governed source family is future XAUUSD one-minute market evidence under a
separately identity-bound source manifest. The governed population contains
only canonical eligible exposure minutes in supported complete UTC months at
or after the eventual cutoff.

The activation timestamp must record a real prospective activation event. It
must not precede the declaration, must not be synthesized from file, execution,
or commit timestamps, and must never be backdated or mutated. Commit time has
no activation authority under this contract.

Current state:

    FORMAL_IMMUTABLE_CUSTODY_ACTIVATION_TIMESTAMP = UNRESOLVED
    CUSTODY_IDENTITY = UNRESOLVED
    CUSTODY_ACTIVATION = NOT_ACTIVE

## Frozen policy literals

    PRE_CUTOFF_EVIDENCE = REJECT
    ELIGIBILITY_CALENDAR = COMPLETE_UTC_MONTHS_ONLY
    PARTIAL_MONTH = REJECT
    PROVENANCE_POLICY = REQUIRE_CANONICAL_SOURCE_AND_RETRIEVAL_PROVENANCE
    SOURCE_IDENTITY_POLICY = REQUIRE_IMMUTABLE_SHA256_SOURCE_MANIFEST
    REVISION_POLICY = REQUIRE_NEW_SOURCE_AND_CUSTODY_IDENTITY
    ACCESS_EXPOSURE_LEDGER_POLICY = REQUIRE_APPEND_ONLY_IDENTITY_BOUND_LEDGER
    ACCIDENTAL_EXPOSURE_DISPOSITION = INVALIDATED_REQUIRES_NEW_LATER_CUTOFF
    CALIBRATION_EVIDENCE_NAMESPACE = GENERATION_2D_P3_CALIBRATION_EVIDENCE_V1
    EVALUATION_EVIDENCE_NAMESPACE = GENERATION_2D_EVALUATION_EVIDENCE_V1
    CALIBRATION_EVALUATION_EVIDENCE_REUSE = PROHIBITED
    RESULT_SEALING_POLICY = SEAL_IDENTITY_BEFORE_RESEARCHER_INSPECTION

Source replacement, unlogged access, pre-cutoff inclusion, partial-month
inclusion, namespace reuse, result-dependent cutoff revision, or ignored
accidental exposure invalidates custody. No repair may conceal an exposure or
preserve the old cutoff.

## Deterministic cutoff primitive

After both timestamps are authoritative:

    anchor = max(
        last_researcher_exposed_timestamp,
        formal_immutable_custody_activation_timestamp,
    )

    cutoff = first UTC calendar-month boundary strictly greater than anchor

An anchor exactly at a month boundary advances to the next month. This
primitive derives a value but does not itself activate custody or authorize
evidence consumption.

## Verifier boundary

The verifier must fail closed unless:

- exact concrete types and schema versions are present;
- every timestamp is timezone-aware UTC;
- the declaration and custody identities recompute exactly;
- the declaration is not earlier than the repository-provable boundary;
- activation is not earlier than declaration;
- all frozen policy literals match exactly;
- calibration and evaluation namespaces differ;
- pre-cutoff and partial-month evidence are rejected;
- accidental exposure requires invalidation and a new later cutoff; and
- result sealing precedes researcher inspection.

Verification is pure and performs no market-data access, ingestion,
calibration, evaluation, publication, or results mutation.

## Execution boundary

    CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED
    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED
    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

No prospective evidence may be consumed under this design-only authority.
