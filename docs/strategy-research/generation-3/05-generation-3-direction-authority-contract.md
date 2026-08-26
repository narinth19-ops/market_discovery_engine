# Generation-3 Direction Authority Contract

Status: `FROZEN — DIRECTION SELECTION AUTHORITY ONLY`

## Purpose

This contract freezes the authority required to assign economic trading
direction to the 11 Generation-3 design candidates.

It does not assign LONG or SHORT to any candidate.

It does not authorize historical evaluation.

## Existing direction lineage

Historical Generation-1 research distinguished:

    breakout event direction = +1

from:

    economic outcome direction = short
    trade_direction = -1

That distinction remains scientifically valid historical lineage.

However, Generation-3 is a new research family.

Therefore the Generation-1 short direction is reference evidence only and is
not inherited automatically.

## Generation-3 direction state

The frozen Generation-3 design registry contains:

    11 candidates

and every candidate currently has:

    direction = UNRESOLVED

This state is correct.

## Prohibited direction rules

Generation-3 direction must not be selected by:

- Generation-1 strategy PnL;
- Phase-3B R3/R4 classifications;
- reversing Generation-1 direction because the prior strategy failed;
- choosing the historically better side;
- trying LONG and SHORT and retaining the winner;
- trade frequency;
- Sharpe ratio;
- drawdown;
- profit factor;
- hit rate;
- posterior confidence;
- posterior lift;
- canonical rank;
- pattern score;
- future-confirmation evidence.

Direction selection must occur before Generation-3 outcome inspection.

## Event direction is not economic direction

The breakout event has positive event orientation:

    breakout event direction = +1

This does not imply:

    LONG

and does not imply:

    SHORT

Event orientation describes the observed market event.

Economic direction requires a separate scientific mechanism.

## Admissible direction authority classes

### A1 — Continuation mechanism

A candidate may receive:

    LONG

only if a prospective scientific hypothesis states that the conditioned
breakout event is expected to exhibit continuation over the frozen economic
horizon.

The authority must be stated before outcome inspection.

### A2 — Reversion mechanism

A candidate may receive:

    SHORT

only if a prospective scientific hypothesis states that the conditioned
breakout event is expected to mean-revert over the frozen economic horizon.

The authority must be stated before outcome inspection.

### A3 — External market-mechanism authority

Direction may be bound from an externally justified microstructure, behavioral,
risk-transfer, liquidity, or market-mechanism theory provided:

- the mechanism predates Generation-3 outcome inspection;
- the mapping to the exact candidate semantics is explicit;
- the authority does not use Generation-1 strategy performance to choose side.

### A4 — Direction unresolved

If no defensible mechanism distinguishes continuation from reversion:

    direction = UNRESOLVED

The candidate must not be historically evaluated as a strategy.

Unresolved direction is a valid scientific disposition.

## Candidate-specific requirement

Direction authority is candidate-specific.

A single global direction rule for all 11 candidates is prohibited unless one
mechanism explicitly applies to all 11 semantic signatures.

Different semantic signatures may legitimately receive different directions
if separate prospective mechanisms justify them.

## No bidirectional search

The following procedure is prohibited:

    evaluate LONG
    evaluate SHORT
    choose better result

It constitutes outcome-driven direction selection.

A candidate may have only one preregistered economic direction in its first
Generation-3 historical evaluation.

## No automatic Generation-1 inheritance

The rule:

    Generation-1 used SHORT
    therefore Generation-3 uses SHORT

is prohibited.

The rule:

    Generation-1 SHORT failed
    therefore Generation-3 uses LONG

is also prohibited.

Both would make Generation-3 direction dependent on the prior strategy
experiment.

## Mechanism statement requirements

Before a candidate direction can be frozen, its authority record must state:

1. Generation-3 candidate identity.
2. Exact canonical-pattern ancestry.
3. Semantic signature.
4. Proposed economic direction.
5. Mechanism class:
       CONTINUATION
       REVERSION
       EXTERNAL_MECHANISM
6. Scientific rationale.
7. Expected economic horizon.
8. Why the mechanism applies to this candidate.
9. Confirmation that no Generation-3 outcomes were inspected.
10. Confirmation that Generation-1 strategy outcomes did not select direction.

## Direction and execution separation

Direction authority does not freeze:

- entry timing;
- exit timing;
- TP;
- SL;
- holding period;
- sizing;
- overlap;
- transaction costs.

Those remain separate downstream authorities.

## Current authority

    GENERATION_3_DIRECTION_SELECTION_AUTHORITY = FROZEN

    GENERATION_3_DIRECTION_ASSIGNMENTS = UNRESOLVED

    GENERATION_3_EXECUTION_CONTRACT = NOT_YET_FROZEN

    GENERATION_3_HISTORICAL_EVALUATION = NOT_AUTHORIZED

    GENERATION_3_OPTIMIZATION = NOT_AUTHORIZED

## Next milestone

The next milestone is:

    GENERATION_3_CANDIDATE_MECHANISM_ADJUDICATION

Its purpose is to determine whether each of the 11 candidates has sufficient
prospective mechanism authority for:

    LONG
    SHORT
    or
    UNRESOLVED

No historical strategy outcome may participate in that adjudication.
