# ADR-0003: Threshold-Free Evidence-First HP-LOPO Attribution

- Status: Accepted
- Date: 2026-07-27
- Decision Owners: UNKNOWN FROM REPOSITORY EVIDENCE
- Supersedes: None
- Superseded By: None

## Context

Candidate-pattern lineage is descriptive and does not estimate
candidate-specific property contribution. The original Hierarchical Paired
Leave-One-Property-Out (HP-LOPO) proposal compared a focused candidate with
exact lower-depth parents and classified properties using a Practical
Equivalence Margin (PEM).

The repository has no independent scientific source for a numeric PEM.
Calibration review established that selected candidate distributions cannot
supply one without circular post-selection bias. A subsequent design challenge
separated the paired contribution estimand from the practical decision layer
and falsified the assumption that HP-LOPO itself requires PEM.

## Decision

Adopt **Threshold-Free Evidence-First HP-LOPO version 1**.

For each focused depth-4 candidate and each non-base property, compare the child
with its canonical depth-3 immediate parent on the identical 11 scheduled test
years, 2016–2026. Report signed continuous contribution, dispersion, complete
fold evidence, a deterministic paired bootstrap interval, an exact two-sided
zero-null sign-flip p-value, and a continuous global-family BH q-value.

No q-value cutoff or terminal effect class is produced.

## Rationale

The child-minus-parent estimand, uncertainty, provenance, and multiplicity
evidence exist without a utility threshold. Removing the unsupported decision
layer preserves the project's scientific objective while keeping measurement
separate from future decisions.

## Removed Components

- PEM and TOST;
- practical-equivalence decisions;
- Essential, Supporting, Neutral, Potentially Redundant, or categorical
  Negative labels;
- parent-selection-based contribution semantics;
- composite contribution scores and registry actions.

## Retained Components

- exact hierarchical parent identity;
- aligned equal-year child-minus-parent `mean_r` estimand;
- strict complete-fold evidence;
- exact sign-flip and deterministic bootstrap uncertainty;
- one global first-order BH family;
- immutable evidence and fail-closed provenance;
- explicit post-selection and noncausal limitations.

## Invariants

- Candidate identities are parse-then-canonicalized.
- Removing one non-base property creates one immediate parent while preserving
  locked base filters.
- All 11 child-parent test years must be aligned and finite for supported
  inference.
- Unsupported relationships remain explicit and do not enter BH.
- Inputs and outputs are deterministically ordered and provenance-bound.
- Upstream discovery, validation, lineage, canonical, cluster, and registry
  artifacts remain unchanged.

## Scientific Guarantees and Non-guarantees

Evidence fields do not imply practical importance.

p-values do not imply contribution magnitude.

q-values do not create categorical decisions.

Bootstrap intervals do not define equivalence.

Positive contribution does not imply causality.

Candidate-property attribution does not imply trading usefulness.

Version 1 guarantees deterministic descriptive evidence under the stored
hierarchy and source runs. It does not guarantee independent confirmation,
out-of-sample persistence, superiority, dominance, redundancy, or registry
eligibility.

## Architecture Placement

HP-LOPO is an additive downstream research branch consuming immutable child and
parent walk-forward evidence. Candidate-pattern-cluster lineage may be joined
as context but does not calculate contribution.

The first preceding implementation feature creates a deterministic graded
parent-evidence DAG and immutable depth-3 parent evaluation. The workflow name
may use “lattice,” but no global meet/join algebra is assumed.

## Artifact Semantics

Version 1 adds:

- `validated_candidate_property_contribution.csv`;
- `validated_candidate_property_contribution_folds.csv`;
- `validated_candidate_property_contribution.provenance.json`.

The summary records continuous evidence and explicit supported/unsupported
data-validity status. The fold artifact preserves signed annual differences.
Neither artifact may contain practical-importance or significance labels.

## Inference and Q-value Semantics

The exact sign-flip test enumerates all 2,048 sign assignments for 11 paired
years and tests a two-sided zero-change null. A deterministic 1,000-resample
95% percentile bootstrap describes uncertainty.

All supported first-order contrasts form one global BH family. Q-values are
continuous evidence only; `is_significant` is not emitted.

## Fold Completeness

All test years 2016–2026 must be aligned and finite. Incomplete relationships
remain Unsupported data-validity rows with null scientific statistics. No
imputation, weighting, partial-fold estimate, or missing-at-random assumption
is allowed.

## Interaction Decision

Second-order interactions are deferred to version 2. Version 1 makes no
interaction claim and requires no grandparent evidence.

## Provenance Requirements

Child, parent, and parent-edge evidence use immutable run IDs and SHA-256
manifests bound to Git, configuration, observation inventory, scheduled and
partial-year policy, method versions, fold policy, bootstrap seed policy, BH
family, and schemas. Paths, timestamps, hosts, and output-derived values are
excluded from scientific identity.

## Alternatives Considered

### Retain PEM-Based Classification

Rejected because no independent calibration exists and the classification is
not necessary for attribution.

### Use Selected Candidate Deltas to Calibrate PEM

Rejected because winner's curse, multiplicity, survivorship, and
post-selection conditioning make the calibration circular.

### Replace PEM with a Composite or Significance Score

Rejected because weights or cutoffs would reintroduce unsupported decisions.

### Defer All Attribution

Rejected because continuous paired evidence is mathematically complete without
practical classification.

## Consequences

### Positive

- Attribution can proceed without arbitrary utility.
- Raw evidence remains reusable by future calibrated decision layers.
- Architecture and testing are simpler than the categorical design.
- Existing artifacts and registries remain backward compatible.

### Negative

- Version 1 cannot call a property equivalent, redundant, essential, or
  supporting.
- Continuous evidence requires careful researcher interpretation.
- Sign-flip and bootstrap assumptions must remain visible.
- A controlled immutable parent-evidence run is required before production.

### Risks

- Consumers may mistake small q-values for practical importance.
- Consumers may treat positive estimates as causal or useful for trading.
- Mixed or mutable parent evidence could invalidate the paired comparison.

## Validation

Tests must establish canonical parent construction, complete edge/parent
reconciliation, strict fold alignment, deterministic descriptive statistics,
exact sign-flip behavior, bootstrap reproducibility, one global BH family,
continuous q-values, exact schemas, provenance failure behavior, atomic
publication, and absence of prohibited categorical fields.

## Future Calibrated Decision Layer

A later independently calibrated layer may consume immutable version-1
evidence. It requires a new ADR, workflow identity, schema, and artifact and
must not overwrite or reinterpret historical evidence.

## Implementation Impact

Implementation proceeds as separate commits for:

1. immutable parent-evidence lattice and parent evaluation;
2. exact paired sign-flip evidence;
3. threshold-free candidate-property analysis;
4. contribution artifact and provenance publication.

No migration is required because all outputs are additive.

## Documentation Impact

- `docs/spec/04_STATISTICS.md` records threshold-free inference semantics.
- `docs/spec/07_ARTIFACTS.md` records the new artifact contracts.
- `docs/spec/10_DECISIONS.md` registers this ADR.
- `docs/spec/13_GLOSSARY.md` defines threshold-free HP-LOPO.
