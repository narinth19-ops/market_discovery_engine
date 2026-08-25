# Generation-2C Portfolio Feasibility Characterization Design

Status: `DESIGN FROZEN — NOT EXECUTED`

## Research boundary

Generation-2C is a downstream portfolio-feasibility characterization of the
frozen Generation-2B corrected execution result.

It does not modify, rerun, reinterpret, optimize, or replace Generation-2B.

Frozen upstream Generation-2B execution-result semantic identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

Frozen Generation-2B result artifact byte identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Frozen target risk fraction:

    0.001

Frozen strategy family:

    STRAT_G1_0001_V1
    STRAT_G1_0013_V1
    STRAT_G1_0002_V1
    STRAT_G1_0016_V1
    STRAT_G1_0019_V1
    STRAT_G1_0024_V1
    STRAT_G1_0027_V1
    STRAT_G1_0023_V1
    STRAT_G1_0022_V1

The exact family and order are immutable inputs to Generation-2C.

## Scientific purpose

Generation-2C answers only the following question:

> Given the already frozen Generation-2B per-trade sizing representation,
> what simultaneous exposure and capital-demand structure would arise if the
> nine frozen strategy ledgers were viewed jointly in time?

This is a feasibility-characterization experiment.

It is not:

- portfolio optimization;
- capital-allocation optimization;
- leverage optimization;
- strategy selection;
- strategy ranking;
- a new market-edge validation phase;
- independent confirmation;
- broker-feasibility certification;
- realistic net-return estimation.

## Upstream authority preservation

Generation-2C must consume existing frozen artifacts read-only.

It must not rewrite:

- Generation-1 artifacts;
- Generation-2A artifacts;
- Phase-2B corrected ledgers;
- Generation-2B execution result;
- Generation-2B interpretation records.

Generation-2C outputs must have new identities and new artifact paths.

## Trade identity and exposure semantics

Every Generation-2C exposure event originates from an existing frozen
Generation-2A / corrected Phase-2B ledger row used by Generation-2B.

No new trade may be generated.

No trade may be deleted.

No signal, entry, exit, barrier, timeout, or direction may be changed.

Exposure time uses the existing repository convention:

    entry_timestamp <= exposure minute <= exit_timestamp

Therefore entry and exit minutes are inclusive.

Generation-2C must preserve the original trade timestamp identities exactly.

## Frozen per-trade position multiplier

For each trade:

    atr_fraction_i =
        atr_at_signal_i / entry_price_i

    position_multiplier_i =
        target_risk_fraction / atr_fraction_i

with:

    target_risk_fraction = 0.001

This is the exact frozen Generation-2B sizing equation.

Generation-2C must recompute or reconstruct this value exactly using Decimal
semantics and verify consistency with Generation-2B.

No cap, floor, clipping, smoothing, averaging, volatility target, broker margin
rule, or strategy-specific adjustment is permitted in the primary
Generation-2C characterization.

## Concurrent exposure unit

The primary observation unit is the canonical exposure minute.

For every minute containing at least one open frozen trade, Generation-2C must
construct the full set of active strategy-trade exposures.

Repeated trades from the same strategy remain distinct trade exposures when
their entry-through-exit intervals overlap.

Generation-2C must not collapse same-strategy overlapping trades into one
position unless a later separately frozen experiment explicitly authorizes
such netting.

## Primary concurrent-exposure quantities

For each exposure minute `t`, report:

    active_trade_count_t

Number of open frozen trades.

    active_strategy_count_t

Number of unique strategies with at least one open trade.

    summed_position_multiplier_t

Sum of frozen position multipliers across all open trades.

    maximum_position_multiplier_t

Largest frozen multiplier among open trades.

    strategy_position_multiplier_t

For each strategy, sum of position multipliers of that strategy's open trades.

The summed position multiplier is a descriptive gross notional/exposure proxy.

It is not broker margin and must not be labeled required cash capital.

## Risk-budget proxy

Because every frozen trade is sized to:

    target_risk_fraction = 0.001

Generation-2C must also report:

    simultaneous_full_atr_risk_fraction_t =
        active_trade_count_t * 0.001

Interpretation:

This is the arithmetic sum of individual one-ATR adverse-move risk budgets if
all currently open trades independently experienced one full adverse ATR move.

This quantity is deliberately conservative/descriptive.

It must not be interpreted as portfolio VaR, expected loss, realized drawdown,
or probability-adjusted joint loss.

No dependence offset or diversification credit is permitted in the primary
metric.

## Strategy aggregation

For every strategy report at minimum:

- total trade count;
- total exposed minutes;
- fraction of observed family exposure minutes active;
- maximum same-strategy concurrent trade count;
- maximum same-strategy summed position multiplier;
- mean and median active position multiplier conditional on exposure.

These are descriptive feasibility metrics only.

## Family concurrency metrics

Generation-2C must report the family distribution of:

- active trade count;
- active strategy count;
- summed position multiplier;
- maximum individual position multiplier;
- simultaneous full-ATR risk fraction.

