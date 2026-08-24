# Candidate Semantic Core Options

- Status: **DESIGN OPTIONS — NOT APPROVED**
- Statistical method selected: **NO**

## Proposed conceptual distinction

### Candidate Semantic Core

The Candidate Semantic Core contains only immutable facts required to answer:

> What scientific candidate is candidate `c`?

A change to a core fact changes the candidate or makes historical-to-future
continuity unverifiable.

### Confirmation Statistical Contract

The Confirmation Statistical Contract defines how eligible future evidence is
summarized and evaluated, including estimand, evidence sufficiency, inference,
multiplicity, and disposition.

Historical selection results belong to neither core definition merely because
they influenced Generation 1 selection.

## Field-by-field analysis

| Proposed fact | Candidate-defining? | Different fact means different candidate? | Better statistical-contract owner? | Current authority | Required future authority |
|---|---|---|---|---|---|
| `candidate_identity` | Yes as lineage key | Yes for family membership | No | Frozen SHA membership | Bind to semantic entry |
| Canonical filter definition | Yes | Yes | No | Historical/derivable | Accepted immutable predicate inventory |
| Feature/value predicates | Yes | Yes | No | Historical provenance | Bind exact names, values, types, and order-independent meaning |
| Mask conjunction semantics | Yes | Yes if logical semantics change | No | Derivable from implementation | Normative exact predicate-composition contract |
| Candidate depth | Derived descriptive fact | No if predicates are identical | No | Derivable | Recompute; need not be independent authority |
| Feature transformation identity | Usually yes for regimes/buckets | Yes when selected observations change | No | Historical provenance | Bind transformation/boundary authority |
| Observation-selection semantics | Yes | Yes | No | Historical provenance | Normative candidate selection authority |
| Candidate direction/sign | Potentially; unresolved | Usually yes when claim sign changes | Could be hypothesis contract if not intrinsic | Missing | Approved direction provenance and owner |
| Direction provenance | Yes for auditability | Change may invalidate continuity | No | Ambiguous | Bind source and determination time/rule |
| Outcome generator identity | Boundary-dependent | Yes if it changes what observation outcome means | Could belong to statistical contract | Ambiguous | Formal ownership decision |
| Outcome horizon identity | Boundary-dependent | Often yes | Could belong to statistical contract | Missing | Formal ownership decision |
| Outcome transformation identity | Boundary-dependent | Often yes | Could belong to statistical contract | Ambiguous | Formal ownership decision |
| Historical effect magnitude | No | No | No; provenance only | Historical | Explicitly exclude |
| Historical p-value/t-statistic/BH rank | No | No | No; provenance only | Historical | Explicitly exclude |
| Historical profit factor/win rate | No | No | No; provenance only | Historical | Explicitly exclude |
| Confirmation estimand | No, unless it defines outcome meaning | No candidate change by itself | Yes | OPEN | ADR-0005 statistical authority |
| Monthly aggregation | No | No candidate change | Yes | OPEN | ADR-0005 statistical authority |
| Inference and threshold | No | No candidate change | Yes | OPEN | ADR-0005 statistical authority |

## Mask core options

### Core M1 — Predicate-only core

Contains canonical feature/value predicates and exact conjunction semantics.
Transformation identities live in a referenced feature contract.

- **Advantage:** Compact and separates predicate from transformation.
- **Risk:** Predicate meaning can drift if the referenced transformation is
  weak or substituted.

### Core M2 — Predicate plus transformation-binding core

Contains predicates and identities of every feature transformation required to
materialize them.

- **Advantage:** Strong semantic continuity and mutation detection.
- **Risk:** Larger contract and more version coupling.

No mask-core option is selected.

## Direction treatment

### Direction case A — Intrinsic pre-outcome sign

Direction is a candidate-defining fact established by signal construction
before outcome inspection. It belongs in or is referenced by the Semantic Core.

Current evidence does not establish this case for all 374 candidates.

### Direction case B — Exploratory outcome-selected sign

Direction was selected from Generation 1 outcomes. It may be preregistered for
future confirmation as a historical hypothesis fact, but must carry explicit
outcome-derived provenance. It must not be described as pre-outcome candidate
construction.

Current evidence does not establish one canonical selection rule.

### Direction case C — Deterministic derivation

Direction derives from another canonical fact such as a signal or outcome
generator. The derivation and source identity must be normative and frozen.

No accepted derivation was identified.

### Direction case D — Non-directional candidate with directional hypothesis

The mask defines a non-directional candidate while the statistical contract
defines a directional confirmation hypothesis. In this case direction may
belong to the statistical contract, but the relationship to ADR-0004's phrase
“candidate directions” requires formal interpretation.

No direction case is selected.

## Outcome and horizon boundary

Outcome generator, horizon, and transformation are candidate-defining when
historical candidate meaning includes a particular forward event response.
They may instead be statistical-contract facts when the candidate is defined
only as an observation mask and ADR-0005 intentionally defines a new,
preregistered response variable.

This ownership choice is scientifically material. It determines whether
changing horizon creates a new candidate or a new test of the same candidate.

The current repository does not resolve that boundary.

## Explicit non-goals

The Semantic Core must not contain:

- historical effects or rankings;
- historical significance status;
- historical BH facts;
- confirmation p-values or dispositions;
- evidence thresholds;
- monthly aggregation;
- inference algorithm;
- desired confirmation count; or
- publication claims.

## Core readiness conclusion

The predicate/mask portion is conceptually separable from statistical
evaluation. Direction and outcome/horizon ownership remain unresolved and need
formal scientific review after the missing historical mapping is addressed.
