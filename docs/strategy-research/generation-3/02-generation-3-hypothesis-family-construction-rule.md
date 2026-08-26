# Generation-3 Hypothesis Family Construction Rule

Status: `FROZEN — STAGE-1 STRUCTURAL REDUCTION ONLY`

## Purpose

This contract freezes the first deterministic reduction from the 90 canonical
patterns into Generation-3 design candidates.

It does not freeze the final Generation-3 hypothesis family.

It does not authorize historical strategy evaluation.

## Input authority

The frozen design universe contains:

    90 canonical patterns
    34 canonical clusters

The frozen semantic taxonomy contains:

    EVENT_STRENGTH
    VOLATILITY_STATE
    PRICE_LOCATION
    TEMPORAL_CONTEXT
    MULTI_DOMAIN_INTERACTION

## Stage-1 reduction key

Each canonical pattern is assigned to exactly one structural cell:

    (canonical_cluster_id, taxonomy_family)

A cluster may therefore contribute more than one Stage-1 candidate only when
its canonical patterns belong to different semantic taxonomy families.

This is intentional because cross-family patterns represent different
scientific hypothesis classes.

## Maximum admission per cell

For every:

    canonical_cluster_id × taxonomy_family

at most one canonical pattern may survive Stage 1.

Therefore:

    MAX_STAGE1_CANDIDATES_PER_CLUSTER_FAMILY_CELL = 1

## Within-cell selection rule

If a cell contains exactly one canonical pattern:

    select that pattern.

If a cell contains more than one canonical pattern:

1. Select the pattern with the minimum predicate count.
2. If multiple patterns retain the same minimum predicate count, select the
   lexicographically smallest canonical UTF-8 pattern representation.

Formally:

    winner =
        min(
            candidates,
            key=(
                predicate_count,
                canonical_pattern_utf8_bytes
            )
        )

No other field participates in selection.

## Complexity semantics

Predicate count is defined as the number of exact `dimension=value`
conjuncts in the canonical pattern.

Observed canonical complexity is:

    1 predicate
    2 predicates
    3 predicates

Minimum complexity is preferred only as a structural parsimony rule.

It does not imply greater historical profitability, confidence, or validity.

## Prohibited selection fields

The following fields are prohibited from Stage-1 candidate selection:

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
    Phase-3B classification
    Generation-3 outcomes
    future-confirmation evidence

## Deterministic Stage-1 result

Applying the frozen rule to the current canonical universe yields:

    STAGE1_CLUSTER_FAMILY_CELLS = 49
    STAGE1_SELECTED_CANDIDATES = 49

Family inventory:

    EVENT_STRENGTH = 4
    VOLATILITY_STATE = 4
    PRICE_LOCATION = 5
    TEMPORAL_CONTEXT = 11
    MULTI_DOMAIN_INTERACTION = 25

Complexity inventory:

    1 predicate = 20
    2 predicates = 26
    3 predicates = 3

Cells requiring deterministic redundancy reduction:

    13

These counts are deterministic consequences of the frozen structural rule,
not target quotas.

## Cross-family cluster rule

The canonical inventory contains:

    12 cross-family clusters

A cross-family cluster is not forced to one universal representative.

Different semantic families within the same cluster may each retain one
Stage-1 candidate.

This preserves semantic coverage while still preventing within-family cluster
duplication.

## Stage-1 non-finality

The 49 surviving candidates are not yet the Generation-3 strategy-hypothesis
family.

Therefore:

    GENERATION_3_STAGE1_STRUCTURAL_CANDIDATES = 49
    GENERATION_3_HYPOTHESIS_FAMILY = NOT_YET_FROZEN

No strategy identifier is assigned at this stage.

No execution direction is assigned.

No entry, exit, TP, SL, holding period, sizing, overlap, or cost semantics are
assigned.

## Required Stage-2 reduction

A second prospective reduction must decide how the 49 Stage-1 candidates are
converted into a bounded Generation-3 hypothesis family.

Stage 2 must be frozen before Generation-3 outcomes are inspected.

Stage 2 may use only structural/scientific design properties frozen in advance.

It must not use historical strategy performance to choose survivors.

## Current authority

    GENERATION_3_STAGE1_REDUCTION_RULE = FROZEN
    GENERATION_3_STAGE1_STRUCTURAL_CANDIDATES = 49
    GENERATION_3_HYPOTHESIS_FAMILY = NOT_YET_FROZEN
    GENERATION_3_EXECUTION_CONTRACT = NOT_YET_FROZEN
    GENERATION_3_HISTORICAL_EVALUATION = NOT_AUTHORIZED
    GENERATION_3_OPTIMIZATION = NOT_AUTHORIZED

## Next milestone

The next milestone is:

    GENERATION_3_STAGE2_FAMILY_SIZE_AND_BALANCE_RULE

Its purpose is to reduce the 49 structural candidates into a finite,
scientifically balanced preregistered hypothesis family without outcome-driven
selection.
