# Prospective State and Initialization Contract

Status: **PROPOSAL CONSTRAINTS COMPLETE; BEHAVIOR MODEL OPEN**

## Required transition form

If an evolving model is selected:

```text
classification_t = classify(feature_t, state_{t-1})
state_t = transition(state_{t-1}, eligible_source_information_t)
```

The current observation must not enter regime thresholds before its own
classification. A current completed bar may enter its point-in-time F1 feature
where that is the frozen definition. State is shared across candidates and
updated once per authoritative observation order.

## Required state rules

- initialization inputs and cutoff are content-identified before eligibility;
- source order and admissible decision time are explicit;
- outcomes, candidate support and candidate-specific state are prohibited;
- failed/unavailable feature classification must not trigger discretionary
  state handling;
- state snapshots are sealed at declared checkpoints;
- replay with identical source versions reproduces the sequence;
- corrections never overwrite a sealed state silently;
- retries reference the same initialization and transition identities.

## Non-fitted features

- breakout strength bucket: **CAUSAL_BUT_INITIALIZATION_OPEN** because ATR-14
  and previous-bar warm-up must be defined;
- PDH/PDL buckets: **CAUSAL_BUT_INITIALIZATION_OPEN** because completed prior
  UTC day and ATR warm-up must exist;
- none uses quantile fitted state.

Their historical algorithms are prospective-causal with eligible past/current
market inputs, but initialization and failure policies remain open.

## Session and weekday

Both are **F3_REQUIRES_FAILURE_POLICY_ONLY** if the provenance-bound historical
UTC rules are adopted. Valid canonical UTC timestamps map directly. Duplicate,
missing, malformed or revised timestamps require D19/D25 policy.

No mutable state contract is approved by this document.
