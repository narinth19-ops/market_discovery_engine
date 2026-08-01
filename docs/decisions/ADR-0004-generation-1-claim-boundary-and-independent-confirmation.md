# ADR-0004: Generation 1 Claim Boundary and Independent Confirmation

- Status: Accepted
- Date: 2026-08-01
- Repository HEAD at Acceptance: `b2566ae818b5053240c025deaa61e129e78ee758`
- Decision Owners: UNKNOWN FROM REPOSITORY EVIDENCE
- Supersedes: None
- Superseded By: None

The date is operational metadata and is not part of a scientific identity.

## Context

Generation 1 used the 2015–2026 XAUUSD observation population to discover,
rank, statistically evaluate, reduce, cluster, and interpret candidate
Mathematical Market Properties. Cartesian candidate construction itself was
outcome-independent, and annual walk-forward transformations generally used
prior observations when forming regime boundaries. Discovery ranking,
candidate prioritization, statistical validation, and later interpretation
nevertheless used outcome-derived evidence from the same research population.

The focused manifest contained 1,137 candidate identities. Its complete
scientific selection lineage is not reconstructible from committed repository
authority. Twelve zero-support candidates were explicitly excluded. All 1,125
remaining candidates were statistically evaluated, and Benjamini-Hochberg
correction covered that complete tested family. Of those candidates, 374 were
BH-significant within the Generation 1 exploratory family.

Walk-forward information ordering is scientifically useful, but it is not the
same as an untouched confirmation sample. The complete 2015–2026 period has
been exposed to the research program and cannot be made unobserved by freezing
a retrospective replay after the fact.

Generation 1 is not false, invalid, or scientifically useless. It provides
substantial exploratory, retrospective, reproducibility, internal-stability,
and hypothesis-planning evidence. A separate boundary is required before the
project may claim independent confirmation.

This decision is based on the Candidate Discovery Leakage Audit, the Candidate
Selection and Confirmation Contract Design, the Candidate Confirmation
Contract Architecture Review, the frozen focused discovery and validation
publications, and the existing temporal-stability contracts. Those reviews
found no contradiction requiring Generation 1 artifacts to be changed.

## Decision

### Generation 1 Scientific Status

Generation 1 artifacts SHALL be interpreted as **post-selection exploratory
evidence**.

They MAY support:

- exploratory discovery and hypothesis generation;
- locked retrospective evaluation;
- internally qualified walk-forward evidence;
- deterministic reproduction and pipeline validation;
- descriptive temporal-stability analysis;
- exploratory contribution and attribution analysis; and
- planning of future preregistered hypotheses.

They MUST NOT, by themselves, support:

- independent-confirmation claims;
- untouched-holdout claims;
- causal claims;
- tradability claims; or
- proven-edge claims.

No already-observed or researcher-exposed interval within 2015–2026 MAY be
relabeled as an untouched holdout for the current candidates. A newly locked
replay over that interval remains retrospective evidence.

### Independent Confirmation Source

Independent confirmation SHALL require future XAUUSD data that:

- occur after an eligibility cutoff frozen by a separate accepted contract;
- were unavailable before that contract was frozen;
- were not exposed to exploratory research or interim result inspection; and
- have auditable source provenance and custody.

Market timestamp alone is insufficient. Source availability and researcher
exposure also determine eligibility. Accidental exposure SHALL make the
exposed period ineligible for the independent-confirmation claim.

### Intended Confirmation Family

The intended first primary confirmation family SHALL contain all 374 raw
canonical candidate identities that were BH-significant within the frozen
Generation 1 exploratory family.

The family MUST NOT be reduced through:

- top-K selection;
- an effect-size threshold;
- a post-selection stability threshold;
- canonical-representative substitution;
- one-candidate-per-cluster substitution; or
- candidate replacement.

Future candidates with insufficient evidence SHALL remain represented in the
fixed family and receive a non-confirming disposition under the later
confirmation contract rather than being silently deleted.

The primary scientific unit is the raw canonical candidate identity. Pattern,
cluster, equivalence-group, representative, lineage, and attribution
identities are annotations and MUST NOT replace or transfer candidate-level
confirmation.

### Temporal-Stability Boundary

The Family-Stratified Temporal Stability program MAY produce:

- annual and era summaries;
- internal persistence and instability classifications;
- family-stratified descriptive evidence; and
- reconciliation and reproducibility evidence.

It MUST NOT:

- upgrade a candidate to independently confirmed;
- create an untouched-holdout claim;
- alter the intended 374-candidate confirmation family;
- change candidate directions, identities, or masks;
- substitute a representative for a candidate; or
- consume quarantined future confirmation data.

### Historical Artifact and Publication Boundary

