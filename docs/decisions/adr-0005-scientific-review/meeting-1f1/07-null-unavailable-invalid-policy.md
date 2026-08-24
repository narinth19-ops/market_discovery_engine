# TRUE / FALSE / UNAVAILABLE / INVALID policy

| State | Meaning | Selection consequence |
|---|---|---|
| TRUE | Valid observation satisfies the frozen predicate | Predicate supports conjunction |
| FALSE | Valid observation does not satisfy it | Observation does not belong to that candidate |
| UNAVAILABLE | Legitimate absence of enough causally eligible information | Observation supplies no support; record reason |
| INVALID | Contract, provenance, schema, ordering, numeric or integrity violation | Fail closed; never treat as FALSE or UNAVAILABLE |

For a conjunction, any `INVALID` component makes the predicate vector
`INVALID`; absent `INVALID`, any `UNAVAILABLE` makes it `UNAVAILABLE`; otherwise
any `FALSE` makes it `FALSE`; only all `TRUE` is `TRUE`.

`UNAVAILABLE` excludes that observation from candidate support and is counted
for later sufficiency review. D25 owns whether an `INVALID` observation
invalidates an observation, segment, candidate, family or run. D03a fixes the
classification and fail-closed requirement, not that final scope.
