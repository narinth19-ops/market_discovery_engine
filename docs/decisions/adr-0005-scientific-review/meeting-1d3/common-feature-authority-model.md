# Common Feature Authority Model

Status: **RECOMMENDED_PENDING_GOVERNANCE**

## Model

```text
eligible canonical source observation
    -> one common feature application authority
    -> one canonical predicate-value vector
    -> each candidate's frozen predicate conjunction
    -> TRUE / FALSE / UNAVAILABLE / INVALID
```

All 374 candidates must consume the exact same upstream vector and feature
state for shared dimensions. Candidate-specific fitting, missing-value policy,
category calculation or retries are prohibited.

## Scientific advantages

- prevents candidate-specific execution asymmetry;
- makes support differences arise only from frozen predicates;
- centralizes custody, revision and state-transition verification;
- permits deterministic replay and cross-candidate mutation checks;
- separates feature production from D03b outcomes.

## Identity requirements

Scientifically distinct identities are required conceptually:

- `feature_semantics_identity`: eight F1/F2 algorithms and vocabularies;
- `feature_initialization_identity`: exact source/state and cutoff;
- `feature_transition_contract_identity`: update order and admissible inputs;
- `feature_state_identity`: a particular immutable state/snapshot;
- `predicate_vector_identity`: observation plus computed canonical vector;
- `observation_selection_authority_identity`: closed composition of the above
  with predicate authority.

Invariant:

```text
FEATURE ALGORITHM != INITIALIZATION STATE != EVOLVING STATE
```

No byte-level preimages or production carriers are authorized here.
