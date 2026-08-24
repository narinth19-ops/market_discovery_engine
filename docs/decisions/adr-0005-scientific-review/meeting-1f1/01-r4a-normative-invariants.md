# Meeting 1F.1 — R4-A normative invariants

Status: **SELECTED**

1. Transformation semantics are frozen before confirmation exposure.
2. Classification at observation `t` uses only authoritative state available
   strictly before `t`.
3. Candidate performance, outcomes, p-values, dispositions and confirmation
   success never enter feature state or state transitions.
4. A transition is deterministic from the previous authoritative state and
   newly eligible market observations.
5. Candidate-specific fitted state is prohibited. Every candidate governed by
   one feature authority sees the same state for the same market observation.
6. Identical authoritative inputs and contract identity reproduce identical
   states and predicate classifications.
7. Missing or invalid input never silently changes the fitting population.
8. Revisions never silently rewrite authoritative state.
9. Frozen, outcome-independent state evolution is not candidate adaptation.
10. Each classified observation is bound to the exact prior-state identity used.

These invariants implement C2: prospective causal preservation of the
historically defined relative market-state concept.
