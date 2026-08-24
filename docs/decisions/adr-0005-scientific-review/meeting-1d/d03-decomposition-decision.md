# D03 Decomposition Decision

Decision: **APPROVE_DECOMPOSITION — RECOMMENDED_PENDING_GOVERNANCE**

## Structure

### D03a — Candidate Observation Selection Authority

Owns only the deterministic predicate answering whether observation `x`
belongs to frozen candidate `c`. It includes feature schema, feature/bucket
production references, normalization, comparison, typing, null/unknown value,
missing-column, and failure semantics.

Current state: **BLOCKED_BY_PREDICATE_SEMANTICS**.

### D03b — Confirmation Observation-Level Outcome Definition

Owns only the numerical outcome measured on observations selected by D03a,
including transformation, direction application if approved, horizon linkage,
and provenance.

Current state: **BLOCKED_BY_SCIENTIFIC_CHOICE**.

## Rationale

Selection and measurement are scientifically distinct. Changing D03a changes
the observation population; changing D03b changes the measured quantity. A
single identity would obscure which scientific fact changed and could allow an
outcome implementation to redefine candidate membership.

The decomposition does not select either contract and does not authorize code.
It is recommended because it improves scientific ownership, mutation detection,
and layered identity safety without choosing a statistical method.

## Decision-record consequence

No `APPROVED` decision record is created because governance approval authority
is absent. The existing proposal remains the controlling review record until
formal sign-off.
