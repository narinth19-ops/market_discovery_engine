# Generation-2B Executable Risk-Normalized Sizing Design

Status: `DESIGN FREEZE — NOT EXECUTED`

## Research objective

Generation-2B tests whether the normalized robustness observed in
Generation-2A can be translated into an executable economic-return
representation using deterministic ATR-risk-normalized position sizing.

Generation-2B is a new exploratory strategy-research generation.

It is not:

- independent confirmation;
- deployment authorization;
- portfolio construction;
- live-trading authorization;
- retrospective modification of Generation-1 or Generation-2A.

## Upstream authority

Generation-2B is authorized by the frozen Generation-2A result:

    generation2a_normalized_result_identity =
    sha256:6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9

Generation-2A classification inventory:

- N1: 6
- N2: 1
- N3: 2
- N4: 0
- N5: 0

Generation-2A family gate:

    G2B_RISK_NORMALIZED_SIZING_RESEARCH_SUPPORTED = TRUE

## Frozen hypothesis family

Generation-2B evaluates the complete nine-strategy Generation-2A family.

The family is:

- STRAT_G1_0001_V1
- STRAT_G1_0013_V1
- STRAT_G1_0002_V1
- STRAT_G1_0016_V1
- STRAT_G1_0019_V1
- STRAT_G1_0024_V1
- STRAT_G1_0027_V1
- STRAT_G1_0023_V1
- STRAT_G1_0022_V1

No strategy is included or excluded based on its Generation-2A class.

## Frozen execution geometry

Generation-2B does not alter the underlying market-event or execution path.

The following remain unchanged:

- predicates;
- short direction;
- condition timing;
- next-canonical-bar-open entry;
- one-ATR take-profit;
- one-ATR stop-loss;
- ten-source-bar timeout;
- overlap policy;
- collision policy;
- gap-through policy;
- missing-data and eligibility rules.

Generation-2B consumes the corrected immutable Phase-2B trade ledgers.
It does not regenerate trades.

## Risk-normalized sizing representation

For trade i define:

    atr_fraction_i =
        ATR_at_signal_i / entry_price_i

The frozen risk-normalized position multiplier is:

    position_multiplier_i =
        target_risk_fraction / atr_fraction_i

Therefore the gross economic return is:

    gross_sized_return_i =
        gross_price_return_i * position_multiplier_i

Using the frozen trade-return identities:

    gross_price_return_i =
        gross_barrier_return_i * atr_fraction_i

the same result must satisfy:

    gross_sized_return_i =
        gross_barrier_return_i * target_risk_fraction

This identity must be verified exactly within Decimal representation.

## Frozen target risk fraction

Generation-2B uses:

    target_risk_fraction = 0.001

Interpretation:

- one full ATR adverse move corresponds to 0.1% gross capital return
  before transaction costs;
- the value is a common representation scale applied identically to all
  strategies and all trades;
- it is not optimized from Generation-2B results;
- it is not a deployment sizing recommendation;
- no alternative target-risk grid is part of the primary experiment.

Because this is a common positive scalar transformation, gross sign,
temporal ordering, and concentration ordering relative to the normalized
Generation-2A representation must be preserved except where gap/timeout
outcomes already differ from ±1 ATR.

## Position multiplier semantics

The primary Generation-2B representation does not impose hindsight-derived
caps, floors, volatility targets, leverage ceilings, or candidate-specific
multipliers.

No multiplier truncation is permitted in the primary analysis.

The unbounded theoretical multiplier is retained diagnostically so that its
distribution and practical executability can be assessed separately.

A future capped or broker-constrained implementation requires a separate
pre-execution contract.

## Required sizing diagnostics

For every strategy report:

1. trade count;
2. minimum, median, mean, maximum position multiplier;
3. multiplier quantiles;
4. ATR-fraction distribution;
5. gross sized cumulative return;
6. gross sized mean return;
7. yearly gross sized results;
8. fixed EARLY/MIDDLE/LATE results;
9. first-half and second-half results;
10. rolling three-year results;
11. top-1% and top-5% concentration in sized-return space;
12. exact reconciliation to:
       gross_barrier_return * target_risk_fraction;
13. comparison with Generation-1 raw price-return concentration;
14. comparison with Generation-2A normalized concentration.

## Economic-return interpretation

Generation-2B gross sized return is an executable representation of
risk-normalized exposure under the frozen sizing equation.

It is not yet a realistic net return.

Historical transaction-cost authority remains unavailable.

## Cost boundary

Generation-1 and Phase-3 hypothetical cost values are round-trip return
fractions for one normalized unit in raw price-return space.

Under position sizing, a cost representation must scale consistently with
position exposure.

Generation-2B primary classification therefore remains gross-only.

No existing raw price-return cost value may be subtracted directly from
gross_barrier_return or from another mismatched unit.

Any transaction-cost sensitivity requires a separately frozen
position-scaled cost contract before execution and remains secondary unless
independent cost authority is obtained.

## Deterministic robustness interpretation

Generation-2B is primarily a translation/reconciliation experiment.

Because:

    gross_sized_return =
        gross_barrier_return * positive_constant

the gross temporal and concentration classification should reproduce the
Generation-2A N1/N2/N3/N4/N5 structure when no additional sizing constraints
are introduced.

A mismatch between the two representations without a mathematically valid
cause is an execution or implementation failure.

## Practical executability gate

Generation-2B must separately report the observed position-multiplier
distribution.

No cap, floor, or leverage rule may be chosen after inspecting this
distribution and then retroactively inserted into the primary result.

If the multiplier distribution indicates impractical exposure, the next
research step must be a new separately frozen constrained-sizing experiment.

## Prohibited adaptations

Generation-2B must not:

- change strategy predicates;
- change direction;
- change TP or SL;
- change timeout;
- change entry delay;
- add calendar or regime filters;
- exclude N2 or N3 strategies from the family;
- optimize target_risk_fraction;
- optimize leverage;
- introduce result-dependent caps or floors;
- combine strategies;
- allocate portfolio capital across strategies;
- replace Generation-1 or Generation-2A classifications.

## Success interpretation

Generation-2B success requires:

1. exact mathematical reconciliation between normalized and sized returns;
2. preservation of Generation-2A robustness structure in sized-return space;
3. complete reporting of the theoretical position-multiplier distribution.

Success supports a later separately frozen constrained-execution or
cost-authority experiment.

It does not authorize deployment.

## Failure interpretation

Failure of exact reconciliation indicates an implementation or authority
defect.

Practical failure due to extreme theoretical multipliers does not invalidate
Generation-2A normalized expectancy. It indicates that a constrained sizing
architecture must be researched separately.

## Lineage

Generation-1 remains immutable historical evidence.

Generation-2A remains immutable normalized-representation evidence.

Generation-2B is a new exploratory economic-representation generation and
must receive new contract, execution-manifest, code, artifact, and result
identities before execution.
