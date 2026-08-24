# F3 Scientific Decision Surface

## Decision inventory

| choice | classification | dependency |
|---|---|---|
| exact eight historical F1/F2 definitions | ALREADY_FROZEN as historical evidence | none |
| UTC timestamp interpretation | ALREADY_FROZEN | ADR-0001 |
| recovered historical regime boundaries | HISTORICALLY_PROVEN_BUT_F3_OPEN | F3 model |
| fixed breakout/PDH/PDL cuts | HISTORICALLY_PROVEN_BUT_F3_OPEN | numeric/null contract |
| historical session/weekday rules | HISTORICALLY_PROVEN_BUT_F3_OPEN | failure/revision policy |
| initialization source and cutoff | NEW_SCIENTIFIC_DECISION_REQUIRED | D19, D32 |
| reuse versus prospective regime updates | NEW_SCIENTIFIC_DECISION_REQUIRED | custody and scientific comparison |
| update order and self-influence | NEW_SCIENTIFIC_DECISION_REQUIRED | observation-time contract |
| common shared state | NEW_SCIENTIFIC_DECISION_REQUIRED, strongly constrained by non-adaptation | governance |
| numeric precision/coercion | NEW_SCIENTIFIC_DECISION_REQUIRED | validation plan |
| unavailable versus invalid classification | NEW_SCIENTIFIC_DECISION_REQUIRED | D16–D20, D25 |
| missing source observations | DEPENDENT_ON_LATER_D17_D18_D19_D25 | D17/D18/D19/D25 |
| source corrections and state rewrites | DEPENDENT_ON_LATER_D19_D25 | D19/D25 |
| state custody and sealing | GOVERNANCE_DEPENDENT | D32/D33 |
| mutation after eligibility lock | GOVERNANCE_DEPENDENT; prohibited absent new authority | D25/D32 |
| exposure failure | DEPENDENT_ON_LATER_D25 and D35 | D25/D35 |

## Required invariants

I1–I12 from the meeting brief are required. Additional invariants are:

- **I13:** one canonical feature vector is computed before any candidate mask;
- **I14:** feature state and transition rules are candidate-independent;
- **I15:** algorithm, initialization and evolving state have distinct immutable
  lineage;
- **I16:** unavailable and structurally invalid classifications remain distinct
  from predicate false;
- **I17:** state updates consume only source facts permitted by the frozen
  observation-time and custody contract;
- **I18:** no retry, correction or replay may silently replace a sealed state
  sequence;
- **I19:** category vocabularies and boundary equality are closed and explicit;
- **I20:** the model is selected without Generation 1 outcome optimization or
  future confirmation evidence.

Scientific invariants: **COMPLETE AND READY FOR FORMAL REVIEW**, pending
governance. They constrain acceptable models but do not select one.
