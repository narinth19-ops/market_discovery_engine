# ADR-0005 Scientific Review Meeting Agenda

## Meeting rules

Every meeting must identify in-scope decisions and unresolved dependencies,
record considered and rejected options, verify that prohibited decision
sources were not used, assign evidence work, and update decision records. No
meeting decision is final without independent review.

## Meeting 0 — Governance and Authority Assignment

### Scope

- D01, D32, and D33
- approval, amendment, conflict, and escalation authority

### Required outputs

- named scientific owners and independent reviewers;
- named custody and exposure-ledger authorities;
- approval quorum and conflict declarations; and
- amendment and escalation procedures.

### Exit criteria

Every later decision package has an accountable owner and reviewer.

## Meeting 1 — Claim Boundary, θc and Candidate Direction

### Scope

- D02–D06
- scientific claim language and candidate-direction ownership

### Required outputs

- mathematical estimand proposal;
- observation-level outcome proposal;
- canonical direction-owner proposal;
- within- and across-month aggregation proposals; and
- rejected alternatives and unresolved mathematical questions.

### Exit criteria

The proposed quantity being tested is mathematically unambiguous, or remaining
blockers have named evidence work and owners.

## Meeting 2 — Monthly Evidence and Custody

### Scope

- D07, D08, D16–D19, D29, and relevant parts of D32–D35

### Required outputs

- monthly evidence schema and numeric representation proposal;
- calendar, timezone, support, missingness, and partial-month rules;
- revision and provenance policies; and
- custody and exposure-control requirements.

### Exit criteria

Evidence entering inference can be represented and verified without unresolved
semantic ambiguity.

## Meeting 3 — Inference and Dependence

### Scope

- D09–D13 and D37

### Required outputs

- candidate-level method options and assumptions;
- dependence and p-value validity requirements;
- method-specific deterministic parameters, if applicable; and
- an outcome-independent null-calibration protocol.

### Exit criteria

A candidate-level inference proposal exists with a documented validity
argument; availability of software is not treated as scientific approval.

## Meeting 4 — Horizon, Sufficiency and Feasibility

### Scope

- D14–D18, D36, and D38

### Required outputs

- outcome-independent horizon and stopping proposal;
- evidence-sufficiency and observation-count proposals;
- missingness, retry, and rerun interactions; and
- feasibility and power-review protocols.

### Exit criteria

Method, horizon, and evidence requirements are jointly feasible without use of
prohibited outcomes. Required iteration with Meeting 3 is recorded.

## Meeting 5 — Holm, Non-evaluable Handling and Disposition

### Scope

- D20–D25 and D39

### Required outputs

- complete-family and non-evaluable policies;
- normative Holm pseudocode;
- ordering, tie-breaking, and adjusted-p-value policy;
- disposition mapping and precedence;
- invalidation scope; and
- independent reference-vector plan.

### Exit criteria

Every frozen-family member has deterministic behavior for every valid,
insufficient, and invalid state.

## Meeting 6 — Identity, Determinism and Execution Integrity

### Scope

- D26–D36 and D40

### Required outputs

- canonical owners and identity preimages;
- numeric encoding and confirmation run identity;
- cross-run isolation and retry identity behavior;
- result sealing, no-peeking, and exposure failure rules; and
- mutation and reference-vector specifications.

### Exit criteria

Every result-bearing carrier has one deterministic lineage and cannot mix
facts across contracts, inputs, families, or runs.

## Meeting 7 — Independent Validation and Acceptance

### Scope

- D37–D41 and every remaining OPEN or BLOCKED decision

### Required outputs

- independent statistical, calibration, power, and feasibility reviews;
- Holm, numeric, identity, custody, and exposure verification;
- prohibited-source attestation;
- final owner and reviewer sign-offs; and
- acceptance or explicit blocker recommendation.

### Exit criteria

ADR-0005 is recommended for `Accepted`, or remains `Proposed` with explicit
scientific blockers.
