# D04 Direction Authority Formal Proposal

- Decision: D04 — Candidate Direction Canonical Authority
- Status: **PREPARED FOR FORMAL REVIEW — NOT APPROVED**

## Repository evidence

The reviewed repository contains:

- historical candidate predicates without a direction dimension in the
  reviewed Generation 1 configuration;
- event-level signal direction;
- generator-specific trade direction;
- an unaligned forward-return generator;
- descriptive temporal reference direction; and
- ADR-0004's prohibition on changing candidate direction after future-data
  exposure.

The current confirmation manifest contains only candidate SHA identities. No
accepted mapping binds one candidate-level direction or derivation rule to all
374 members.

## Direction case analysis

### Case 1 — Intrinsic to candidate construction

Possible in principle, but not established for the frozen family by current
confirmation authority.

### Case 2 — Deterministic from historical metadata

Possible in principle, but no accepted complete derivation rule or mapping was
identified.

### Case 3 — Selected using Generation 1 outcomes

Possible in principle. Repository evidence reviewed does not establish the
exact selection rule, timing, or complete direction inventory. This case must
not be inferred merely from historical sign fields.

### Case 4 — Absent and not reconstructable

This is the current classification at the accepted confirmation-authority
level. It means the current authority cannot reconstruct direction; it does not
prove that no historical direction ever existed.

```text
CURRENT AUTHORITY CLASSIFICATION: CASE 4
```

## Normative meaning of ADR-0004

ADR-0004 supplies a prohibition: once a legitimate historical/preregistered
direction is established, future data cannot reverse or replace it.

ADR-0004 does not supply the missing direction values or derivation. It
explicitly defers the candidate direction inventory. Therefore its phrase
“preserve candidate direction” cannot by itself populate D04.

## Outcome-derived direction consequence

If later evidence proves that direction was selected from Generation 1
exploratory outcomes, scientific owners may consider freezing that selected
historical direction as a preregistered future hypothesis fact. Approval would
need to state explicitly that:

- direction provenance is exploratory and outcome-derived;
- Generation 1 effect magnitude is not confirmation evidence;
- the direction rule and mapping are auditable;
- direction is frozen before future-data exposure;
- future data cannot re-select direction; and
- failure to recover the exact mapping cannot be filled from future outcomes.

This interpretation is not approved here.

## Normative approval question

For every frozen candidate, which of Cases 1–4 applies, what exact direction or
derivation is authoritative, when was it established, and may an
outcome-derived Generation 1 direction be preregistered as the fixed
confirmation direction without changing the scientific candidate claim?

The approval must be family-complete rather than based on selected candidates.

## Future-data prohibition

No direction value, missing mapping, ambiguity, or tie may be resolved using:

- future outcome sign;
- future effect magnitude;
- future support;
- future p-value or disposition; or
- desired confirmation count.

## Provenance requirements

- frozen candidate identity;
- historical canonical candidate definition;
- direction value or deterministic derivation;
- source artifact and source-run identities;
- time/order evidence showing when direction was established;
- intrinsic versus outcome-derived classification;
- outcome alignment or transformation identity where relevant;
- independent review before future exposure; and
- semantic authority identity binding.

## Unresolved scientific implications

- whether a candidate is intrinsically directional;
- whether direction belongs to candidate semantics or hypothesis semantics;
- whether outcome-derived direction preserves or changes candidate meaning;
- treatment of candidates with missing or neutral direction;
- relationship between direction and D03b outcome definition; and
- invalidation scope when direction cannot be recovered.

## Readiness

```text
D04: BLOCKED_BY_REPOSITORY_EVIDENCE
FORMAL QUESTION: PREPARED
APPROVED: NO
```
