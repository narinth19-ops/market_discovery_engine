# ADR-0005 Approval Checklist

## Governance

- [ ] Scientific decision owners are named.
- [ ] Independent statistical reviewers are named.
- [ ] Data-custody and exposure-ledger authorities are named.
- [ ] Approval quorum, amendment procedure, and conflicts are recorded.

## Forbidden decision sources

- [ ] Generation 1 outcomes were not used to resolve OPEN decisions.
- [ ] Future confirmation outcomes were not inspected.
- [ ] Candidate rankings were not used.
- [ ] A desired confirmation count was not used.
- [ ] Publication objectives were not used.
- [ ] Implementation convenience was not used.
- [ ] Every decision record lists its evidence sources.
- [ ] Independent reviewers verified these restrictions.

## Scientific definitions

- [ ] θc is mathematically defined.
- [ ] Observation-level candidate outcome is defined.
- [ ] Candidate-direction authority is frozen.
- [ ] Within- and across-month aggregation are defined.
- [ ] Weighting, numeric representation, calendar, and timezone are defined.

## Inference

- [ ] Null and alternative hypotheses are defined.
- [ ] Candidate-level statistic and p-value construction are defined.
- [ ] Dependence assumptions and handling are documented.
- [ ] Finite-sample behavior is reviewed.
- [ ] Resampling, block, and seed policies are frozen or explicitly inapplicable.

## Evidence and horizon

- [ ] Confirmation horizon is fixed independently of outcomes.
- [ ] Supported-month and observation-count requirements are approved.
- [ ] Partial- and missing-month policies are approved.
- [ ] Dataset revision, retry, and rerun policies are approved.
- [ ] Optional stopping is prohibited by the contract.

## Multiplicity and dispositions

- [ ] All 374 candidates remain represented.
- [ ] Non-evaluable handling is approved.
- [ ] Holm procedure, ordering, and tie breaking are normative.
- [ ] Adjusted-p-value policy is defined.
- [ ] All four dispositions and their precedence are defined.
- [ ] Candidate/family/run invalidation scope is defined.

## Identity and integrity

- [ ] Family and candidate-direction identity authorities are approved.
- [ ] Statistical contract and confirmation run preimages are approved.
- [ ] Evidence, evaluation, family, and decision preimages are approved.
- [ ] Cross-run mixing and stale identities are rejected.
- [ ] Result sealing and no-peeking enforcement are approved.
- [ ] Exposure failure semantics are approved.

## Validation

- [ ] Null calibration and Type-I error behavior are reviewed.
- [ ] Dependence, missingness, and non-evaluable cases are stress-tested.
- [ ] Power and feasibility review is complete.
- [ ] Holm reference vectors are independently verified.
- [ ] Numeric, cross-platform, identity, and mutation vectors are verified.
- [ ] No future confirmation outcomes were used in validation.

## Approval

- [ ] Every blocking decision is resolved.
- [ ] Every selected decision has a complete record.
- [ ] Rejected options and rationales are recorded.
- [ ] All dependencies are satisfied.
- [ ] Scientific owners and independent reviewers signed off.
- [ ] ADR-0005 contains every normative decision.
- [ ] ADR-0005 is formally changed to `Accepted`.
- [ ] Statistical Contract Freeze is authorized.
- [ ] The implementation gate is explicitly opened.

## Final determination

```text
[ ] ACCEPTED
[ ] REMAINS PROPOSED
[ ] REJECTED
```

- Reason:
- Approval authority:
- Approval date:
