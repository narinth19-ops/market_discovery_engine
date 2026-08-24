# Option B Formal Decision Analysis

- Subject: Dedicated Immutable Candidate Semantic Authority
- Status: **RECOMMENDED FOR FORMAL REVIEW — NOT APPROVED**
- Scientific decisions approved: **NONE**

## Decision question

Should ADR-0005 adopt a dedicated immutable Candidate Semantic Authority as the
single canonical owner of candidate-defining facts for all 374 frozen
confirmation candidate identities?

## Option B normative concept

The proposed authority would answer only:

> What candidate does this frozen candidate identity represent?

It would preserve the existing candidate and manifest identities while binding
each family member to a complete, immutable semantic record. The statistical
contract would reference the semantic authority rather than duplicate its
facts.

The authority would not calculate evidence, effects, p-values, multiplicity,
or dispositions.

## Field-by-field ownership analysis

| Proposed field or fact | Classification | Reason |
|---|---|---|
| `candidate_identity` | REQUIRED_CANDIDATE_SEMANTIC_FACT | Connects the semantic record to one frozen family member |
| Canonical filter predicates | REQUIRED_CANDIDATE_SEMANTIC_FACT | Changing predicates changes which observations represent the candidate |
| Feature names | REQUIRED_CANDIDATE_SEMANTIC_FACT | Feature identity is part of every predicate |
| Feature values, buckets, or regimes | REQUIRED_CANDIDATE_SEMANTIC_FACT | Changing a value changes the candidate mask |
| Predicate type/equality semantics | REQUIRED_CANDIDATE_SEMANTIC_FACT | Lexically identical values can differ under different type or comparison rules |
| Conjunction semantics | REQUIRED_CANDIDATE_SEMANTIC_FACT | AND versus another composition changes the selected observations |
| Candidate depth | DERIVED_CANDIDATE_SEMANTIC_FACT | Recomputed from the canonical predicate collection; duplicate storage is unnecessary |
| Candidate mask semantics | REQUIRED_CANDIDATE_SEMANTIC_FACT | Defines the scientific observation subset represented by the candidate |
| Feature transformation authority | REQUIRED_CANDIDATE_SEMANTIC_FACT | Regime and bucket predicates are meaningless without the transformation that materializes them |
| Observation-selection semantics | REQUIRED_CANDIDATE_SEMANTIC_FACT | Establishes how the mask is applied to the eligible observation universe |
| Candidate direction | REQUIRED_CANDIDATE_SEMANTIC_FACT, value unresolved | ADR-0004 requires direction preservation, but current authority lacks the value and rule |
| Direction provenance or derivation authority | REQUIRED_CANDIDATE_SEMANTIC_FACT | Distinguishes intrinsic, deterministic, outcome-derived, and missing direction cases |
| Historical mapping reference | HISTORICAL_PROVENANCE_ONLY | Proves lineage but must not itself define new confirmation semantics |
| Source candidate-definition authority | REQUIRED_CANDIDATE_SEMANTIC_FACT | Identifies the accepted source from which predicates and transformations derive |
| Canonical predicate ordering | DERIVED_CANDIDATE_SEMANTIC_FACT | Ordering can be recomputed from approved canonical rules |
| Semantic authority version | REQUIRED_CANDIDATE_SEMANTIC_FACT | Separates materially different authority contracts |
| Per-candidate semantic record identity | DERIVED_CANDIDATE_SEMANTIC_FACT | Recomputed from approved semantic facts |
| Semantic-authority-set identity | DERIVED_CANDIDATE_SEMANTIC_FACT | Recomputed from complete ordered 374-member semantic coverage |
| Observation-level confirmation outcome | STATISTICAL_CONTRACT_FACT | Defines what is measured after an observation belongs to the candidate; D03b remains open |
| Outcome generator identity | STATISTICAL_CONTRACT_FACT under proposed boundary | Current authority does not prove it is intrinsic to each candidate; ownership remains subject to formal scientific review |
| Confirmation horizon | STATISTICAL_CONTRACT_FACT | Must not enter the semantic core unless later evidence proves horizon is part of historical candidate identity |
| Confirmation outcome transformation | STATISTICAL_CONTRACT_FACT under proposed boundary | It defines the response variable unless formally proven candidate-intrinsic |
| Historical effect magnitude | HISTORICAL_PROVENANCE_ONLY | Selection provenance, not candidate definition |
| Historical p-value, t-statistic, or BH rank | HISTORICAL_PROVENANCE_ONLY | Exploratory selection facts explicitly outside confirmation authority |
| Historical profit factor or win rate | HISTORICAL_PROVENANCE_ONLY | Descriptive result, not semantic identity |
| Confirmation estimand, aggregation, inference, or disposition | NOT_REQUIRED | Owned by the future statistical evaluation contract |

The conditional classifications for direction and outcome boundaries require
formal approval. They do not silently select a value or method.

## Prohibited ownership

The Candidate Semantic Authority must not own:

- confirmation estimand `θc`;
- monthly aggregation;
- inference or dependence method;
- confirmation horizon unless separately proven candidate-intrinsic;
- minimum supported evidence;
- Holm mechanics;
- confirmation p-values;
- confirmation dispositions;
- historical effect magnitudes as normative facts; or
- publication claims.

## Advantages

- separates candidate meaning from statistical evaluation;
- preserves existing candidate and manifest identities;
- provides one semantic source of truth;
- supports complete 374-member coverage verification;
- detects mask, direction, and transformation substitution;
- allows historical provenance without promoting historical results; and
- permits future statistical contracts to reference stable candidate meaning.

## Risks

- missing historical mappings may be filled through unsupported judgment;
- direction provenance may remain unrecoverable;
- semantic and statistical facts may be assigned to the wrong owner;
- duplicated facts in other carriers may diverge;
- a new authority may falsely imply that incomplete historical lineage was
  always known; and
- versioning may become ambiguous if material changes are not classified.

## Unresolved questions

1. What accepted evidence maps each confirmation SHA to a canonical candidate?
2. Which feature-transformation identities must be bound?
3. Is candidate direction intrinsic, derived, historically outcome-selected,
   or absent?
4. Is any outcome generator or horizon genuinely part of candidate identity?
5. What authority approves a semantic fact when historical evidence is
   incomplete?
6. Does one set-level authority suffice, or are per-record identities also
   required conceptually?
7. How are historical corrections distinguished from semantic changes?

## Approval criteria

Option B may be approved only when:

- the semantic/statistical ownership boundary is normative;
- complete 374-member historical mapping evidence is available or every gap is
  explicitly adjudicated before future exposure;
- direction treatment is approved without using future outcomes;
- historical provenance is distinguished from normative semantic authority;
- additive identity binding and version consequences are approved;
- missing, duplicate, extra, stale, and substituted mappings fail closed;
- no existing candidate identity is retroactively redefined; and
- an independent statistical reviewer reviews the boundary before contract
  freeze.

## Formal disposition

```text
OPTION B: READY FOR FORMAL APPROVAL DECISION
APPROVED: NO
```
