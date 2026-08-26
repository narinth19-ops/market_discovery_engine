# Generation-2D Portfolio Accounting and Capital-Base Contract

## Status

DESIGN CONTRACT - PRE-EVALUATION ACCOUNTING AUTHORITY

This contract freezes the minimum portfolio-accounting and capital-base
semantics required for later Generation-2D operational-policy evaluation.

It is subordinate to:

    docs/strategy-research/generation-2d/
    00-portfolio-operational-decision-experiment-design.md

It does not authorize Generation-2D evaluation.

It does not select an operational portfolio policy.

It does not define any numerical operational acceptance threshold.

It does not modify Generation-2C.

## Scientific objective

Generation-2D requires one accounting frame in which candidate portfolio
coordination policies may later be compared without introducing unnecessary
broker, leverage, compounding, netting, or mark-to-market assumptions.

The primary accounting frame must therefore be the minimum deterministic model
capable of representing simultaneous capital demand and realized trade outcome
while preserving the frozen strategy family and trade semantics.

The accounting model must not be selected because it produces favorable
historical Generation-2C outcomes.

Generation-2C is design evidence only and is not evaluation evidence for this
contract.

## Primary capital base

The primary Generation-2D portfolio capital base is:

    FIXED_EXOGENOUS_NORMALIZED_CAPITAL

The normalized initial capital is:

    C0 = Decimal("1")

This value is a dimensionless accounting denominator.

It is not:

- claimed broker cash capital;
- required account equity;
- required margin;
- recommended investment capital;
- inferred required capital;
- leverage;
- a result-derived portfolio limit.

The value `1` is used only as the identity denominator of the normalized
portfolio accounting system.

Changing the monetary unit represented by `C0` must not change dimensionless
Generation-2D return or drawdown results.

## Capital-base evolution

The primary capital base is fixed.

Therefore:

    capital_base(t) = C0

for all evaluated timestamps.

Realized gains and losses do not alter the denominator used to size future
trades in the primary Generation-2D experiment.

The primary accounting model therefore does not compound capital.

This rule prevents previous realized outcomes from altering later exposure
through an unstated path-dependent resizing mechanism.

A compounded or dynamically evolving capital experiment would be a distinct
downstream intervention requiring separate authority.

## Existing trade sizing preservation

Generation-2D must preserve the exact frozen per-trade sizing representation
inherited through Generation-2B and consumed by Generation-2C.

Generation-2D must not:

- recompute strategy sizing;
- rescale position multipliers from portfolio equity;
- volatility-target the portfolio;
- alter target risk fractions;
- infer leverage from historical portfolio outcomes;
- normalize trades again using realized portfolio performance.

Any later operational policy may admit, defer, or reject a trade only if that
intervention is explicitly authorized by a separate policy contract.

The accounting contract itself does not change trade eligibility.

## Primary return unit

The canonical trade outcome for primary Generation-2D accounting is the frozen
gross price-return representation already present in the authoritative trade
evidence:

    gross_price_return

The primary portfolio accounting experiment is:

    GROSS_ONLY

No cost component is introduced by this contract.

This does not imply that transaction costs are zero in reality.

It means only that realistic cost, financing, spread, slippage, and broker
execution authority do not yet exist at the portfolio level.

No realistic net-return claim is authorized.

## Realized PnL accounting

Primary Generation-2D portfolio PnL is realized-only.

For an admitted trade `i`, define normalized realized trade contribution:

    realized_contribution_i =
        position_multiplier_i * gross_price_return_i

The contribution is recognized exactly once at the canonical trade exit
timestamp.

Before exit, the trade contributes no realized PnL to the primary realized
equity path.

This contract does not create an intratrade mark-to-market PnL series.

## Portfolio realized-return aggregation

Let all admitted trades whose canonical exit timestamp equals `t` be `E_t`.

The realized portfolio increment at timestamp `t` is:

    delta_portfolio_return_t =
        sum(
            realized_contribution_i
            for i in E_t
        )

The primary realized portfolio path is additive:

    portfolio_return_t =
        sum(
            delta_portfolio_return_s
            for s <= t
        )

There is no compounding.

There is no multiplication by prior portfolio equity.

There is no cross-strategy outcome netting other than arithmetic aggregation
of independently preserved realized trade contributions at the same timestamp.

## Simultaneous-position accounting