Required distribution summaries:

- minimum;
- median;
- mean;
- p75;
- p90;
- p95;
- p99;
- p99.9 where supported;
- maximum.

Required threshold counts and shares must include at least:

    active strategies >= 2
    active strategies >= 3
    active strategies >= 5
    active strategies = 9

and:

    summed position multiplier >= 5x
    summed position multiplier >= 10x
    summed position multiplier >= 20x
    summed position multiplier >= 30x

Thresholds are reporting thresholds only.

They are not feasibility limits or recommended caps.

## Temporal characterization

The primary family metrics must also be reported by calendar year.

At minimum, each year must include:

- exposure-minute count;
- mean active trade count;
- maximum active trade count;
- mean active strategy count;
- maximum active strategy count;
- mean summed position multiplier;
- p95 summed position multiplier;
- p99 summed position multiplier;
- maximum summed position multiplier;
- maximum simultaneous full-ATR risk fraction.

This is required because Generation-2B already demonstrated strong
time-varying low-ATR concentration.

## Pairwise overlap

Generation-2C may reuse the existing descriptive overlap semantics:

- signal Jaccard;
- entry Jaccard;
- inclusive exposure-minute Jaccard;
- exposure intersection divided by smaller exposure set.

Pairwise overlap remains descriptive.

It does not authorize portfolio weighting or diversification assumptions.

## Concentration diagnostics

Generation-2C must characterize whether family exposure demand is concentrated
in:

- particular calendar years;
- a small subset of strategies;
- shared signal timestamps;
- shared exposure minutes;
- low-ATR episodes.

At minimum report the contribution of each strategy to exposure minutes above
the family p95 and p99 summed-position-multiplier thresholds.

No strategy may be excluded based on these observations in the primary study.

## Worst observed exposure episodes

Generation-2C must report the largest observed concurrent-exposure episodes.

An episode definition must be frozen before any episode-level result is
inspected.

The primary design does not yet establish a canonical episode-gap threshold.

Therefore the first implementation should characterize exposure minute by
minute and may provide threshold-free contiguous-minute runs only.

Any larger gap-merging rule requires a separately frozen secondary diagnostic.

Required episode fields for contiguous exposure runs include:

- start timestamp;
- end timestamp;
- duration minutes;
- peak active trade count;
- peak active strategy count;
- peak summed position multiplier;
- peak simultaneous full-ATR risk fraction;
- participating strategy identities.

## Accounting boundary

Generation-2C does not create portfolio PnL.

Independent strategy returns must not be naively summed into a portfolio equity
curve.

The primary experiment therefore excludes:

- portfolio cumulative return;
- portfolio Sharpe;
- portfolio drawdown;
- capital compounding;
- cross-strategy netting;
- margin offsets;
- collateral reuse;
- diversification benefit;
- transaction-cost netting.

A future portfolio-PnL experiment requires a separately frozen accounting and
capital-base contract.

## Broker and execution boundary

Generation-2C does not claim broker executability.

The following are outside primary scope:

- broker margin schedules;
- instrument-specific contract sizes;
- minimum lots;
- maximum lots;
- margin-call mechanics;
- maintenance margin;
- financing;
- liquidity;
- spread widening;
- slippage;
- fill probability;
- order-book depth.

These require external execution authority and separate contracts.

## Prohibited adaptations

Generation-2C must not:

- change the nine-strategy family;
- exclude N2 or N3 strategies;
- change strategy predicates;
- change signal timing;
- change entry or exit rules;
- change target risk fraction;
- cap position multipliers;
- optimize leverage;
- optimize exposure thresholds;
- select a portfolio weight;
- assign capital weights;
- use realized Generation-2C results to choose a cap;
- use realized Generation-2C results to choose strategy exclusions;
- introduce result-dependent netting;
- reinterpret Generation-2B classifications.

## Primary success criteria

Generation-2C succeeds if:

1. the exact frozen nine-strategy family is consumed;
2. all upstream artifact identities are verified before analysis;
3. per-trade sizing reconciles to the frozen Generation-2B equation;
4. exposure intervals preserve inclusive entry-through-exit semantics;
5. concurrent exposure is reconstructed deterministically;
6. family and yearly feasibility distributions are reported completely;
7. no upstream artifact is mutated;
8. no portfolio optimization or recommendation is produced.

## Interpretation boundary

Generation-2C may establish:

- observed simultaneous trade counts;
- observed simultaneous strategy counts;
- observed gross exposure/notional proxies;
- observed arithmetic full-ATR risk-budget stacking;
- temporal and cross-strategy concentration of exposure demand;
- observed worst historical concurrency episodes.

Generation-2C cannot establish:

- optimal leverage;
- optimal portfolio weights;
- safe leverage;
- required broker capital;
- liquidation probability;
- realistic portfolio drawdown;
- realistic net portfolio return;
- future exposure distributions;
- independent confirmation of market edges.

Any leverage cap, portfolio weighting, broker feasibility model, or
capital-allocation rule must be a new downstream preregistered experiment.
