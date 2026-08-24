# Semantic Identity Model Decision

Status: **RECOMMENDED_PENDING_GOVERNANCE**

## Layered conceptual model

### Candidate family/name identity

```text
candidate_semantic_name_identity = canonical_hash({
    semantic_name_contract_version,
    canonical_candidate_identifier,
    frozen_family_authority_reference
})
```

### Family authority identity

```text
candidate_semantic_authority_identity = canonical_hash({
    authority_contract_version,
    adr_0004_authority_reference,
    source_artifact_identity,
    ordered_candidate_semantic_name_identities,
    family_cardinality
})
```

These are conceptual preimages only. Byte-level serialization is not approved
here.

## Ordering and namespace

- Scientific membership is a set; order has no scientific meaning.
- Serialization should sort canonical candidate identifiers by UTF-8 bytes.
- Both layers require explicit, non-reused namespace and contract version.
- The authority must state that its creation is a new post-R6 materialization,
  not recovery of historical confirmation member SHAs.

## Predicate and direction treatment

Canonical predicate syntax may be represented through the canonical candidate
identifier. Full predicate evaluation semantics must live in a later immutable
predicate authority because material ambiguities remain.

Direction must not enter the initial name identity. After D04 approval it should
receive a new immutable direction layer. The statistical contract may consume
that layer but should not originate direction.

## Enrichment rule

No existing identity may be mutated when a semantic fact is approved. Later
layers must bind prior-layer identity plus the newly approved authority:

```text
family/name identity
    -> predicate authority identity
    -> direction authority identity
    -> statistical contract identity
    -> confirmation run identity
```

This prevents later semantic enrichment from rewriting family provenance and
supports cross-run lineage comparison.

## Approval boundary

Conceptual layered ownership is recommended. Serialization, schemas, and
materialized hashes remain blocked until governance approval and Meeting 1E.
