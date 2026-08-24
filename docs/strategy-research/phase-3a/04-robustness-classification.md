# Phase 3A Robustness Classification

Classification follows this precedence: R6, R5, R3, R4, R1, then R2. A
decision evidence table must show every predicate, source artifact, and result
for every edge.

## Deterministic rules

- **R6 — INSUFFICIENT_EVIDENCE:** input/identity/reconciliation failure, fewer
  than 30 trades, or fewer than three active years.
- **R5 — NO_ECONOMIC_SURVIVAL:** gross cumulative or mean return is
  non-positive, or net cumulative return is non-positive at every strictly
  positive frozen grid level.
- **R3 — TEMPORALLY_FRAGILE:** any fixed segment is non-positive, the frozen
  second half is non-positive, no majority of active years is positive, or at
  least half of the nine rolling three-year windows is non-positive.
- **R4 — STRUCTURALLY_FRAGILE:** gross cumulative return becomes non-positive
  after removing the top `ceil(1%*n)` trades under the frozen contribution
  order.
- **R1 — ROBUSTNESS_PRIORITY:** an independently justified round-trip cost
  reference exists, cumulative and mean net returns remain positive at that
  reference, and no R3/R4 failure applies.
- **R2 — COST_FRAGILE / COST AUTHORITY UNRESOLVED:** gross cumulative and mean
  returns and analytical break-even are positive, but R1 is not established.

Historical cost authority is unavailable at freeze, so assigning R1 without
a separately justified reference is prohibited. The common grid can show
“positive up to hypothetical cost X”; it cannot establish that X is realistic.

## Phase 4 entry

Only R1 may enter controlled strategy optimization, after complete identity
verification. R2 may proceed only to cost-authority acquisition or continued
fixed-strategy diagnostics. R3/R4 remain diagnostic; R5 stops; R6 requires an
evidence-authority review. Independent 36-month confirmation is not a Phase 4
entry condition because the strategy and confirmation tracks remain distinct.
