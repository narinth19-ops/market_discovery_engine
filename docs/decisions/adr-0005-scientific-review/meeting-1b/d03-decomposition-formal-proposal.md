# D03 Decomposition Formal Proposal

- Current decision: D03 — Observation-level candidate outcome
- Proposal status: **PROPOSED — NOT APPROVED**

## Current D03 issue

D03 conflates two scientific boundaries:

1. membership of an observation in candidate `c`; and
2. the future response quantity measured for that observation.

The first preserves candidate meaning. The second helps define the
confirmation estimand and inference target. They have different authorities,
dependencies, and failure consequences.

## Proposed decomposition

### D03a — Candidate Observation Selection Authority

Normative question:

> Which frozen candidate-definition facts determine whether an eligible
> observation belongs to candidate `c`?

Expected ownership includes canonical predicates, feature transformations,
mask composition, and observation-selection semantics. It excludes outcome,
estimand, and inference choices.

### D03b — Confirmation Observation-Level Outcome Definition

Normative question:

> Once an observation belongs to candidate `c`, what preregistered
> confirmation-specific quantity is measured on that observation?

Expected ownership includes response variable, direction alignment, horizon or
path rule, normalization, and missing/nonfinite outcome semantics as later
scientifically approved. No option is selected here.

## Rationale

- Candidate identity must remain stable across statistical methods.
- Mask substitution is a semantic lineage failure, not merely a statistical
  configuration change.
- Outcome and horizon choices are coupled to D02, D05, D06, dependence, and
  inference.
- The decomposition prevents historical `outcome_value` from becoming
  confirmation authority by field-name inheritance.
- D03a can be resolved from candidate authority evidence while D03b requires
  scientific review.

## Dependency graph before

```text
D03 Observation-level candidate outcome
        ├── historical candidate provenance
        ├── D04 direction
        ├── outcome generator
        └── horizon/transformation
                 ↓
D02, D05, D06
```

## Dependency graph after

```text
Manifest + Candidate Semantic Authority
        ↓
D03a Candidate Observation Selection Authority
        ↓
eligible observations for candidate c
        +
D04 Candidate Direction Authority
        +
D03b Confirmation Observation-Level Outcome Definition
        ↓
D02 Estimand
        ↓
D05 Within-month aggregation
        ↓
D06 Across-month aggregation
        ↓
Inference and evidence decisions
```

## Effect on Meeting 1 sequencing

1. Resolve Option B architecture and semantic identity binding.
2. Recover and approve D03a mapping/mask authority.
3. Resolve D04 direction authority and provenance.
4. Review D03b outcome options.
5. Resolve D02, D05, and D06 jointly with later inference dependencies.

## Decision matrix impact

Proposed, not applied:

| Entry | Proposed state | Meaning |
|---|---|---|
| D03 | DECOMPOSED_PENDING_APPROVAL | Historical umbrella decision retained for traceability |
| D03a | BLOCKED_BY_REPOSITORY_EVIDENCE | Candidate Observation Selection Authority |
| D03b | READY_FOR_SCIENTIFIC_REVIEW | Confirmation Observation-Level Outcome Definition |

## Registry migration proposal

After explicit decomposition approval only:

1. retain D03 as a non-normative parent/history record;
2. add D03a and D03b without renumbering D04–D41;
3. mark D03 `DECOMPOSED` with links to both child decisions;
4. move mask/selection dependencies to D03a;
5. move outcome/horizon dependencies to D03b;
6. update D02, D05, D06, D09, D14, D29, and D30 dependencies; and
7. preserve all prior D03 review documents unchanged as decision history.

The main registry must not be rewritten until approval.

## Formal approval question

Should D03 be decomposed into D03a and D03b under the boundary above, with D03
retained as historical decision lineage?

No answer is assumed.