Open positions remain distinct canonical trades.

Generation-2D must not collapse simultaneous same-strategy or cross-strategy
positions into synthetic positions.

Each admitted open trade retains its own:

- strategy identity;
- signal timestamp;
- entry timestamp;
- exit timestamp;
- frozen position multiplier;
- gross price-return outcome.

Simultaneous positions may compete for portfolio-policy capacity only under a
later explicit operational-policy contract.

This accounting contract does not itself impose a concurrency cap or admission
rule.

## Cross-strategy netting

Cross-strategy netting is prohibited in the primary Generation-2D accounting
model.

Opposing or offsetting exposures must not be used to reduce:

- position multiplier;
- arithmetic risk-budget demand;
- reserved capital demand;
- strategy participation;
- concurrent trade counts.

Likewise, realized gains from one trade do not retrospectively erase the
existence or capital demand of another simultaneously open trade.

Any future netting model requires separate scientific and execution authority.

## Capital competition

The fixed normalized capital base is shared conceptually by the portfolio, but
this accounting contract does not yet define an admission policy for scarce
capital.

Therefore:

    CAPITAL_COMPETITION_POLICY = UNRESOLVED

A later operational-policy contract must define what happens when simultaneous
eligible trades imply demand exceeding an authorized portfolio constraint.

The accounting model must not silently resolve this by:

- proportional scaling;
- first-come selection;
- strategy priority;
- random selection;
- portfolio weighting;
- trade deletion.

## Collateral and broker margin

Broker collateral and margin semantics are excluded from the primary accounting
model.

Therefore:

    BROKER_MARGIN_MODEL = NOT_APPLICABLE_TO_PRIMARY_ACCOUNTING

The fixed normalized capital base is not broker margin.

The model must not claim:

- broker executability;
- margin adequacy;
- liquidation safety;
- required deposit;
- required cash capital.

Any such claim requires a separate broker/execution contract.

## Unrealized PnL

The primary Generation-2D accounting model does not include unrealized PnL.

Therefore:

    UNREALIZED_PNL_MODEL = EXCLUDED

This exclusion is scientific rather than an assertion that unrealized PnL is
economically irrelevant.

A mark-to-market experiment would require authoritative intratrade valuation
prices, timestamp semantics, missing-price behavior, and liquidation semantics.

Those are outside this contract.

## Primary equity representation

Define normalized realized equity as:

    realized_equity_t =
        C0 + portfolio_return_t

Because `C0` is fixed as the accounting denominator, realized equity is a
reporting path only.

It does not feed back into future position sizing.

The primary model must fail closed if an implementation attempts to use
`realized_equity_t` to resize a later frozen trade.

## Drawdown convention

Generation-2D primary drawdown is calculated on the normalized realized equity
path.

For every realized-event timestamp `t`:

    running_peak_t =
        max(
            realized_equity_s
            for s <= t
        )

    drawdown_t =
        realized_equity_t - running_peak_t

Therefore:

    drawdown_t <= 0

The primary maximum drawdown magnitude is:

    maximum_drawdown =
        max(
            -drawdown_t
            for all realized-event timestamps t
        )

This is:

    REALIZED_ONLY_ADDITIVE_DRAWDOWN

It is not:

- mark-to-market drawdown;
- broker liquidation drawdown;
- intratrade adverse excursion;
- margin drawdown;
- compounded-equity drawdown.

## Timestamp ordering

All portfolio accounting must use canonical UTC timestamps inherited from the
frozen upstream trade records.

For multiple exits at the same canonical timestamp:

1. all contributions at that timestamp are treated as simultaneous;
2. their arithmetic sum forms one portfolio return increment;
3. no within-timestamp ordering may change the result.

No strategy identity may receive priority merely because of input ordering.

## Missing and invalid outcome behavior

Generation-2D accounting must fail closed when an admitted trade required for
portfolio evaluation has:

- missing canonical entry timestamp;
- missing canonical exit timestamp;
- invalid timestamp ordering;
- missing position multiplier;
- non-finite position multiplier;
- missing gross price return;
- non-finite gross price return;
- missing required strategy identity.

Such a trade must not be silently removed from the evaluation population.

The later evaluation contract must define whether such evidence produces:

    INVALID

or another preregistered disposition.

## Numerical semantics

All scientifically material Generation-2D accounting arithmetic must use
`Decimal`.

