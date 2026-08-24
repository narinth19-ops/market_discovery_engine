# Generation 1 Candidate Semantics Review

- Review scope: D02–D06 authority recovery
- Repository authority reviewed: **YES**
- Scientific decision selected: **NO**
- Future confirmation outcomes accessed: **NO**
- ADR status changed: **NO**
- Implementation gate: **CLOSED**

## Review question

This review recovers the historical meaning and lineage of the frozen
Generation 1 candidates without treating historical effects or implementation
choices as confirmation authority.

## Authoritative sources reviewed

- `docs/decisions/ADR-0004-generation-1-claim-boundary-and-independent-confirmation.md`
- `src/research/reporting/confirmation_candidate_manifest.py`
- `src/research/reporting/confirmation_candidate_manifest_identity.py`
- `src/research/reporting/confirmation_execution_contract.py`
- `src/research/reporting/confirmation_execution_boundary.py`
- `src/research/candidate/generator.py`
- `src/research/candidate/builder.py`
- `src/research/candidate/canonical.py`
- `src/research/candidate/parser.py`
- `src/research/candidate/filters.py`
- `src/research/candidate/candidate_mask_resolver.py`
- `src/research/candidate/focused_manifest.py`
- `configs/research/candidate_discovery.yaml`
- `src/research/observations/schema.py`
- `src/research/signals/models.py`
- `src/research/signals/dataset.py`
- `src/research/signals/forward_return.py`
- `src/research/signals/triple_barrier.py`
- `src/research/walk_forward/incremental.py`
- `src/research/statistics/validation/walk_forward_candidate_outcome_extractor.py`
- `src/research/statistics/validation/candidate_validator.py`
- `src/research/statistics/validation/pipeline_runner.py`
- `src/research/statistics/validation/streaming_candidate_validation_runner.py`
- `src/research/statistics/benjamini_hochberg.py`
- `src/research/temporal_stability/source_contract_registry.py`

No Generation 1 effect magnitude or ranking was used to choose a proposed
confirmation estimand.

## Frozen candidate representation

The historical `Candidate` object contains:

```text
name: string
filters: mapping from dimension name to value
```

The canonical historical candidate name is a lexically sorted sequence:

```text
dimension=value__dimension=value__...
```

The Generation 1 configuration declares conjunctions of two or three
dimensions drawn from session, weekday, walk-forward regimes, breakout and
distance buckets, and hour bucket. Direction is not declared as a candidate
dimension in the reviewed configuration.

The current confirmation manifest does not retain these names or filters. It
retains only an exact tuple of SHA-256 candidate identities and derives a
manifest identity from their sorted values.

### Authority conclusion

ADR-0004 freezes membership of 374 raw canonical candidates. The current
confirmation manifest proves identity membership but does not independently
reconstruct the historical candidate name, filter mapping, mask, direction,
or outcome semantics.

## Mask and conditioning semantics

Historically, a candidate conditioned on observations satisfying the
conjunction:

```text
for every (dimension, value) in candidate.filters:
    observation[dimension] == value
```

`CandidateMaskResolver` applies exact equality for every filter and combines
the atomic masks using logical AND. Walk-forward regime values are transformed
using historical training state before candidate filtering of the test year.

This establishes the implementation semantics of historical filtering. It
does not prove that the current SHA candidate identity canonically binds the
filter mapping, nor does it define how the same transformations will be frozen
for future confirmation.

## Observation-level outcome semantics

Historical statistical validation extracts `outcome_value` for observations
passing the candidate mask. The walk-forward extractor collects non-null
`outcome_value` values from test years after walk-forward transformation.

The observation domain is intentionally generic. `ForwardOutcome.value` may
represent a forward return, R-multiple, favorable/adverse excursion, or another
future metric. The reviewed repository includes at least:

- forward return: `(future_close - entry_close) / entry_close`; and
- triple-barrier payoff: values `-1`, `0`, or `1` under configured barriers and
  trade direction.

