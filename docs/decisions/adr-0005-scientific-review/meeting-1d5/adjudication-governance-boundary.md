# Adjudication Governance Boundary

## Separation of authorities

An independent scientific recommendation does not approve D03a. Formal
acceptance requires the governance roles, conflict review, quorum and veto
rights defined by the ADR-0005 workspace.

Current state:

- D01 governance ownership: not approved;
- D32 data custody authority: not approved;
- D33 exposure authority: not approved;
- independent statistical reviewer: not assigned;
- governance model/quorum: not approved.

Accordingly, the packet may reach `SCIENTIFIC_RECOMMENDATION_AVAILABLE` only
after a genuine reviewer completes the form. D03a would remain
`PENDING_GOVERNANCE_APPROVAL` until formal ratification.

## Independence requirements

The adjudicator discloses Generation 1, selection, implementation and
publication conflicts, future-data access and prior model preference. The
reviewer must not have accessed future confirmation outcomes. A reviewer cannot
be fabricated, and the packet author or GPT is not deemed independent by
default.

## Permitted evidence

ADR-0001, ADR-0004, Meetings 1D.1–1D.4, methodological theory/literature,
scientific-semantics reasoning and outcome-free thought experiments.

## Prohibited evidence

Generation 1 model-performance comparison, future outcomes/support, desired
confirmation count, power advantage, publication objective and implementation
convenience.

## Initialization consequence

Initialization remains **INITIALIZATION_STILL_OPEN** until adjudication:

- ADJ-R1 naturally points to verified historical fitted state;
- ADJ-R4 requires the minimum pre-lock history/state specified by its transition
  law;
- ADJ-H derives initialization from its exact primary semantics;
- ADJ-N/U leaves initialization unresolved.