Binary floating-point arithmetic must not define:

- position-multiplier aggregation;
- portfolio-return aggregation;
- realized equity;
- drawdown;
- capital-demand ratios;
- operational acceptance metrics.

Canonical Decimal construction and serialization rules must be frozen before
implementation.

## Transaction costs

The primary Generation-2D accounting contract is gross-only.

Therefore:

    TRANSACTION_COST_MODEL = EXCLUDED_FROM_PRIMARY

Existing historical hypothetical cost scenarios do not automatically become
portfolio-level transaction-cost authority.

A later cost-aware experiment must prospectively freeze:

- spread model;
- commission model;
- slippage model;
- financing model;
- unit conversion;
- aggregation treatment;
- interaction with simultaneous execution.

Costs must not be chosen after observing Generation-2D evaluation results.

## Financing

Financing is excluded from the primary accounting contract.

Therefore:

    FINANCING_MODEL = EXCLUDED_FROM_PRIMARY

No financing-adjusted return claim is authorized.

## Compounding

Primary Generation-2D accounting explicitly prohibits compounding.

Therefore:

    COMPOUNDING_MODEL = NONE

This decision is not based on observed Generation-2C profitability.

It exists to prevent realized outcomes from creating an additional endogenous
position-sizing intervention before such an intervention has independent
scientific authority.

## Accounting invariance

For identical admitted frozen trades and identical operational-policy decisions,
the accounting result must be:

- deterministic;
- independent of input row order;
- independent of mapping insertion order;
- independent of filesystem traversal order;
- invariant to arbitrary renaming of non-semantic container objects;
- free from result-dependent parameter selection.

## Separation from operational policy

This contract defines accounting semantics only.

It does not authorize:

- maximum active strategy count;
- maximum active trade count;
- maximum summed position multiplier;
- maximum simultaneous full-ATR risk fraction;
- leverage cap;
- portfolio weights;
- strategy exclusions;
- overlap threshold;
- admission priority;
- portfolio capital allocation;
- required broker capital.

Those remain separate Generation-2D scientific decisions.

## Separation from evaluation evidence

The accounting model is frozen before Generation-2D evaluation evidence is
authorized.

Generation-2C is not used as evaluation evidence for choosing this accounting
model.

Historical Generation-2C values must not be used to alter this contract after
the fact.

Any later amendment creates a new contract version and may not replace the
original frozen contract for already inspected evaluation evidence.

## Current accounting disposition

At this contract boundary:

    PORTFOLIO_ACCOUNTING_MODEL =
        FIXED_NORMALIZED_REALIZED_ADDITIVE_GROSS_ONLY

    PORTFOLIO_CAPITAL_BASE =
        FIXED_EXOGENOUS_NORMALIZED_CAPITAL

    NORMALIZED_INITIAL_CAPITAL =
        Decimal("1")

    CAPITAL_BASE_EVOLUTION =
        FIXED

    COMPOUNDING_MODEL =
        NONE

    POSITION_SIZING_FEEDBACK_FROM_PORTFOLIO_EQUITY =
        PROHIBITED

    REALIZED_PNL_MODEL =
        EXIT_TIMESTAMP_REALIZATION

    UNREALIZED_PNL_MODEL =
        EXCLUDED

    CROSS_STRATEGY_NETTING =
        PROHIBITED

    TRANSACTION_COST_MODEL =
        EXCLUDED_FROM_PRIMARY

    FINANCING_MODEL =
        EXCLUDED_FROM_PRIMARY

    PRIMARY_DRAWDOWN_MODEL =
        REALIZED_ONLY_ADDITIVE_DRAWDOWN

    BROKER_MARGIN_MODEL =
        NOT_APPLICABLE_TO_PRIMARY_ACCOUNTING

    CAPITAL_COMPETITION_POLICY =
        UNRESOLVED

    GENERATION_2D_OPERATIONAL_POLICY =
        NOT_SELECTED

    GENERATION_2D_ACCEPTANCE_CRITERIA =
        UNRESOLVED

    GENERATION_2D_EVALUATION =
        NOT_AUTHORIZED

No numerical operational threshold is selected.

No strategy is excluded.

No portfolio weight is selected.

No leverage is selected.

No required broker capital is claimed.

No Generation-2C artifact is modified.

No Generation-2D evaluation or production execution is authorized.
