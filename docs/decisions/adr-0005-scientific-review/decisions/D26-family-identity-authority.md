# D26 — Family Identity Authority

- Status: **RECOMMENDED_PENDING_GOVERNANCE**
- Dependencies: ADR-0004, D01

## Decision question

What immutable authority identifies the complete confirmation family?

## Recommendation

Use the exact set of 374 canonical identifiers in content-identified S04 where
`is_significant=True`, as required by ADR-0004. Ordering is canonical
serialization only. A later additive semantic identity must describe itself as
a new materialization event under R6.

## Invariants

- exactly 374 unique canonical names;
- no addition, deletion, replacement, ranking, or representative substitution;
- exact S04 content identity and ADR-0004 reference;
- no future confirmation outcome input.

## Approval

Scientifically resolved at the evidence level but not formally approved because
governance authority and quorum are absent.

## Feature-authority relationship

D26 identifies family membership only. It must not imply that historical F1/F2
or a prospective F3 rule is already part of family identity. D03a must bind its
own feature-algorithm and feature-state authorities without mutating D26.

Meeting 1D.3 further requires a single common feature authority across all 374
members. Candidate-specific feature state or application rules are prohibited;
this constraint does not alter D26 membership.

Meeting 1D.4 does not alter family membership. The unresolved R1/R4 decision
changes the interpretation of regime predicate application, not the 374-member
set, and therefore remains under D03a rather than D26.
