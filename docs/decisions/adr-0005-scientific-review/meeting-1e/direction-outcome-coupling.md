# Direction–Outcome Coupling

D04 is unresolved. Historical code exposes three different concepts:

1. event direction on `SignalEvent`;
2. unaligned forward return that ignores event direction; and
3. triple-barrier `trade_direction` owned by the generator.

Therefore D03b cannot silently treat any one as candidate direction.

## Feasible ownership forms

- **A — direction-independent D03b:** valid only for an intrinsically unsigned
  or direction-neutral target whose eventual estimand is coherent without D04.
- **B — unsigned base plus frozen direction transform:** potentially minimizes
  duplicate ownership by letting D03b own `B(i)` and D04 own `d_c`, while a
  composition contract owns `d_c * B(i)`.
- **C — joint D03b/D04 outcome:** necessary when direction is intrinsic to path
  construction, as in directional barriers.

Form B is architecturally clean but is not selected: scientific provenance may
require C, while some base quantities may permit A. Reapplying direction to an
already directional payoff would be a semantic error.

Classification: **PARTIALLY_COUPLED_TO_D04**. D03b preparation can proceed,
but a final direction-bearing outcome cannot be approved before D04 or an
explicit direction-neutral scientific target is resolved.
