# Meeting 1A Resolution Readiness

- Review status: **COMPLETE**
- Decisions approved: **NONE**
- ADR status changed: **NO**
- Implementation gate: **CLOSED**

## Readiness vocabulary

- `READY_FOR_FORMAL_DECISION`
- `BLOCKED_BY_REPOSITORY_AUTHORITY`
- `BLOCKED_BY_SCIENTIFIC_DECISION`
- `ALREADY_FROZEN`

## Resolution table

| issue | existing authority | gap | proposed resolution path | readiness |
|---|---|---|---|---|
| CANDIDATE_MASK_AUTHORITY | Historical canonical names, exact conjunction implementation, immutable mask provenance | No accepted SHA-to-predicate mapping or confirmation mask inventory | Recover and independently verify complete 374 mapping, then place it under accepted semantic authority | BLOCKED_BY_REPOSITORY_AUTHORITY |
| CANDIDATE_DIRECTION_AUTHORITY | ADR-0004 prohibits future changes; event/generator/temporal direction facts exist historically | No canonical candidate-level direction inventory or determination rule | Establish provenance, classify intrinsic versus outcome-derived direction, then preregister under accepted authority | BLOCKED_BY_REPOSITORY_AUTHORITY |
| OBSERVATION_SELECTION_AUTHORITY | Historical filters and walk-forward transformations are traceable | Transformation and mask identities are not bound to confirmation identities | Define D03a and bind predicates plus transformation authority | BLOCKED_BY_REPOSITORY_AUTHORITY |
| OUTCOME_GENERATOR_AUTHORITY | Generic `outcome_value` and multiple historical generators | No single approved response variable or candidate-to-generator mapping | Resolve D03b through scientific review after provenance recovery | BLOCKED_BY_SCIENTIFIC_DECISION |
| HORIZON_AUTHORITY | Historical generators have local horizon parameters | No confirmation horizon or horizon identity is frozen | Resolve through ADR-0005 scientific review with inference and feasibility dependencies | BLOCKED_BY_SCIENTIFIC_DECISION |
| SEMANTIC_IDENTITY_BINDING | Existing candidate/manifest SHA identities and historical immutable provenance | Semantic facts are outside current confirmation identity lineage | Formally decide companion semantic authority versus versioned manifest alternatives | READY_FOR_FORMAL_DECISION |

## Conservative ALREADY_FROZEN assessment

None of the six issues is classified `ALREADY_FROZEN`.

ADR-0004 freezes the family membership and prohibits later semantic mutation,
but explicitly defers the inventories and contracts required to verify mask,
direction, outcome, and horizon.

## Authority model review disposition

```text
RECOMMENDED FOR FORMAL REVIEW — NOT APPROVED:
OPTION B — Dedicated Immutable Candidate Semantic Authority
with an immutable manifest-to-historical mapping component
```

The recommendation preserves the existing frozen identity family while
separating candidate meaning from confirmation statistical methodology.

## D03 decomposition

```text
D03 decomposition recommended: YES
```

- D03a: Candidate Observation Selection Authority
- D03b: Confirmation Observation-Level Outcome Definition

This decomposition is conceptual only and does not modify the decision
registry.

## Final classifications

```text
Candidate mask authority:       BLOCKED_BY_REPOSITORY_AUTHORITY
Candidate direction authority:  BLOCKED_BY_REPOSITORY_AUTHORITY
Observation selection authority: BLOCKED_BY_REPOSITORY_AUTHORITY
Outcome generator authority:    BLOCKED_BY_SCIENTIFIC_DECISION
Horizon authority:              BLOCKED_BY_SCIENTIFIC_DECISION
Semantic identity binding:      READY_FOR_FORMAL_DECISION
```
