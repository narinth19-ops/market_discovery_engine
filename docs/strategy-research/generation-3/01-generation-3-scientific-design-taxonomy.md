# Generation-3 Scientific Design Taxonomy

Status: `FROZEN — TAXONOMY ONLY — NOT EXECUTED`

## Purpose

This contract freezes the semantic taxonomy used to organize the 90
Generation-1 canonical patterns for Generation-3 strategy design.

The taxonomy is structural.

It must not use:

- posterior confidence;
- posterior lift;
- support reliability;
- pattern score;
- incremental score;
- Generation-1 strategy PnL;
- Phase-3B robustness classification;
- Generation-3 outcomes.

Those quantities may remain historical context, but they cannot determine
taxonomy membership.

## Frozen source authority

Canonical patterns:

    90

Canonical clusters:

    34

Canonical-pattern artifact:

    sha256:7e9c4c55bd555c1469cb996db852fe9e83d84f564f02d4cc03b752bc8205c785

Canonical-cluster artifact:

    sha256:2226165d68e15f2daaf2a9b70c9c47a8c781d20eef6ac865d9c21c45c65d09d4

Observed structural pattern-size inventory:

    size 1 = 20
    size 2 = 35
    size 3 = 35

No ranking or selection authority is derived from these counts.

## Atomic semantic domains

### D1 — EVENT_STRENGTH

Dimension:

    breakout_strength_bucket

Scientific role:

    describes the magnitude/state of the triggering breakout event.

It does not by itself define execution direction.

### D2 — VOLATILITY_STATE

Dimensions:

    parkinson_volatility_regime
    range_compression_regime

Scientific role:

    describes the prevailing volatility and range-state environment.

These dimensions characterize state, not entry timing or position sizing.

### D3 — PRICE_LOCATION

Dimensions:

    pdh_distance_bucket
    pdl_distance_bucket

Scientific role:

    describes event location relative to previous-day high/low reference levels.

PDH and PDL dimensions belong to the same semantic domain but remain distinct
atomic predicates.

### D4 — TEMPORAL_CONTEXT

Dimensions:

    session
    weekday

Scientific role:

    describes calendar/session context.

These dimensions are contextual state, not causal execution authority.

## Interaction domain

### D5 — MULTI_DOMAIN_INTERACTION

Any canonical pattern containing dimensions from two or more atomic semantic
domains is classified as:

    MULTI_DOMAIN_INTERACTION

Examples include:

    EVENT_STRENGTH + VOLATILITY_STATE
    EVENT_STRENGTH + PRICE_LOCATION
    VOLATILITY_STATE + PRICE_LOCATION
    PRICE_LOCATION + TEMPORAL_CONTEXT
    EVENT_STRENGTH + VOLATILITY_STATE + PRICE_LOCATION

The interaction classification does not imply superiority over an atomic-domain
pattern.

It only records semantic composition.

## Deterministic taxonomy rule

For each canonical pattern:

1. Parse each `dimension=value` predicate.
2. Map each dimension to exactly one atomic semantic domain.
3. Compute the unique set of atomic domains represented.
4. If exactly one atomic domain is present, assign that atomic domain.
5. If two or more atomic domains are present, assign:

       MULTI_DOMAIN_INTERACTION

No historical performance field participates in this rule.

## Complete dimension registry

The only admitted canonical dimensions are:

    breakout_strength_bucket
    parkinson_volatility_regime
    range_compression_regime
    pdh_distance_bucket
    pdl_distance_bucket
    session
    weekday

An unknown dimension fails taxonomy construction closed.

A dimension mapped to more than one atomic domain also fails closed.

## Cluster role

The 34 existing canonical clusters remain lineage and redundancy structure.

Cluster size distribution:

    size 1  -> 14 clusters
    size 2  -> 6 clusters
    size 3  -> 5 clusters
    size 4  -> 3 clusters
    size 5  -> 4 clusters
    size 6  -> 1 cluster
    size 11 -> 1 cluster

Clusters must not be ranked by size for hypothesis admission.

Large clusters do not receive greater scientific weight merely because they
contain more canonical patterns.

Singleton clusters are not excluded merely because they have no close
canonical neighbor.

## Generation-3 design use

The taxonomy may be used to construct prospectively frozen design strata.

Permitted examples:

- ensure representation across atomic semantic domains;
- distinguish single-domain from multi-domain hypotheses;
- control redundant admission within canonical clusters;
- construct a finite balanced hypothesis family;
- preregister interaction-complexity limits.

The taxonomy must not itself choose final Generation-3 strategies.

## Prohibited uses

The taxonomy cannot be used to:

- rescue any Generation-1 strategy;
- choose historically profitable patterns;
- prioritize by posterior score;
- prioritize by Phase-3B result;
- choose execution direction;
- choose TP/SL;
- choose holding period;
- choose costs;
- optimize parameter values;
- consume future-confirmation evidence.

## Generation-1 diagnostic boundary

The Generation-1 robustness inventory remains:

    R1 = 0
    R2 = 0
    R3 = 1
    R4 = 8

This is preserved as immutable historical diagnostic evidence.

It does not alter taxonomy membership.

## Future-confirmation isolation

Generation-2D prospective evidence remains outside Generation-3 design.

    GENERATION_2D_PROSPECTIVE_CLOCK = STARTED
    P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED
    GENERATION_2D_EVALUATION = NOT_AUTHORIZED

## Current Generation-3 authority

    GENERATION_3_SCIENTIFIC_DESIGN_TAXONOMY = FROZEN
    GENERATION_3_HYPOTHESIS_FAMILY = NOT_YET_FROZEN
    GENERATION_3_EXECUTION_CONTRACT = NOT_YET_FROZEN
    GENERATION_3_HISTORICAL_EVALUATION = NOT_AUTHORIZED
    GENERATION_3_OPTIMIZATION = NOT_AUTHORIZED

## Next milestone

The next milestone is:

    GENERATION_3_HYPOTHESIS_FAMILY_CONSTRUCTION_RULE

That rule must reduce the 90-pattern / 34-cluster design universe into a
finite preregistered hypothesis family without using Generation-3 outcomes.
