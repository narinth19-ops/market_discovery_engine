# Meeting 1C Resolution Readiness

Meeting: Candidate Semantic Historical Evidence Resolution
ADR-0005 status: **PROPOSED — Scientific Decisions Outstanding**
Implementation gate: **CLOSED**

| issue | evidence result | remaining blocker | readiness |
|---|---|---|---|
| D03A_OBSERVATION_SELECTION_AUTHORITY | 374 historical canonical definitions are present and covered by mask-provenance population | no confirmation SHA mapping; normative feature schema, normalization, comparison typing and null policy not frozen | BLOCKED_BY_MISSING_EVIDENCE |
| D04_DIRECTION_AUTHORITY | no persisted candidate-level direction inventory found | direction value, derivation, timing, completeness and frozen-identity mapping absent | BLOCKED_BY_MISSING_EVIDENCE |
| MANIFEST_TO_SEMANTIC_MAPPING | historical sets cover 374 unique selected names; 0 confirmation SHA mappings found | exactly-374 content-addressed SHA-to-name/source mapping absent | BLOCKED_BY_MISSING_EVIDENCE |
| CURRENT_CANDIDATE_IDENTITY | manifest binds sorted opaque SHA membership only | member identity origin/preimage is not verified | READY_FOR_FORMAL_APPROVAL |
| OPTION_B_AUTHORITY_MODEL | separate semantic authority remains consistent with evidence | governance approval still required; model must consume, not invent, historical provenance | READY_FOR_FORMAL_APPROVAL |
| SEMANTIC_IDENTITY_BINDING | additive identity avoids changing frozen membership identity | exact semantic preimage awaits D03a/D04 evidence resolution | READY_FOR_FORMAL_APPROVAL |

## Formal classifications

- `D03A_OBSERVATION_SELECTION_AUTHORITY`: **EVIDENCE_PARTIAL**
- `D04_DIRECTION_AUTHORITY`: **EVIDENCE_INSUFFICIENT**
- `MANIFEST_TO_SEMANTIC_MAPPING`: **NO_RELIABLE_MAPPING**
- `CURRENT_CANDIDATE_IDENTITY_SEMANTIC_STRENGTH`:
  **MEMBERSHIP_IDENTITY_ONLY**

## Counts

| measure | count |
|---|---:|
| historical frozen-family names checked | 374 |
| historical names absent from focused manifest | 0 |
| historical names absent from mask-equivalence population | 0 |
| confirmation SHA-to-historical-name mappings missing | 374 |
| observed conflicting mappings | 0 |
| explicit candidate directions missing | 374 |
| observed conflicting direction records | 0 |

The “frozen-family names checked” count refers to the 374 unique historical S04
selected names required by ADR-0004. It does not claim that 374 confirmation SHA
values were available for inspection.

## Next-step decision

**PATH B — Evidence incomplete but recoverable.**

Before Meeting 1D, produce documentation/authority evidence—not production
code—with these minimum elements:

1. an immutable exactly-374-row mapping from frozen confirmation candidate SHA
   to canonical historical candidate name;
2. source artifact hashes and deterministic cardinality/uniqueness checks;
3. an explicit predicate semantic specification covering feature schema,
   normalization, equality/comparison and missing-value behavior;
4. an immutable exactly-374-row direction inventory keyed by the same mapping,
   including direction derivation and timing provenance;
5. independent evidence review that reports omissions, duplicates and
   substitutions without consulting future confirmation outcomes.

After those artifacts exist, scientific authority can decide whether the
historical direction is normatively frozen by ADR-0004 and whether D03a is fit
for formal approval. No D03b, estimand, inference, horizon, Holm, or disposition
decision is made here.

Scientific decisions approved: **NONE**.
Future confirmation outcomes accessed: **NO**.
Implementation gate: **CLOSED**.
