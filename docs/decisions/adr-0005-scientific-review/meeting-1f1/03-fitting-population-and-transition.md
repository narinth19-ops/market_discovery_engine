# Fitting population and transition

Status: **SELECTED**, except the minimum fitting-state population remains an
intrinsic D03a parameter.

The three fitted authorities are `atr_regime`,
`range_compression_regime`, and `parkinson_volatility_regime`.

For each feature, one candidate-independent expanding population contains every
authoritative finite raw feature value admitted under the source-eligibility
contract. It is not rolling and is never filtered by candidate identity,
candidate outcome, support, rank, p-value or disposition.

- Legitimately unavailable feature values are excluded with an explicit
  `UNAVAILABLE` record; exclusion is not silent.
- A duplicate source identity or duplicate timestamp that cannot be resolved by
  the source contract is `INVALID` and is never counted twice.
- Out-of-order arrival is `INVALID` for incremental mutation. An accepted
  correction requires canonical replay under the revision policy.
- The exact minimum population required to make an R4-A state scientifically
  usable is `D03A_PARAMETER_REMAINING_OPEN`. Two finite strictly ordered
  thresholds are necessary but do not, by themselves, establish a scientifically
  sufficient fitting population. D15 and D16 concern downstream candidate
  evidence and do not own this feature-state threshold.

## Canonical event sequence

1. Verify `STATE_(t-1)` and the observation's source eligibility.
2. Compute the raw feature for observation `t` from causally available inputs.
3. Classify it using thresholds in `STATE_(t-1)`.
4. Record the predicate vector and the prior-state identity.
5. Only after classification, admit the eligible raw feature value.
6. Deterministically derive and persist `STATE_t`.

The current observation never participates in thresholds used to classify
itself.
