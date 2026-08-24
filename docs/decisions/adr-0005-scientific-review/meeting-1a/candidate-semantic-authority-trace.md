# Candidate Semantic Authority Trace

- Review: Meeting 1A
- Candidate semantic authority traced: **YES**
- Scientific decisions approved: **NONE**
- Future confirmation outcomes accessed: **NO**

## Exact authority chain

The recoverable repository chain is:

```text
Generation 1 candidate configuration
        ↓
Candidate dimensions and canonical candidate names
        ↓
Exact conjunction masks over transformed observations
        ↓
Walk-forward test-year outcome_value observations
        ↓
Historical summaries and statistical validation
        ↓
S04 is_significant
        ↓
VALIDATED_COHORT_VIEW: 374 canonical candidate names
        ↓
[NO ACCEPTED MAPPING IDENTIFIED]
        ↓
ConfirmationCandidateManifest: 374 SHA-256 candidate identities
```

The current confirmation manifest verifies SHA membership and its manifest
identity. It does not bind the upstream canonical candidate names, predicates,
mask identities, outcome definition, horizon, or direction.

## Authority classification vocabulary

- `FROZEN_ACCEPTED_AUTHORITY`
- `HISTORICAL_PROVENANCE_ONLY`
- `DERIVABLE_BUT_NOT_FROZEN`
- `AMBIGUOUS`
- `MISSING`

## Per-fact authority classification

| Fact | Current authority | Classification | Finding |
|---|---|---|---|
| Confirmation candidate identity | ADR-0004 and `ConfirmationCandidateManifest` | FROZEN_ACCEPTED_AUTHORITY | Membership is frozen as SHA-256 identities |
| SHA identity to canonical candidate-name mapping | None identified | MISSING | No accepted reverse mapping from confirmation identity to historical candidate grammar |
| Historical canonical candidate name | Candidate parser/canonicalizer and immutable Generation 1 schemas | HISTORICAL_PROVENANCE_ONLY | Canonical lexical `dimension=value` conjunction is recoverable historically |
| Candidate filters | Candidate name parsing and historical artifacts | DERIVABLE_BUT_NOT_FROZEN | Recoverable from a canonical name, but not bound to current confirmation identity |
| Feature names | Candidate configuration and canonical names | HISTORICAL_PROVENANCE_ONLY | Historical dimensions are documented but not confirmation-bound |
| Feature values/regimes/buckets | Candidate configuration, transformed observation columns, canonical names | HISTORICAL_PROVENANCE_ONLY | Historical values exist; future transformation authority is not frozen |
| Conjunction semantics | `CandidateMaskResolver` | DERIVABLE_BUT_NOT_FROZEN | Exact equality predicates combined by logical AND |
| Candidate depth | Number of canonical predicates | DERIVABLE_BUT_NOT_FROZEN | Deterministic from canonical name, absent from confirmation manifest |
| Observation-selection semantics | Candidate filter plus walk-forward transformed observations | HISTORICAL_PROVENANCE_ONLY | Historical execution is traceable; future selection authority is absent |
| Historical mask identities | Candidate-mask equivalence artifacts | HISTORICAL_PROVENANCE_ONLY | Immutable historical evidence exists but is not confirmation authority |
| Outcome source | Generic `outcome_value` domain and multiple generators | AMBIGUOUS | No single generator is bound to all confirmation candidates |
| Outcome horizon | Generator-specific parameter | MISSING | No horizon is bound by manifest or execution contract |
| Outcome transformation | Forward return, barrier payoff, or another generic outcome | AMBIGUOUS | `outcome_value` permits multiple meanings |
| Signal direction | `SignalEvent.direction` | HISTORICAL_PROVENANCE_ONLY | Explicit at event level but not candidate-bound |
| Outcome/trade direction | Generator-specific, e.g. `trade_direction` | HISTORICAL_PROVENANCE_ONLY | Not bound to confirmation candidate identity |
| Candidate confirmation direction | No accepted inventory | MISSING | ADR-0004 explicitly defers direction inventory |
| Direction determination rule | None accepted | MISSING | No canonical outcome-independent derivation identified |
| Whether direction was pre- or post-outcome | Incomplete lineage | AMBIGUOUS | Repository evidence does not establish one rule for the frozen family |
| Candidate normalization | Outcome/generator specific | AMBIGUOUS | No canonical normalization is confirmation-bound |
| Canonical predicate ordering | `canonical_candidate_name` | DERIVABLE_BUT_NOT_FROZEN | Predicates sort by dimension name |
| Confirmation manifest ordering | Manifest identity implementation | FROZEN_ACCEPTED_AUTHORITY | Identity payload sorts candidate SHA strings lexically |
| Historical effect magnitude | S03/S04 | HISTORICAL_PROVENANCE_ONLY | Explicitly not candidate-defining confirmation authority |
| Historical p-value/BH rank | S04 | HISTORICAL_PROVENANCE_ONLY | Selection provenance only |

## Semantic facts recoverable for the frozen family

The repository can reconstruct canonical filters and mask semantics for a
historical canonical candidate name. Historical candidate-mask packages also
bind candidate configuration, observation partitions, and mask evidence.

The repository cannot, from the current confirmation manifest alone,
deterministically recover those facts for each SHA member. Recovery requires a
mapping whose accepted authority was not identified.

## Provenance versus normative authority

Historical artifacts may establish:

- which candidate names existed;
- which predicates were executed;
- how masks were calculated;
- which observation partitions were used;
- what historical implementation ran; and
- how the 374-member cohort was selected.

They do not automatically authorize:

- a confirmation outcome generator;
- confirmation direction;
- horizon;
- normalization;
- estimand;
- monthly aggregation;
- inference; or
- evidence thresholds.

## Gaps

1. The confirmation SHA-to-canonical-candidate mapping is missing.
2. Mask predicates are not bound to confirmation identities.
3. Feature transformation contracts are not bound to confirmation execution.
4. Candidate direction and its provenance are missing.
5. Outcome generator, horizon, and transformation are not bound.
6. Historical direction provenance is incomplete.
7. No semantic authority identity is included in the accepted confirmation
   lineage.

## Contradiction

ADR-0004 prohibits changing candidate identities, masks, and directions, but
the current confirmation carrier preserves only identity membership. The
prohibition is normative, while the facts needed to verify compliance remain
unbound.

This contradiction must be resolved through preregistration authority. It
must not be resolved by inspecting future outcomes or treating historical
statistics as candidate definitions.
