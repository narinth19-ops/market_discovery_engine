# Initialization Model Comparison

## Information categories

| category | may initialize F3? | condition |
|---|---|---|
| historical raw market observations | potentially yes | content-identified, pre-eligibility, outcome-independent rationale |
| historical derived feature values | potentially yes | producer/version and raw lineage verified |
| historical fitted feature state | potentially yes | exact recovered state and scientific model authorize reuse |
| historical candidate outcomes | no | prohibited selection/initialization input |
| historical candidate selection statistics | no | prohibited decision input |

## INIT comparison

| model | information set | strengths | risks | compatibility |
|---|---|---|---|---|
| INIT-A | raw market data strictly before eligibility start | causal, reconstructable | underspecified dataset/cutoff; warm-up and revision sensitivity | R3/R4 |
| INIT-B | exact recovered historical fitted state | strongest state continuity and identity | depends on R1 or a continuation interpretation | R1/R2/R4 |
| INIT-C | content-identified pre-confirmation initialization dataset | strong custody and replay | requires calibration-population decision | R3/R4 |
| INIT-D | recovered state plus later pre-lock raw market data | continuous expanding history | state transition and cutoff complexity | R2/R4-A |

INIT-A is a constraint, not a complete artifact. INIT-C is an authority form.
INIT-D is a genuine hybrid behavior. INIT-B is the natural R1 state source but
does not select which historical annual boundary snapshot is scientifically
canonical without further authority.

## Hard constraints

Any initialization must exclude candidate outcomes/statistics, end before the
eligibility lock, have immutable content identity and custody, define revision
behavior, reproduce deterministically and be common to all candidates.

Selected initialization architecture: **NONE**. It depends on the unresolved
R1/R4 decision.
