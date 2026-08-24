# Existing Manifest Authority Disposition

Recommended disposition: **HISTORICAL_NON_SEMANTIC_CARRIER** and
**REQUIRES_FUTURE_BRIDGE**

Status: **RECOMMENDED_PENDING_GOVERNANCE**

## Meaning

`ConfirmationCandidateManifest` is valid infrastructure for verifying a set of
opaque SHA member values. R6 establishes that its real 374-member set was never
materialized. It therefore has no authority over historical candidate meaning
and must never be described as containing recovered identities.

Current fields remain synthetic-contract infrastructure only. Production code
is not deleted or modified in this milestone.

## Future possibilities

The carrier may later:

1. remain historical and unused by the semantic confirmation path;
2. receive a versioned bridge to the new authority; or
3. in a future explicit contract version, carry
   `candidate_semantic_name_identity` values.

The third option requires a versioned contract decision. Reusing version 1
silently would confuse new semantic identities with never-materialized
historical member identities.

## Mandatory safeguards

- never call new semantic identities “recovered confirmation SHA identities”;
- never infer a canonical name from a version-1 opaque SHA;
- reject unverified bridges;
- bind any future wrapper to the complete semantic authority identity and
  contract version;
- preserve R6 provenance in documentation and verifier failure semantics.

The recommended disposition avoids architectural deletion while preventing the
carrier from acquiring scientific authority by implication.
