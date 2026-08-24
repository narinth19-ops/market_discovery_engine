# Cost and accounting contract

## Return separation

For each accepted trade, Phase 2 must retain separately:

```text
gross_pnl = direction * position_unit * (exit_price - entry_price)
net_pnl   = gross_pnl - spread_cost - commission - slippage - financing
```

Gross and net returns must use the same timestamps, fills, and denominator.
The denominator and currency conversion must be fixed before performance is
inspected. The Generation-1 `-1/0/+1` outcome remains a lineage comparator and
must not be mislabeled as realized PnL.

## Required cost components

- bid/ask spread at entry and exit;
- broker/exchange commission where applicable;
- adverse slippage, including gap-through-barrier handling;
- financing/rollover if a trade crosses the applicable boundary;
- any instrument-specific contract, point-value, or currency conversion.

No authoritative market-specific cost series is frozen in this phase. Phase 2
is therefore blocked from claiming a realistic net result until a provenance-
bearing cost source and timestamp-alignment rule are approved. This does not
block gross fixed-hypothesis validation.

## Sensitivity boundary

If exact historical costs are unavailable, Phase 2 may report a preregistered
monotone grid from zero through conservative stress levels. Grid endpoints and
steps must be chosen from external execution evidence before strategy PnL is
viewed. No edge-specific grid and no “maximum profitable cost” selection is
allowed as the primary result.

## Accounting requirements

Report trade/event counts, ignored overlapping signals, gross/net return,
turnover, time in market, peak and average exposure, drawdown, concentration,
and barrier/timeout exit counts. Missing prices and infeasible fills fail
closed and remain visible in an exclusion ledger.
