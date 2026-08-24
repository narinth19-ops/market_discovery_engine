# Non-fitted feature semantics

Status: **SELECTED by reference to recovered historical authorities**

`breakout_strength_bucket`, `pdh_distance_bucket`, `pdl_distance_bucket`,
`session`, and `weekday` retain their established fixed algorithms, aliases,
timezone/calendar authorities, units and boundary behavior. They receive no
new normalization, fitting state, candidate-specific logic or outcome input.

For a valid computed category, exact candidate-predicate equality is `TRUE`
and any other valid category is `FALSE`. A prerequisite that is legitimately
not yet causally available is `UNAVAILABLE`. Malformed, non-finite where
forbidden, unknown, provenance-invalid, or contract-inconsistent values are
`INVALID`.

Observation selection is separate from later candidate-evidence sufficiency:
this decision defines the predicate state but does not decide whether a
candidate has enough supported evidence.