Existing Generation 1 and publication artifacts SHALL remain byte-immutable.
They SHALL NOT be renamed, overwritten, or rewritten to imply independent
confirmation. Historical filenames and code symbols may remain for backward
compatibility. Prospective narrative and publications MUST use the qualified
claim vocabulary in this ADR.

## Claim Vocabulary

The following terms are permitted when their stated conditions are preserved:

- `Generation 1 exploratory evidence`;
- `post-selection evidence`;
- `BH-significant within the frozen Generation 1 exploratory family`;
- `internally evaluated by walk-forward ordering`;
- `confirmation candidate` for an identity admitted before confirmation-data
  exposure;
- `independently confirmed` only after a separately frozen confirmation
  contract passes on eligible future unseen data;
- `not confirmed` for a sufficiently evaluable candidate that does not pass
  that future contract;
- `insufficient evidence` for a candidate that does not meet a frozen evidence
  requirement;
- `canonical pattern` and `cluster` as descriptive identities; and
- `exploratory contributory evidence` for current attribution evidence.

The following terms require explicit qualification with their metric, method,
population, and evidence boundary:

- `validated edge`;
- `robust`;
- `stable`;
- `significant`; and
- `out-of-sample`.

The following claims are prohibited unless a separate accepted contract and
appropriate future evidence justify them:

- `proven edge`;
- `causal`;
- `tradable`;
- `market law`;
- `guaranteed`;
- `economically significant`; and
- `universally robust`.

`Not confirmed` MUST NOT be interpreted as proof that the true effect is zero.

## Confirmation Architecture Boundary

The intended future dependency flow is:

```text
Generation 1 post-selection exploratory evidence
        ↓
Frozen family of 374 raw candidate identities
        ↓
Future unseen and quarantined XAUUSD data
        ↓
Separately frozen statistical confirmation contract
        ↓
Candidate confirmation dispositions
```

This ADR does not authorize confirmation execution and does not define a
candidate-level p-value algorithm.

## Multiplicity Boundary

The primary inferential family architecture SHALL be the complete set of all
374 raw candidate identities. The intended primary correction SHALL be Holm
family-wise error-rate control at alpha 0.05.

All 374 hypotheses SHALL remain represented. Insufficient or invalid
candidates MUST NOT silently shrink the family. Exact p-value construction,
handling of non-evaluable hypotheses, ordering, and disposition mechanics
SHALL be frozen by a later statistical confirmation contract.

Holm validity depends on valid candidate-level p-values. This ADR freezes the
multiplicity architecture only; it does not assert that the candidate-level
inference method is already resolved.

## Data Exposure and Quarantine Principle

Future confirmation data SHALL be quarantined before scientific use. No
interim candidate-level effect, support, rank, p-value, or disposition may be
inspected. Raw source identities, availability time, access, revisions, and
exposure SHALL be auditable. Accidental result exposure SHALL fail closed for
the eligibility of the exposed period.

A future Research Exposure Ledger is recommended. Its concrete schema and
custody implementation are deferred and are not required to resume A1.3.

## Deferred Decisions

The following are explicitly unresolved and require separate design and
independent review before confirmation execution:

- the candidate-level dependence-aware test;
- the binding between the support-weighted estimand and test statistic;
- block definition and block length;
- bootstrap or alternative time-series inference method;
- resample count and deterministic seed derivation;
- confirmation horizon;
- minimum supported months;
- minimum observations per supported month;
- the exact UTC eligibility cutoff;
- quarantine implementation and access control;
- source-vendor revision policy;
- the confirmation preregistration package and its identity;
- candidate direction and mask inventories within that package;
- the confirmation runner and result schema;
- feasibility and power analysis; and
- release certification and independent final verification.

No default for these matters is made normative by this ADR. Confirmation MUST
NOT execute until the relevant statistical, feasibility, data-custody,
preregistration, and release contracts are accepted.

## Prohibited Actions

The project MUST NOT:

- relabel a researcher-exposed historical interval as an untouched holdout;
- select a confirmation top-K from the 374 candidates;
- substitute canonical or cluster representatives for candidate identities;
- inspect interim confirmation outcomes or result-bearing summaries;
- extend a horizon because observed confirmation results are unfavorable or
  inconclusive;
- reverse a candidate direction after confirmation-data exposure;
- replace or modify a candidate after confirmation-data exposure;
- use temporal stability as independent confirmation;
- rewrite Generation 1 artifacts to imply confirmation; or
- execute confirmation before the deferred contracts are accepted.

## Rationale

This boundary preserves all existing scientific evidence while preventing
walk-forward mechanics, retrospective stability, or post-selection p-values
from being interpreted as independent confirmation. Using all 374 raw
candidates introduces no new outcome-derived selection rule and preserves the
candidate identity tested in Generation 1. Future unseen XAUUSD data target
the same market estimand without pretending that researcher exposure can be
reversed.

