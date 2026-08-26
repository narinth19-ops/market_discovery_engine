# Generation-3 Stage-2 Family Balance Rule

Status: `FROZEN — STRUCTURAL FAMILY SIZE DERIVED`

## Purpose

This contract freezes the second deterministic reduction from the 49
Generation-3 Stage-1 structural candidates into the final scientific design
family.

The family size is derived from semantic-signature coverage.

It is not an arbitrary quota.

It does not authorize historical evaluation.

## Stage-1 authority

Frozen Stage-1 state:

    GENERATION_3_STAGE1_STRUCTURAL_CANDIDATES = 49

Stage-1 family inventory:

    EVENT_STRENGTH = 4
    VOLATILITY_STATE = 4
    PRICE_LOCATION = 5
    TEMPORAL_CONTEXT = 11
    MULTI_DOMAIN_INTERACTION = 25

## Semantic signature definition

For every Stage-1 candidate, define its semantic signature as the sorted unique
set of atomic semantic domains represented by its predicates.

Examples:

    (EVENT_STRENGTH)

    (PRICE_LOCATION)

    (EVENT_STRENGTH, PRICE_LOCATION)

    (EVENT_STRENGTH, TEMPORAL_CONTEXT, VOLATILITY_STATE)

The signature depends only on the frozen taxonomy.

It does not depend on canonical rank, score, support, PnL, or robustness
outcomes.

## Atomic semantic signatures

Exactly four single-domain signatures exist:

    EVENT_STRENGTH
    VOLATILITY_STATE
    PRICE_LOCATION
    TEMPORAL_CONTEXT

Stage 2 must retain exactly one candidate for each atomic semantic signature.

Therefore:

    ATOMIC_SIGNATURE_SLOT_COUNT = 4

## Interaction semantic signatures

The Stage-1 universe contains exactly seven observed multi-domain signatures:

    EVENT_STRENGTH + PRICE_LOCATION
    EVENT_STRENGTH + TEMPORAL_CONTEXT
    EVENT_STRENGTH + VOLATILITY_STATE
    PRICE_LOCATION + TEMPORAL_CONTEXT
    PRICE_LOCATION + VOLATILITY_STATE
    TEMPORAL_CONTEXT + VOLATILITY_STATE
    EVENT_STRENGTH + TEMPORAL_CONTEXT + VOLATILITY_STATE

All six possible two-domain combinations among the four frozen atomic domains
are represented.

Exactly one observed three-domain signature is represented.

No four-domain signature is present in the Stage-1 universe.

Therefore:

    OBSERVED_INTERACTION_SIGNATURE_SLOT_COUNT = 7

Stage 2 must retain exactly one candidate for each observed interaction
signature.

## Final Stage-2 family size

The family size is a deterministic consequence:

    4 atomic signatures
    +
    7 observed interaction signatures
    =
    11 final design candidates

Therefore:

    GENERATION_3_STAGE2_SIGNATURE_SLOT_COUNT = 11
    GENERATION_3_FINAL_DESIGN_CANDIDATE_COUNT = 11

The value 11 is not a user-selected quota.

It is derived from complete semantic-signature representation.

## Within-signature selection rule

For every semantic signature:

1. consider only the 49 frozen Stage-1 candidates;
2. select the candidate with the minimum predicate count;
3. if more than one candidate has the same minimum predicate count, select the
   lexicographically smallest canonical UTF-8 pattern representation.

Formally:

    winner =
        min(
            stage1_candidates_with_signature,
            key=(
                predicate_count,
                canonical_pattern_utf8_bytes
            )
        )

No other field participates.

## Why one candidate per semantic signature

The scientific objective of Stage 2 is balanced structural coverage, not
representation proportional to the number of historically discovered patterns.

Therefore:

- a domain with more patterns receives no extra slots merely because it is
  frequent;
- a large canonical cluster receives no extra slots merely because it is large;
- an interaction signature receives one slot whether it contains three or seven
  Stage-1 candidates;
- singleton structural signatures are not removed merely because they are rare.

This prevents discovery multiplicity from becoming implicit strategy-family
weight.

## Prohibited selection authority

The following remain prohibited:

    canonical_rank
    pattern_rank
    validated_edges
    all_candidates
    posterior_confidence
    posterior_lift
    support_reliability
    pattern_score
    incremental_confidence_gain
    incremental_lift_gain
    incremental_pattern_score_gain

Also prohibited:

    Generation-1 strategy PnL
    Generation-1 R3/R4 classification
    Generation-3 outcome values
    future-confirmation evidence
    desired trade frequency
    desired profitability
    desired drawdown
    desired Phase-4 eligibility

## Missing-signature rule

Stage 2 does not synthesize missing semantic signatures.

The theoretical four-domain taxonomy permits:

    6 possible two-domain signatures
    4 possible three-domain signatures
    1 possible four-domain signature

Only signatures actually represented by the frozen Stage-1 candidate universe
are eligible.

Missing triples and the absent four-domain signature receive no synthetic
candidate.

No new pattern may be constructed merely to fill taxonomy space.

## Complexity consequence

The Stage-2 selector always prefers the minimum available predicate count
within each semantic signature.

Complexity preference is structural parsimony only.

It does not assert that simpler hypotheses are historically stronger.

## Family freezing boundary

This contract freezes:

    family-size derivation
    semantic slot structure
    deterministic within-slot selection rule

It does not yet assign:

    STRAT_G3_* identifiers
    economic direction
    entry timing
    exit timing
    TP/SL
    holding horizon
    sizing
    overlap behavior
    execution costs

Those require later frozen contracts.

## Current authority

    GENERATION_3_STAGE1_REDUCTION_RULE = FROZEN
    GENERATION_3_STAGE2_BALANCE_RULE = FROZEN
    GENERATION_3_STAGE2_SIGNATURE_SLOT_COUNT = 11
    GENERATION_3_FINAL_DESIGN_CANDIDATE_COUNT = 11

    GENERATION_3_HYPOTHESIS_REGISTRY = NOT_YET_MATERIALIZED
    GENERATION_3_EXECUTION_CONTRACT = NOT_YET_FROZEN
    GENERATION_3_HISTORICAL_EVALUATION = NOT_AUTHORIZED
    GENERATION_3_OPTIMIZATION = NOT_AUTHORIZED

## Next milestone

The next milestone is:

    GENERATION_3_DETERMINISTIC_HYPOTHESIS_REGISTRY_MATERIALIZATION

It must materialize the exact 11 selected canonical-pattern ancestries using
only the already frozen Stage-1 and Stage-2 structural rules.
