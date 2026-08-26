# Generation-3 Execution Semantics Authority Contract

Status: `FROZEN — EXECUTION ASSIGNMENTS UNRESOLVED`

This contract freezes the authority boundary required before any Generation-3
candidate may receive executable strategy semantics.

It does not authorize historical evaluation, optimization, backtesting,
parameter search, or strategy execution.

## Authority state

`GENERATION_3_EXECUTION_AUTHORITY = FROZEN`

`GENERATION_3_EXECUTION_ASSIGNMENTS = UNRESOLVED`

`GENERATION_3_HISTORICAL_EVALUATION = NOT_AUTHORIZED`

The frozen Generation-3 family remains the exact 11-candidate design family
bound by the existing Generation-3 hypothesis registry and direction
adjudication.

No candidate receives executable semantics through this contract.

## Generation-1 separation

Generation-1 execution semantics are historical reference evidence only.

`GENERATION_1_EXECUTION_INHERITANCE = PROHIBITED`

`GENERATION_1_OUTCOME_BASED_SELECTION = PROHIBITED`

The following Generation-1 properties must not be copied into Generation 3
merely because they already exist:

- short economic direction;
- next-bar-open entry;
- one-ATR take-profit;
- one-ATR stop-loss;
- ten-bar timeout;
- one-active-trade policy;
- Generation-1 gap or barrier handling;
- Generation-1 cost assumptions.

Generation-1 R3/R4 outcomes must not be used to select alternative Generation-3
execution rules.

## Required execution dimensions

A future Generation-3 executable hypothesis must explicitly freeze every one
of the following dimensions before historical evaluation:

- decision timestamp
- entry timestamp
- entry price
- position direction
- take-profit semantics
- stop-loss semantics
- timeout / maximum holding horizon
- same-bar barrier ordering
- gap-through-barrier handling
- repeated-signal policy
- overlap policy
- position sizing
- cost accounting

No omitted execution dimension may be inferred from Generation 1 or from an
implementation default.

## Direction dependency

Economic direction and direction-dependent execution are separate authority
layers.

`DIRECTION_DEPENDENT_EXECUTION_REQUIRES_RESOLVED_DIRECTION`

`UNRESOLVED_DIRECTION_FAILS_CLOSED`

A candidate whose economic direction remains `UNRESOLVED` must not receive:

- direction-specific take-profit semantics;
- direction-specific stop-loss semantics;
- signed position sizing;
- signed PnL accounting;
- direction-specific gap handling.

The current direction adjudication leaves all 11 candidates unresolved.
Therefore direction-dependent execution assignment remains prohibited.

## Direction-independent semantics

Direction-independent execution questions may be specified structurally in a
later authority milestone, but such specification must remain result-free.

Examples include:

- when a completed observation becomes decision-eligible;
- what market timestamp may first be acted upon;
- treatment of repeated events;
- simultaneous-event ownership;
- missing-price failure behavior;
- deterministic timestamp ordering.

Even these rules require a separately frozen assignment authority before
historical evaluation.

## Parameter-search prohibition

No historical outcome may be used to choose execution parameters.

Prohibited procedures include:

- comparing alternative holding horizons using returns;
- comparing alternative stops using returns;
- comparing alternative targets using returns;
- comparing alternative entry delays using returns;
- evaluating both economic directions and retaining the better result;
- selecting overlap rules using observed profitability;
- selecting sizing rules using observed profitability;
- tuning costs or fill assumptions to preserve a candidate.

Execution parameters must originate from explicit prior authority or remain
unresolved.

## Fail-closed rules

Generation-3 historical evaluation must fail closed if any candidate lacks any
required executable field.

Historical evaluation must also fail closed if:

- direction is unresolved where direction-dependent semantics are required;
- an execution field is inherited implicitly from Generation 1;
- implementation defaults substitute for frozen authority;
- multiple execution alternatives are supplied for comparison;
- outcome information participates in assignment;
- execution semantics differ between candidates without explicit
  candidate-specific authority;
- the frozen 11-candidate family is changed.

## Candidate-specific authority

This contract does not require all 11 candidates eventually to share identical
execution semantics.

However, any candidate-specific difference must be justified independently
before outcome inspection and must be represented explicitly in the future
execution-assignment artifact.

Absence of candidate-specific authority means the field remains unresolved.

## Current disposition

Current state:

- Generation-3 family: frozen at 11 design candidates;
- mechanism classes: unresolved;
- economic directions: unresolved;
- execution semantics: unresolved;
- historical evaluation: not authorized;
- optimization: not authorized;
- Generation-2D prospective evidence: isolated.

The next milestone may define a result-free Generation-3 execution-assignment
schema and determine which direction-independent fields can be frozen before
direction resolution.

It must not execute the family or inspect historical strategy outcomes.
