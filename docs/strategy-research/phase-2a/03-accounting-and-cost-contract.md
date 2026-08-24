# Accounting and cost contract

Each immutable completed trade records hypothesis and source lineage, contract
identity, signal/entry/exit timestamps, prices, short direction, signal ATR,
barriers, exit reason, holding bars, gross price return, gross ATR-normalized
barrier return, total return cost, and net return.

```text
gross_price_return   = (entry_price - exit_price) / entry_price
gross_barrier_return = (entry_price - exit_price) / ATR_at_signal
cost_return          = spread + commission + slippage + financing
net_return           = gross_price_return - cost_return
```

All cost components are finite non-negative return deductions. Zero-cost
fixtures prove accounting symmetry but are not realistic net results. Phase 2B
must supply externally justified cost scenarios before labeling any net result
realistic; costs may not be chosen to preserve profitability.

Independent ledgers prohibit portfolio PnL, capital competition, cross-edge
netting, or portfolio Sharpe in the first fixed run.