The reviewed confirmation manifest and execution contract do not bind one of
these outcome generators, its parameters, horizon, signal direction, or
outcome transformation.

### Authority conclusion

`outcome_value` is the historical statistical input column, but its field name
is not a complete scientific definition. Repository authority reviewed here is
insufficient to establish which exact outcome generator and parameterization
produced every frozen candidate's historical effect.

## Direction and sign provenance

The generic signal domain has `SignalEvent.direction` in `{-1, 0, 1}`. The
forward-return generator computes an unaligned price return and does not apply
the event direction in the reviewed implementation. The triple-barrier
generator owns a separate `trade_direction` parameter.

The reviewed candidate configuration does not include direction as a
candidate filter, and the confirmation manifest/execution contract does not
carry a direction inventory. Temporal-stability schema contains a
`reference_direction`, but ADR-0004 defines temporal stability as descriptive
and prohibits it from changing or conferring confirmation direction.

ADR-0004 explicitly lists candidate direction and mask inventories within a
future preregistration package as deferred.

### Authority conclusion

Candidate direction is not currently frozen by an accepted canonical
confirmation carrier. It may be derivable from historical artifacts, but the
reviewed authority does not define a single deterministic derivation that is
safe from future-data influence.

## Historical aggregation semantics

The historical walk-forward summary `S03` records candidate/test-year fields
including count, arithmetic `mean_r`, median, win rate, gross profit/loss, and
profit factor.

The historical statistical-validation path:

1. applies the candidate mask to walk-forward test-year observations;
2. pools collected non-null `outcome_value` observations across test years;
3. records `sample_size` and arithmetic `mean_return`;
4. applies the default historical one-sample statistical pipeline; and
5. applies Benjamini-Hochberg correction to the 1,125 evaluated-candidate
   family.

`S04` records both walk-forward descriptive aggregates and statistical
validation fields. The validated cohort of 374 is the logical filter
`S04.is_significant == True`.

This establishes selection provenance, not confirmation authority. ADR-0004
classifies these results as post-selection exploratory evidence and explicitly
defers the confirmation estimand and candidate-level inference method.

## Semantics frozen by accepted authority

The following are frozen:

- the primary family contains all 374 raw canonical candidate identities;
- the candidate, not its cluster or representative, is the primary unit;
- candidate replacement, mask change, and direction reversal after exposure
  are prohibited;
- future unseen and quarantined XAUUSD data are required;
- the family must not be reduced using historical effects or rankings; and
- Holm FWER at alpha 0.05 is the intended confirmation multiplicity
  architecture.

## Historical semantics not automatically frozen for confirmation

The following remain exploratory or incomplete:

- `mean_r`, `mean_return`, median, win rate, profit factor, and effect size as
  confirmation estimands;
- event-weighting versus month-weighting;
- the historical one-sample t-test implementation;
- Benjamini-Hochberg mechanics as confirmation mechanics;
- the exact historical outcome generator as future confirmation outcome;
- historical walk-forward yearly aggregation as future monthly aggregation;
- historical regime-boundary implementation as a future preregistration
  authority; and
- temporal `reference_direction` as candidate direction authority.

## Ambiguities and authority gaps

1. No accepted mapping from each SHA candidate identity to its canonical
   candidate name and filter inventory was identified.
2. No confirmation carrier binds the mask inventory.
3. No confirmation carrier binds candidate direction.
4. No single authoritative outcome generator and parameterization is bound to
   the frozen family.
5. The relationship between signal direction and `outcome_value` is ambiguous.
6. No monthly evidence or aggregation contract exists.
7. Historical statistical validation pooled event outcomes; ADR-0005 requires
   a separately approved monthly confirmation boundary.
8. The exact selection lineage before the focused manifest is acknowledged by
   ADR-0004 as not completely reconstructible from committed authority.

## Review conclusion

Historical provenance is sufficient to establish that candidates represented
conjunctive observation masks and were selected through exploratory
walk-forward/statistical evidence. It is not sufficient to define D02–D06
without additional scientific and identity decisions.
