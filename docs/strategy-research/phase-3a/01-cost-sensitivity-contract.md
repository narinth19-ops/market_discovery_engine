# Phase 3A Hypothetical Cost-Sensitivity Contract

Historical transaction-cost authority is `NOT_AVAILABLE`. Every output must
be labelled `HYPOTHETICAL EXECUTION COST SENSITIVITY`, never historical
realized or realistic cost.

## Unit and application

Cost is a dimensionless round-trip return fraction per executed trade, in the
same return space as `gross_price_return`:

```text
net_trade_return(c) = gross_price_return - c
```

It is not a price amount, pip count, percentage point, or one-way charge.
Grid values are parsed from exact decimal strings before calculation.

## Common frozen grid

| Return fraction | Basis-point equivalent |
|---:|---:|
| 0.0000000 | 0.000 bp |
| 0.0000025 | 0.025 bp |
| 0.0000050 | 0.050 bp |
| 0.0000075 | 0.075 bp |
| 0.0000100 | 0.100 bp |
| 0.0000125 | 0.125 bp |
| 0.0000150 | 0.150 bp |
| 0.0000200 | 0.200 bp |
| 0.0000500 | 0.500 bp |
| 0.0001000 | 1.000 bp |

The same monotonic grid applies to all nine edges. It was frozen after Phase
2B results were known and therefore cannot support an independent-confirmation
claim.

## Break-even

For `n` trades:

```text
net cumulative(c) = gross cumulative - n*c
c_break_even = mean gross trade return
```

When shifted returns contain both positive and negative values, profit factor
equals one at the same zero-sum break-even. Profit factor is otherwise
reported directly at each grid level rather than extrapolated by an unsupported
formula.

At every grid point preserve gross metrics and report trade count, net sum,
mean, median, win rate, profit factor, additive maximum drawdown, annual net
results, and positive/negative year counts.
