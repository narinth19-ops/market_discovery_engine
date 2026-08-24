# Confirmation Outcome Model Options

Status: **OPTIONS ONLY — NONE SELECTED**

## O-A — Exact historical outcome semantic replay

Object: the proved historical generator, parameters, horizon, direction, and
failure rules for each observation. It offers strongest continuity if a unique
mapping exists. Risks are preserving an unsuitable exploratory mechanic or
claiming provenance that current identity records do not prove. It couples
strongly to D02, D04, D05/D06, and outcome-horizon authority. Identity must bind
the complete generator contract. Reject if provenance cannot uniquely support
it.

If later used, `theta_c > 0` would mean positive expected monthly summary of
that exact historical observation payoff, conditional on the frozen mask.

## O-B — Historical market quantity with a new explicit outcome horizon

Object: a historically recognizable base market quantity, such as simple
close-to-close return, with a newly preregistered forward horizon. It is
interpretable but may change the historical scientific object. Horizon choice
is a material degree of freedom and must be outcome-independent. It couples to
D02, D04 if direction-aligned, D05/D06, and outcome-horizon authority. Identity
must bind price convention, bar/time horizon, missing endpoint, and overlap.

If later used, `theta_c > 0` would mean positive expected monthly summary of
the specified future market move, optionally after a separately frozen
direction transform.

## O-C — Direction-aligned observation outcome

Object: `d_c * B(i)`, where `B` is a separately frozen base outcome and `d_c`
is D04 authority. This makes sign interpretation explicit but is blocked by
D04 and can duplicate direction already embedded in a barrier payoff. It
couples directly to D02, D04, D05/D06, and the base outcome horizon. Identity
must bind both base outcome and direction authority. Reject if historical
meaning was intrinsically signed differently or direction provenance is absent.

If later used, `theta_c > 0` would mean positive expected monthly outcome in
the preregistered candidate direction.

## O-D — Month-ready normalized observation outcome

Object: an observation-level normalized quantity designed for later monthly
aggregation, without performing the aggregation itself. It can improve scale
comparability but may erase the phenomenon or import D05 weighting into D03b.
It couples strongly to D02 and D05/D06, plus D07 numeric authority. Identity
must bind the normalization reference and causal availability. Reject if
normalization is month-dependent, outcome-fitted, or changes the scientific
question silently.

If later used, `theta_c > 0` would mean positive expected monthly summary in
the chosen normalized unit—not necessarily positive raw return or payoff.

## O-E — Dedicated confirmation outcome contract

Object: a fully preregistered future-path functional explicitly acknowledged
as not identical to exploratory `outcome_value`. It avoids false historical
authority but may confirm a new claim rather than the frozen candidate claim.
It couples to D02, D04 where applicable, D05/D06, D07, and outcome-horizon
authority. Identity must bind every transformation and provenance input.
Reject if ADR-0004 continuity cannot support the changed target.

If later used, `theta_c > 0` would mean positive expected monthly summary of
the newly specified confirmation functional; claim language must state that
distinction.

All five are scientifically plausible at preparation level. None is authorized.
