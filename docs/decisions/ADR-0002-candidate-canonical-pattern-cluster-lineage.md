# ADR-0002: Candidate to Canonical Pattern and Cluster Lineage

- Status: Accepted
- Date: 2026-07-27
- Decision Owners: UNKNOWN FROM REPOSITORY EVIDENCE
- Supersedes: None
- Superseded By: None

## Context

Validated candidate edges, canonical patterns, and canonical-pattern clusters
are separate repository entities. Candidate registries contain complete
candidate predicates and their statistical, temporal, stability, and survival
evidence. Pattern analysis aggregates lower-order predicates across candidates.
Clustering groups selected canonical patterns by similarity.

Focused depth-4 research produced equal-depth candidates. No candidate in that
universe is a strict subset of another, so candidate parent-child dominance
cannot be inferred from that universe. The repository nevertheless needs a
durable way to trace candidates to canonical patterns and their clusters.

## Decision

The repository SHALL provide a deterministic, descriptive
Candidate-to-Canonical-Pattern-to-Cluster lineage artifact.

A candidate belongs to a canonical pattern when the normalized pattern
predicate set is a subset of the normalized candidate predicate set. The same
locked-base-filter normalization used by canonical pattern analysis MUST be
used for lineage.

Every input candidate MUST receive exactly one disposition:

- one or more `contains_canonical_pattern` rows; or
- exactly one `no_canonical_pattern` row.

Candidate membership does not imply dominance, equivalence, redundancy,
statistical superiority, causal contribution, or candidate replacement.

A Canonical Pattern does not replace a Candidate. A Cluster does not replace a
Candidate. Candidate registry, canonical-pattern, and cluster semantics remain
unchanged.

## Rationale

Set membership is deterministic and auditable without creating a statistical
claim. It provides traceability while preserving the distinct units used by
candidate validation, pattern aggregation, and cluster analysis.

Pattern dominance remains valid within its existing contract because it
compares aggregated immediate parent-child patterns using posterior confidence
and posterior lift. Those quantities cannot be transferred to complete
candidate dominance without an independently approved comparison policy.

## Invariants

- Candidate, canonical pattern, and cluster identities remain distinct.
- Candidate registry rows MUST NOT gain canonical or dominance status from
  lineage membership.
- Every canonical pattern referenced by lineage MUST have exactly one matching
  cluster assignment.
- Matched rows MUST be unique by candidate and canonical pattern.
- A candidate MUST NOT have both a matched and no-match disposition.
- Output ordering and lineage identifiers MUST be deterministic.
- Lineage provenance MUST identify code, normalized parameters, source run,
  and byte hashes of all input artifacts.
- Paths, timestamps, host state, environment state, output hashes, and
  output-derived metrics MUST NOT affect the lineage run ID.

## Alternatives Considered

### Assign Candidate Status from Canonical Pattern Membership

Rejected because aggregated pattern evidence does not establish candidate
dominance or superiority.

### Retain Pattern Artifacts Without Candidate Lineage

Safe but rejected as incomplete because candidate-to-pattern traceability would
remain implicit and unauditable.

### Conditional Contribution Testing

Deferred. It requires a predeclared estimand, uncertainty calculation,
dependence handling, and multiple-testing policy.

### Independently Validated Lower-depth Parents

Deferred. Independent parent significance alone does not estimate the
incremental child-minus-parent contribution.

### Candidate Equivalence Classes

Deferred. The repository has no accepted practical-equivalence margin or
equivalence test.

## Consequences

### Positive

- Candidate-to-pattern and cluster traceability becomes reproducible.
- Every candidate has an explicit lineage disposition.
- No new statistical tests or registry mutation are introduced.
- Existing artifacts and APIs remain backward compatible.
- Matching is bounded and EC2-safe.

### Negative

- One candidate can produce multiple lineage rows.
- Consumers must preserve the descriptive-only interpretation.
- A new CSV and provenance sidecar become durable artifact contracts.
- Candidate-level canonicalization remains deferred.

## Risks

- Consumers may incorrectly treat membership as candidate dominance.
- Using different base-filter normalization would create false matches.
- Mismatched canonical-pattern and cluster inputs could corrupt lineage unless
  processing fails closed.

## Validation

Tests MUST cover exact normalized containment, locked-base-filter handling,
complete candidate disposition, cluster reconciliation, duplicate rejection,
deterministic ordering, exact output schema, provenance identity, custom output
paths, and failure without partial final artifacts.

Related canonical selector, dominance, cluster, registry, and provenance tests
MUST continue to pass.

## Implementation Impact

The implementation adds a standalone lineage builder and runner. It does not
modify discovery, statistical validation, FDR, edge selection, canonical
pattern selection, clustering, or registry construction.

The output is:

- `validated_edge_candidate_pattern_lineage.csv`;
- `validated_edge_candidate_pattern_lineage.provenance.json`.

The runner consumes the selection report, canonical patterns, clusters,
candidate configuration, and validation provenance sidecar.

## Non-goals

- Candidate dominance, equivalence, redundancy, superiority, ranking, removal,
  or replacement.
- Registry mutation or schema migration.
- Discovery or statistical-validation regeneration.
- Changes to canonical pattern or cluster policy.

## Documentation Impact

- `docs/spec/07_ARTIFACTS.md` records the lineage artifact and sidecar.
- `docs/spec/10_DECISIONS.md` registers this ADR.
- `docs/spec/13_GLOSSARY.md` distinguishes descriptive lineage from dominance.
