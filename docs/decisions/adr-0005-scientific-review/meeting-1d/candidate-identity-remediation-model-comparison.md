# Candidate Identity Remediation Model Comparison

Status: **RECOMMENDED_PENDING_GOVERNANCE**

## Remediation principle

The proposed principle is scientifically valid: a new identity-bearing
authority may truthfully materialize the already-frozen ADR-0004 family when it
is explicitly a new authority event, preserves exact membership, retains
historical provenance, leaves unresolved semantics unresolved, and occurs
before eligible future-data exposure.

Decision status: **RECOMMENDED_PENDING_GOVERNANCE**. The governance framework
has no assigned approval authority, so this review cannot label the principle
approved.

## Model comparison

Scores use `STRONG`, `CONDITIONAL`, or `WEAK`.

| criterion | M1 retrofit SHA | M2 additive semantic authority | M3 replace manifest | M4 clarify ADR first | M5 new preregistration | M6 remain blocked |
|---|---|---|---|---|---|---|
| exact family preservation | CONDITIONAL | STRONG | CONDITIONAL | STRONG | STRONG | STRONG by non-use |
| no reselection | CONDITIONAL | STRONG | CONDITIONAL | STRONG | STRONG if sealed | STRONG |
| provenance honesty | WEAK | STRONG | CONDITIONAL | STRONG | STRONG | STRONG |
| semantic identity strength | CONDITIONAL | STRONG and layered | STRONG | not an identity model | STRONG | none |
| avoids false SHA recovery | WEAK | STRONG | STRONG | STRONG | STRONG | STRONG |
| no future outcomes | possible | required | required | required | required | STRONG |
| ADR-0004 compatibility | WEAK | STRONG | CONDITIONAL | STRONG | STRONG | STRONG |
| ADR-0005 compatibility | CONDITIONAL | STRONG | CONDITIONAL | preparatory | STRONG | blocked |
| pre-eligibility freeze | possible | STRONG | possible | STRONG | STRONG | n/a |
| verifier feasibility | STRONG | STRONG | STRONG | n/a | STRONG | n/a |
| auditability | WEAK | STRONG | CONDITIONAL | STRONG | STRONG | STRONG |
| minimal reinterpretation | WEAK | STRONG | WEAK | STRONG | CONDITIONAL | STRONG |
| unresolved facts remain unresolved | WEAK | STRONG through layers | CONDITIONAL | STRONG | STRONG | STRONG |
| cross-run lineage safety | CONDITIONAL | STRONG | CONDITIONAL | preparatory | STRONG | n/a |
| reproducibility | CONDITIONAL | STRONG | STRONG | preparatory | STRONG | n/a |

## Model findings

### M1 — retrofit existing SHA-only identity

Rejected as a recommendation. It risks describing newly invented member SHAs
as historical continuity, while the R6 finding proves no such members were
materialized. Compatibility does not justify provenance misstatement.

### M2 — new additive Candidate Semantic Authority

Recommended pending governance. It preserves the canonical family, records a
new materialization event honestly, keeps the old carrier traceable, permits
layered enrichment, and provides deterministic verifier boundaries without
pretending to recover old SHA meaning.

### M3 — replace confirmation manifest authority

Not recommended now. It simplifies the future model but erases useful
architectural history and creates avoidable compatibility ambiguity. M2 can
make semantic authority canonical without deleting the historical carrier.

### M4 — ADR-0004 clarification first

Recommended as a supporting provenance action, not the primary identity model.
ADR-0004 already fixes the 374-family membership, but a transparent addendum
should name the exact source view/artifact and record that later SHA-only
members were never materialized.

### M5 — new confirmation preregistration

Required later as the full execution freeze, but unnecessarily broad as the
solution to this identity-governance issue alone. It must consume the resolved
semantic authority rather than reopen candidate membership.

### M6 — remain blocked

Mandatory fallback until governance approves a defensible model and all
material identity inputs are specified. It is not the preferred end state.

## Recommendation

**M2 with an M4 clarifying addendum**, both pending governance. M2 is the model;
M4 documents the source authority. This combination preserves scientific
membership without false historical SHA continuity or premature predicate and
direction claims.
