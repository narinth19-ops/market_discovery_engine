# ADR-0005 Decision Owner Registry

## Status vocabulary

- `OPEN` — no approved decision or assigned authority
- `OWNER_ASSIGNED` — accountable owner and reviewer assigned
- `IN_REVIEW` — formal scientific review in progress
- `APPROVED` — owner and independent reviewer approved the decision
- `BLOCKED` — dependencies prevent a valid decision
- `FROZEN` — approved decision is bound by the accepted statistical contract

No item may move directly from `OPEN` to `FROZEN`.

## Registry

| ID | Scientific decision | Proposed owner | Independent reviewer | Dependencies | Approval evidence | Final status |
|---|---|---|---|---|---|---|
| D01 | Scientific governance and decision ownership | TBD | TBD | None | Pending | OPEN |
| D02 | Mathematical definition of θc | TBD | TBD | Claim boundary | Pending | OPEN |
| D03 | Observation-level candidate outcome | TBD | TBD | D02 | Pending | BLOCKED |
| D04 | Candidate direction canonical owner | TBD | TBD | D02, D03 | Pending | OPEN |
| D05 | Within-month aggregation | TBD | TBD | D02, D03 | Pending | BLOCKED |
| D06 | Across-month aggregation | TBD | TBD | D02, D05 | Pending | BLOCKED |
| D07 | Monthly numeric representation | TBD | TBD | D03, D05, D06 | Pending | BLOCKED |
| D08 | Calendar-month and timezone boundary | TBD | TBD | Future-input contract | Pending | OPEN |
| D09 | Candidate-level inference method | TBD | TBD | D02, D05–D07 | Pending | BLOCKED |
| D10 | Dependence model | TBD | TBD | D06, D09 | Pending | BLOCKED |
| D11 | Candidate-level p-value construction | TBD | TBD | D09, D10 | Pending | BLOCKED |
| D12 | Resampling or block policy, if applicable | TBD | TBD | D09–D11 | Pending | BLOCKED |
| D13 | Deterministic seed policy, if applicable | TBD | TBD | D12, run identity | Pending | BLOCKED |
| D14 | Fixed confirmation horizon | TBD | TBD | D09–D11, feasibility | Pending | BLOCKED |
| D15 | Minimum supported months | TBD | TBD | D09–D11, D14 | Pending | BLOCKED |
| D16 | Minimum observations per month | TBD | TBD | D03, D05, D15 | Pending | BLOCKED |
| D17 | Missing-month policy | TBD | TBD | D08, D14–D16 | Pending | BLOCKED |
| D18 | Partial-month policy | TBD | TBD | D08, D14–D17 | Pending | BLOCKED |
| D19 | Dataset revision policy | TBD | TBD | Custody authority | Pending | OPEN |
| D20 | Non-evaluable candidate policy | TBD | TBD | D11, D15–D18 | Pending | BLOCKED |
| D21 | Normative Holm procedure | TBD | TBD | D11, D20 | Pending | BLOCKED |
| D22 | Holm ordering and tie breaking | TBD | TBD | D07, D21 | Pending | BLOCKED |
| D23 | Adjusted p-value publication policy | TBD | TBD | D21, D22 | Pending | BLOCKED |
| D24 | Disposition mapping and precedence | TBD | TBD | D20–D23 | Pending | BLOCKED |
| D25 | Candidate/family/run invalidation scope | TBD | TBD | D17–D24 | Pending | BLOCKED |
| D26 | Family identity authority | TBD | TBD | ADR-0004 | Pending | OPEN |
| D27 | Statistical contract identity | TBD | TBD | All normative decisions | Pending | BLOCKED |
| D28 | Confirmation run identity | TBD | TBD | D26, D27 | Pending | BLOCKED |
| D29 | Monthly evidence identity | TBD | TBD | D03–D08 | Pending | BLOCKED |
| D30 | Candidate evaluation identity | TBD | TBD | D09–D13, D27–D29 | Pending | BLOCKED |
| D31 | Family evaluation and decision identities | TBD | TBD | D20–D30 | Pending | BLOCKED |
| D32 | Future-data custody authority | TBD | TBD | ADR-0004 | Pending | OPEN |
| D33 | Exposure-ledger authority | TBD | TBD | D32 | Pending | OPEN |
| D34 | No-peeking enforcement | TBD | TBD | D32, D33 | Pending | BLOCKED |
| D35 | Exposure failure semantics | TBD | TBD | D25, D32–D34 | Pending | BLOCKED |
| D36 | Retry and rerun policy | TBD | TBD | D14, D19, D25, D28 | Pending | BLOCKED |
| D37 | Null calibration validation plan | TBD | TBD | D09–D13 | Pending | BLOCKED |
| D38 | Power and feasibility plan | TBD | TBD | D09–D22 | Pending | BLOCKED |
| D39 | Holm reference vectors | TBD | TBD | D20–D23 | Pending | BLOCKED |
| D40 | Identity and mutation vectors | TBD | TBD | D27–D31 | Pending | BLOCKED |
| D41 | Final scientific acceptance | TBD | TBD | D01–D40 | Pending | BLOCKED |

## Approval evidence

Approval evidence must link to the corresponding decision record, meeting
minutes, scientific-owner approval, independent-review approval, and the
normative ADR section. A convenient implementation or existing library is not
approval evidence.
