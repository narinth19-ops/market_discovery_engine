# Candidate Semantic Authority Identity Model

- Status: **RECOMMENDED FOR FORMAL REVIEW — NOT APPROVED**
- Existing identity formulas changed: **NO**

## Additive identity binding

The preferred backward-compatible architecture is:

```text
existing candidate_identity
        +
candidate semantic record identity
        +
candidate_semantic_authority_identity
```

The frozen candidate identity remains the historical lineage key. The semantic
authority proves what that key means for confirmation.

## Candidate identity compatibility

Existing candidate identities and the current manifest identity should remain
unchanged unless a separate migration decision proves that replacement does
not violate ADR-0004's frozen family.

An existing candidate identity must never be interpreted as semantically
self-describing when its current preimage is not available as accepted
confirmation authority.

## Per-candidate semantic identity

Conceptually, each semantic record needs an independently recomputable identity
binding approved candidate-defining facts. The exact field inventory,
serialization, and formula remain undefined.

A semantic record identity must change when an approved candidate-defining fact
changes, including mask predicates, transformation authority, conjunction
semantics, or direction semantics.

## Semantic-authority-set identity

A complete set identity may be required to bind:

- authority contract version;
- exact frozen manifest identity;
- approved deterministic ordering;
- all 374 candidate-to-semantic record associations;
- complete coverage facts; and
- historical mapping authority identity.

This set identity must reject missing, extra, duplicate, stale, or substituted
semantic records.

## Statistical contract binding

The future statistical contract must bind the complete semantic-authority-set
identity. It must not accept loose mask, direction, outcome alignment, or
candidate mapping facts that conflict with that authority.

The statistical contract may separately own D03b outcome, estimand,
aggregation, inference, horizon, evidence, multiplicity, and disposition facts.

## Confirmation run lineage

The confirmation run identity must transitively bind:

```text
frozen manifest identity
candidate semantic authority set identity
statistical contract identity
future input identity
execution identity
```

Changing semantic authority after future-data exposure requires a new
statistical contract and a genuinely eligible new run. Results from different
semantic authority identities must not be pooled or substituted.

## Cross-substitution rejection

Downstream evidence must fail before use when:

- candidate identity belongs to one semantic record but receives another;
- semantic record comes from a different authority version;
- mask or direction changes under a stale identity;
- manifest and semantic set differ;
- statistical contract binds another semantic set;
- execution uses unbound feature transformations; or
- evidence from different semantic/run lineages is combined.

## Comparison with changing candidate identity

| Approach | Benefit | Risk | Backward compatibility |
|---|---|---|---|
| Change candidate identity to include semantics | Self-contained semantic identity | Replaces frozen 374 identities and manifest; migration may alter family | Low without explicit migration authority |
| Add semantic authority identity | Preserves frozen lineage while detecting substitution | Every downstream boundary must require companion binding | High |

## Recommendation

```text
ADDITIVE SEMANTIC IDENTITY BINDING:
RECOMMENDED FOR FORMAL APPROVAL — NOT APPROVED
```

The recommendation does not authorize a carrier, schema, identity formula,
manifest change, or implementation.
