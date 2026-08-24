# D03a closure review

Decision: **D03A_PARAMETER_REMAINING_OPEN**

D03a now owns an almost complete scientific selection model: INIT-D
initialization, one shared expanding state per fitted feature,
classify-before-admit timing, per-observation updates, explicit empirical
tertiles, right-inclusive category semantics, fixed non-fitted authorities,
and the four-state failure model.

One scientifically material D03a parameter remains unresolved: the minimum
eligible fitting population required before an R4-A feature state is usable.
Strictly ordered finite thresholds are necessary but do not justify a
scientifically sufficient minimum. This threshold cannot be assigned to D28,
which binds selected rules into confirmation run identity but does not originate
them.

Remaining dependencies do not reopen the R4-A model:

- D07: exact numeric representation and canonical serialization;
- D19: revision admission, correction and supersession authority;
- D25: final invalidation propagation scope;
- D15: minimum supported months for candidate-level statistical evaluation;
- D16: minimum observations required for a supported monthly evidence unit;
- D28: run-identity binding of the rules selected by their scientific owners.

D03a is not scientifically complete or formally approved, ADR-0005 remains
proposed, and implementation remains prohibited. No selected R4-A fact is
reopened; only the fitting-state minimum remains open.
