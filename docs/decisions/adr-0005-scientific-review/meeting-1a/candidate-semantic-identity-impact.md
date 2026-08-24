# Candidate Semantic Identity Impact

- Analysis level: Conceptual only
- Existing identity formulas modified: **NO**
- Implementation schema defined: **NO**

## Current limitation

The current confirmation candidate identity is a SHA-256 value accepted as an
opaque family member. The manifest identity binds the sorted candidate SHA
values, not the semantic facts behind each value.

Consequently, the current lineage cannot independently reject:

```text
same candidate_identity
+ different mask
+ different direction
+ different outcome alignment
```

if those substituted facts enter through another unbound path.

## Candidate identity change alternative

One option is to define a new candidate identity whose preimage includes the
semantic core.

- **Benefit:** Candidate identity alone proves semantic content.
- **Risk:** Breaks continuity with ADR-0004's frozen 374 identities and changes
  existing manifest identity.
- **Compatibility:** Requires explicit versioning and a mapping from historical
  identities to new identities.
- **Scientific consequence:** Could accidentally replace rather than preserve
  the frozen family.

This alternative is not recommended without a separate backward-compatibility
decision.

## Additional semantic-authority identity alternative

Preserve each existing candidate identity as the frozen lineage key and bind a
separate immutable `semantic_authority_identity` covering all 374 mappings.

Conceptually:

```text
frozen candidate identity
        +
verified candidate semantic entry
        +
semantic authority identity
        ↓
statistical contract identity
        ↓
confirmation run identity
```

- **Benefit:** Preserves ADR-0004 family membership and existing manifest
  identity while detecting semantic substitution.
- **Risk:** Candidate identity alone remains insufficient; every downstream
  boundary must require the companion authority.
- **Compatibility:** Strongest backward-compatible option.
- **Scientific consequence:** Cleanly distinguishes historical lineage key from
  preregistered semantic authority.

## Manifest-version alternative

A new manifest version could bind existing candidate identity plus semantic
entry identity per member.

- **Benefit:** Membership and semantic coverage become one carrier.
- **Risk:** Existing manifest identity changes and old/new manifest semantics
  can be confused.
- **Compatibility:** Requires explicit migration and version-neutrality review.

## Derivation-bridge alternative

An immutable bridge could map each existing SHA identity to a historical
canonical candidate and then to a semantic entry.

- **Benefit:** Makes lineage reconstruction explicit.
- **Risk:** A mapping proves correspondence but not scientific approval of
  missing direction, outcome, or horizon facts.
- **Compatibility:** Strong when the historical source is byte-frozen.

## Recommended identity direction for formal review

Without approval, the strongest backward-compatible direction is:

```text
Preserve existing candidate and manifest identities.
Add a separately versioned semantic authority identity.
Require statistical contract and run identities to bind it.
```

This is conceptual and does not authorize a field, schema, carrier, or formula.

## Cross-run implications

- Different semantic authority identities must produce different statistical
  contract or run identities.
- Results from runs with different mask, direction, outcome, or horizon
  authority must not be combined as the same confirmation run.
- A semantic-authority amendment after future-data exposure requires a new
  contract and genuinely eligible run.
- Historical candidate identity continuity must not permit semantic facts from
  one authority version to be substituted into another run.

## Conceptual verifier requirements

A future verifier must establish:

1. exact 374-member coverage;
2. no missing, duplicate, or extra mapping;
3. candidate identity belongs to the frozen manifest;
4. semantic entry is covered by the semantic authority identity;
5. canonical predicate and transformation references are valid;
6. direction and outcome/horizon facts match the accepted authority;
7. statistical contract binds the same semantic authority;
8. confirmation run binds the same manifest, semantic authority, input, and
   execution; and
9. stale or cross-version semantic facts fail before evidence use.

## Backward compatibility conclusion

Changing the meaning of existing candidate SHA identities is unacceptable.
Replacing them with new identities may violate the frozen-family boundary.
Companion semantic binding is therefore the leading formal-review option, not
an approved implementation decision.
