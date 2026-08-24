# D03a closure

Decision: **D03A_SCIENTIFICALLY_COMPLETE_DEPENDENT_POLICIES_OPEN**

Meeting 1H closes the sole remaining D03a parameter by selecting a common
minimum fitting population of two finite eligible observations, subject to
finite strictly ordered tertile boundaries.

D03a now completely defines:

- C2/R4-A prospective semantics;
- INIT-D initialization;
- candidate-independent expanding feature states;
- classify-before-admit ordering and no self-inclusion;
- per-eligible-observation updates;
- empirical one-third/two-thirds quantiles and category boundaries;
- minimum fitting population and degenerate-state behavior;
- fixed non-fitted feature semantics; and
- TRUE/FALSE/UNAVAILABLE/INVALID observation-selection states.

Remaining D07 numeric encoding, D19 revision admission and D25 invalidation
propagation are dependent policies. They may operationalize or propagate D03a
facts but may not redefine them. Formal approval and ADR-0005 acceptance remain
outstanding, so `D03A_READY_FOR_FORMAL_APPROVAL` is not asserted and the
implementation gate remains closed.

Quantile instability at small `n` is a downstream feasibility and inference
consideration. It does not create hidden D03a filtering or change the selected
transformation.
