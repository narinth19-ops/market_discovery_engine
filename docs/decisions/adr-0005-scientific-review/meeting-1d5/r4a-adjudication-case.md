# R4-A Adjudication Case

This is a complete candidate specification **PROPOSED_FOR_ADJUDICATION**. Details
not explicitly historical are not authority.

## Proposed mechanics

- Algorithm: historical binary64 F1 definitions plus expanding empirical
  tertiles at probabilities `1/3` and `2/3` with historical right-inclusive
  category intervals and frozen labels.
- Eligibility cutoff: an immutable custody-owned `eligibility_cutoff` instant;
  initialization inputs must have authoritative availability time strictly
  before it. The calendar value must be populated and signed before review can
  become operative.
- Initialization: INIT-B/D candidate—seed with the last verified historical
  expanding state, then incorporate only content-identified market inputs that
  are available before the cutoff in canonical event-time order.
- Minimum state: at least one finite source value and strictly ordered tertile
  boundaries; otherwise regime classification is `UNAVAILABLE`.
- Update schedule: observation-by-observation in canonical event-time order.
- Self-influence: observation `O_t` is classified with `state_{t-1}`; its
  eligible source feature updates state only afterward.
- Quantile estimation: exact historical empirical quantile algorithm and
  binary64 policy; duplicate boundaries follow a separately declared
  unavailable/degenerate-state rule, not discretionary relabeling.
- Equality: frozen historical boundary inclusion; labels remain closed and
  case-sensitive.
- State: one shared state per regime dimension for all 374 candidates; no
  candidate-specific fitting.
- Outcomes: never enter initialization, fitting, transitions or model choice.
- Revisions: one frozen revision-consistent source lineage; changed accepted
  bytes require new state and run identities rather than overwrite.
- Sealing: initialization and transition contract freeze before eligibility;
  state snapshots are immutable and replay-verifiable.

Observation-by-observation prospective updating and the INIT-B/D combination
are **PROPOSED_FOR_ADJUDICATION**, not historically authorized. The historical
run updated state on yearly processing boundaries; the proposal makes the
causal transition fully inspectable but requires reviewer judgment about
semantic continuity.

## Strengths

- preserves relative, expanding past-only regime interpretation;
- remains causal and outcome-independent;
- accommodates structural scale drift without changing category vocabulary;
- one deterministic common state can be audited.

## Assumptions and limitations

- transformation rule, not fixed numbers, is the candidate concept;
- identical raw values at different dates may receive different labels;
- initialization materially influences early evidence;
- dynamic normalization may hide absolute structural shifts;
- state, revisions and transitions create larger audit burden;
- adding a prospective transition not frozen in ADR-0004 may constitute a new
  candidate semantic rule.

## Identity consequence

Algorithm, initialization, transition contract and evolving state must have
separate identities. The transition law becomes part of D03a candidate
semantics if R4-A is selected.
