# Confirmation Application Rule Gap Analysis

## Three authority layers

For all eight dimensions:

- **F1 Feature Definition:** historically exact from provenance-bound code and
  feature pipeline;
- **F2 Category Transformation:** historically exact, with fitted state
  recovered where applicable;
- **F3 Confirmation Application Rule:** not authorized.

F3 must answer which input history may fit state, when state is sealed or
updated, how UTC/calendar rules apply, and how null/unknown/error cases affect
evidence. No current accepted ADR answers these questions.

## Remediation options

| option | meaning preservation | leakage/adaptation risk | identity consequence | decision status |
|---|---|---|---|---|
| P-A freeze last historical fitted parameters | high historical comparability; may become stale | low future leakage, new scientific stationarity assumption | immutable state identity required | scientific choice |
| P-B freeze algorithm with prospective past-only fitting | preserves transformation form, not historical categories | low if custody/order are exact; mutable-state risk | algorithm + evolving state/run identities | scientific choice |
| P-C dedicated immutable feature-state authority before data lock | strong auditability | low if source inputs are quarantined and sealed | separate feature-state identity | governance/scientific choice |
| P-D define confirmation-specific semantics in ADR-0005 | explicit and reproducible | depends on selected rule | new feature/application contract identity | scientific choice |
| P-E omit authority and remain blocked | no adaptation | none | no downstream selection identity | mandatory fallback |

No option is selected. Current code support is not a decision criterion.

## Prospective question still unanswered

Given candidate `C` and eligible future observation `O`, repository authority
cannot yet determine all eight categorical values without discretion over
feature state and failure handling. D03a therefore remains blocked even though
historical F1/F2 are complete.
