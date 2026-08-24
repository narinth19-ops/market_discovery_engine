# Joint D02/D03b Adjudication Criteria

Status: **FROZEN_FOR_REVIEW**

Evaluate candidate pairs only by:

1. scientific claim coherence;
2. estimand identifiability;
3. mathematical consistency between `y_ci`, `g`, weights, and `theta_c`;
4. ADR-0004 compatibility;
5. semantic continuity with provenance;
6. causal observability of all state and endpoint facts;
7. direction consistency and exactly-once application;
8. absence of candidate adaptation;
9. deterministic reproducibility and identity completeness; and
10. support/missingness population interpretability.

Do not use Generation 1 performance, future outcomes, expected p-values,
expected Holm rejections, power advantage as a semantic selector, desired
confirmation count, implementation convenience, runtime, or publication goals.

Reject a pair only when its outcome and estimand are mismatched, sign is
contradictory, direction is duplicated/absent relative to its claim,
normalization lacks authority, weighting contradicts its population, causal
availability fails, it adapts candidates, or it cannot support ADR-0004.

The review must return one complete joint package or `INSUFFICIENT AUTHORITY`;
it must not combine the most favorable empirical parts of several pairs.