Freezing only the multiplicity architecture avoids silently committing to an
unreviewed time-series test or arbitrary horizon. Separating infrastructure
from confirmation allows contract and reproducibility work to continue
without contaminating future data.

## Alternatives Considered

### Treat Walk-Forward Years as Independent Confirmation

Rejected because annual mechanical ordering does not remove program-level
researcher exposure or post-selection reuse.

### Create a Historical Holdout Inside 2015–2026

Rejected for the current candidates because the research program has already
inspected and used that population.

### Confirm a Fixed Top-K

Rejected as the primary design because choosing K and its ranking criterion
would create an additional post-selection layer.

### Confirm Canonical or Cluster Representatives

Rejected because descriptive reduction and clustering do not establish
candidate-level statistical substitutability.

### Invalidate Generation 1

Rejected because the evidence remains valuable for exploration,
reproducibility, retrospective analysis, internal stability, and future
hypothesis planning.

### Freeze the Proposed Bootstrap and 36-Month Horizon Now

Rejected because the estimand/test-statistic binding, dependence assumptions,
power, support requirements, and operational feasibility require separate
review.

## Consequences

### Positive

- Scientific claims receive an auditable and defensible boundary.
- Generation 1 evidence and immutable artifacts retain their exploratory
  value.
- Temporal stability, infrastructure, and independent confirmation remain
  distinct.
- Claim inflation and representative substitution are prohibited.
- Future confirmation has a clear data and identity direction.
- A1/A7 infrastructure can proceed without pretending confirmation is ready.

### Negative

- Independent confirmation must wait for eligible future data.
- Holm correction across 374 hypotheses may have low power.
- Many candidates may ultimately have insufficient evidence.
- Quarantine, exposure, amendment, and release governance add operational
  burden.
- Historical periods cannot be reused as independent confirmation.

### Risks

- Historical `validated edge`, `robust`, or `stable` labels may be read without
  their prospective qualifiers.
- Future data may be accidentally exposed before the confirmation contract is
  complete.
- Consumers may incorrectly transfer confirmation through pattern, cluster,
  equivalence, representative, or attribution relationships.
- Multiplicity control will fail if candidate-level p-values are invalid.

## Relationship to Existing ADRs

This ADR complements ADR-0001 through ADR-0003 and narrows the prospective
interpretation of claims without superseding their implementation decisions.

- ADR-0001 continues to own canonical UTC timestamp storage.
- ADR-0002 continues to define descriptive candidate-pattern-cluster lineage
  and its non-substitution boundary.
- ADR-0003 continues to define threshold-free, post-selection, noncausal
  HP-LOPO evidence.

This ADR introduces no feature, candidate, statistical threshold, artifact
mutation, or historical reclassification inside those studies.

## A1/A7 Return Boundary

A1 and A7 are research-contract infrastructure. They MAY continue only when
they:

- consume frozen Generation 1 inputs;
- do not access future confirmation data;
- do not change the intended 374-candidate confirmation family;
- do not change candidate identities, directions, or masks;
- do not implement confirmation thresholds, p-values, or dispositions; and
- do not describe temporal outputs as independent confirmation.

Upon acceptance and commit of this ADR, the saved milestone
`A1.3 PHYSICAL SCHEMA VALIDATION RED PHASE` is explicitly authorized to
resume within those conditions. This ADR does not itself start A1.3.

## Validation

Review SHALL verify that:

- Generation 1 is neither invalidated nor called independently confirmed;
- walk-forward ordering is not equated with an untouched holdout;
- future unseen and quarantined XAUUSD data are required;
- all 374 raw candidate identities remain the intended family;
- representative and cluster substitution are prohibited;
- temporal stability cannot upgrade candidate claims;
- statistical method, estimand binding, horizon, support, cutoff, quarantine
  implementation, and execution remain deferred;
- Holm is frozen only as multiplicity architecture;
- no future confirmation data or existing scientific artifacts are accessed or
  modified by the ADR workflow; and
- A1.3 is released only under the A1/A7 boundary above.

## Implementation Impact

This decision creates no production code, statistical test, data ingestion,
runner, schema, or result artifact. Future confirmation implementation remains
prohibited until the deferred contracts are accepted.

The only immediate workflow impact is the conditional release of A1.3
physical-schema-validation TDD work over frozen Generation 1 inputs.

## Documentation Impact

This ADR is the authoritative prospective terminology and claim-boundary
record. No separate terminology addendum is required at acceptance. Historical
scientific artifacts and ADR-0001 through ADR-0003 remain unchanged.
