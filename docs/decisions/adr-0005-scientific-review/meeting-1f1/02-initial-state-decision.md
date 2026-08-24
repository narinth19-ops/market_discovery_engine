# Initial-state decision

Status: **SELECTED — INIT-D**

## Decision

Initialize each fitted regime from the exact last verified historical expanding
state, then deterministically extend that state with every authoritative,
finite, outcome-independent XAUUSD feature observation after its cutoff and
strictly before the confirmation eligibility lock, in canonical event-time
order.

The seed and extension population must have complete provenance. If either
cannot be reconstructed and verified, initialization is `INVALID`; the system
must not silently reset, substitute a warm-up, or fall back to fixed boundaries.

## Alternatives

- INIT-A risks recreating rather than preserving the recovered historical state.
- INIT-B preserves the recovered state but creates an avoidable gap before the
  eligibility lock.
- INIT-C introduces an arbitrary discontinuity and changes the early
  confirmation estimand through warm-up exclusion.
- INIT-D preserves continuity while admitting only market data known before the
  lock. Historical market observations are not candidate-performance evidence.

No Generation 1 outcome or candidate-performance information may enter the
seed or extension. The complete initialization population and its ordering are
identity-bearing facts.
