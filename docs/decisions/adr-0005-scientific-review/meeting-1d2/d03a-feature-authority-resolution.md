# D03a Feature Authority Resolution

Status: **BLOCKED_BY_CONFIRMATION_APPLICATION_RULE**

## Resolution

Historical F1/F2 semantics are complete for all eight dimensions, and exact
historical fitted state is present for every fitted regime. No feature requires
full-sample information in the traced validation path. UTC storage authority is
already explicit.

The remaining blocker is prospective F3 authority:

- initial state and permitted pre-confirmation history;
- whether/when expanding state updates;
- feature-state sealing and custody;
- precise numeric and category representation;
- null/non-finite/unknown/missing-column consequences;
- session boundary adoption despite alternative historical implementations;
- failure scope and retry behavior.

## ADR-0004 consequence

Conclusion **A**: ADR-0004 freezes the scientific requirement to preserve
candidate masks, but does not contain enough executable feature semantics to
compute them prospectively. This does not require changing the 374 family.
It requires ADR-0005 or a linked feature-application authority to make explicit
scientific decisions before future-data eligibility lock.

## Identity consequence

Conceptual lineage should remain:

```text
family_member_identity
    -> predicate_set_identity
    -> feature_algorithm_identity
    -> feature_state_identity
    -> observation_selection_authority_identity
```

`feature_algorithm_identity != feature_state_identity`. The latter must bind
the exact state source, fitting cutoff/order and custody; the final authority
must bind all required feature algorithms and states as a closed inventory.

D03a cannot advance to approval in this milestone.
