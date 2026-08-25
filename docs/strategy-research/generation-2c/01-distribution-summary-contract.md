# Generation-2C Distribution Summary Contract

Status: `FROZEN — NOT EXECUTED`

## Authority boundary

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md

It freezes the numerical semantics required to summarize Generation-2C
concurrent-exposure distributions.

It does not modify any Generation-2B authority or result.

Frozen Generation-2B execution-result semantic identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

Frozen Generation-2B result artifact byte identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

## Numeric representation

All Generation-2C distribution calculations must use `Decimal`.

No binary floating-point conversion is permitted in the canonical
distribution evaluator.

Counts remain integers.

Shares and derived risk fractions are `Decimal`.

## Observation population

The primary family distribution population consists only of canonical exposure
minutes containing at least one open frozen trade.

Minutes with zero active trades are not inserted into the distribution.

Every exposure minute is represented exactly once.

Inclusive exposure semantics remain:

    entry_timestamp <= exposure_minute <= exit_timestamp

## Mean

For non-empty values:

    mean =
        sum(values) / count(values)

The sum begins from `Decimal(0)`.

Empty distributions are invalid for canonical family and yearly summaries.

## Median

Median must preserve the existing repository convention.

For sorted values of odd cardinality, median is the middle value.

For sorted values of even cardinality, median is the arithmetic midpoint of
the two central values.

## Quantile convention

Generation-2C uses deterministic linear interpolation on the zero-based
ordered-sample index.

For a sorted non-empty sequence:

    x[0], x[1], ..., x[n-1]

and quantile fraction:

    0 <= q <= 1

define:

    h = q * (n - 1)

    lower_index = floor(h)
    upper_index = ceil(h)

If:

    lower_index == upper_index

then:

    Q(q) = x[lower_index]

Otherwise:

    fraction = h - lower_index

    Q(q) =
        x[lower_index]
        + fraction * (
            x[upper_index]
            - x[lower_index]
        )

All quantities, including `q`, `h`, and `fraction`, must be represented with
`Decimal`.

No float conversion is permitted.

This convention deliberately reproduces the existing Generation-2B midpoint
median when `q = 0.5`.

## Required quantiles

The canonical family distribution summaries use:

    p75  = Decimal("0.75")
    p90  = Decimal("0.90")
    p95  = Decimal("0.95")
    p99  = Decimal("0.99")
    p999 = Decimal("0.999")

The label `p999` represents the design's p99.9 requirement.

No other interpolation convention may be substituted after result inspection.

## Minimum and maximum

Minimum and maximum are exact observed values.

They are not interpolated.

## Family distribution fields

For each of the following minute-level quantities:

- active trade count;
- active strategy count;
- summed position multiplier;
- maximum individual position multiplier;
- simultaneous full-ATR risk fraction;

the canonical family summary must contain:

- minimum;
- median;
- mean;
- p75;
- p90;
- p95;
- p99;
- p999;
- maximum.

Integer-valued source quantities may produce fractional interpolated quantiles.

Those interpolated quantiles remain `Decimal` and must not be rounded to
integers.

## Simultaneous full-ATR risk fraction

For every exposure minute:

    simultaneous_full_atr_risk_fraction =
        Decimal(active_trade_count)
        * Decimal("0.001")

This is a deterministic derived feasibility quantity.

It is not:

- portfolio VaR;
- expected loss;
- realized drawdown;
- broker margin;
- required cash capital.

## Threshold counts

Family threshold counts must be exact integer counts of exposure minutes.

Required active-strategy thresholds:

    active_strategy_count >= 2
    active_strategy_count >= 3
    active_strategy_count >= 5
    active_strategy_count == 9

Required summed-position-multiplier thresholds:

    summed_position_multiplier >= Decimal("5")
    summed_position_multiplier >= Decimal("10")
    summed_position_multiplier >= Decimal("20")
    summed_position_multiplier >= Decimal("30")

## Threshold shares

For threshold count `k` and total family exposure-minute count `n`:

    share = Decimal(k) / Decimal(n)

No percentage rounding is part of the canonical result.

Threshold values are descriptive reporting boundaries only.

They are not leverage caps, feasibility limits, optimization parameters, or
deployment recommendations.

## Yearly summaries

Calendar year is determined directly from the canonical exposure-minute
timestamp.

Every year's population contains only exposure minutes occurring in that year.

For each observed year report at minimum:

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

Yearly p95 and p99 use the same canonical quantile convention defined above.

## Determinism requirements

Given identical frozen trade inputs, Generation-2C summary evaluation must be:

- deterministic;
- independent of mapping insertion order;
- independent of input trade ordering;
- free from binary floating-point arithmetic;
- free from result-dependent parameter selection.

## Prohibited adaptations

Generation-2C summary evaluation must not:

- change the strategy family;
- remove exposure minutes;
- insert zero-exposure minutes;
- alter exposure intervals;
- round position multipliers before aggregation;
- choose a quantile convention after observing outputs;
- modify the frozen target-risk fraction;
- cap or clip multipliers;
- derive portfolio weights;
- interpret threshold counts as recommended limits.

## Contract interpretation

This document freezes numerical summarization semantics only.

It does not authorize execution, broker modeling, portfolio PnL construction,
capital allocation, leverage optimization, or strategy selection.
