# Common fixed execution contract

Contract ID: `STRATEGY_EXECUTION_BASELINE_G1_V1`

## Event and timing

1. **Condition time:** close of source bar `t`, after its final OHLC and all
   rolling/prior-state features are available.
2. **Decision time:** immediately after bar `t` is final and the full predicate
   conjunction has evaluated true.
3. **Entry time:** open of the next canonical source bar `t+1`.

Same-bar-close entry is prohibited: breakout strength and distance predicates
use bar `t` close, while Parkinson/range predicates use its completed high and
low. The next-open rule is the earliest common look-ahead-safe architecture.

## Direction and unit

Each hypothesis opens one normalized short unit. Direction is inherited from
the historical triple-barrier `trade_direction=-1`; it is not re-estimated or
flipped. The signal's `direction=+1` identifies an upward breakout event and
does not authorize a long position.

No leverage, volatility targeting, candidate-specific sizing, or portfolio
capital allocation is permitted in this baseline.

## Holding and exit translation

The executable mapping is H2, mechanically shifted one bar because the
condition-bar close is not an executable after-the-fact entry:

- freeze ATR from condition bar `t`;
- establish short take-profit at `entry_price - 1*ATR_t`;
- establish short stop-loss at `entry_price + 1*ATR_t`;
- inspect bars `t+1` through `t+10`, including the entry bar, in chronological
  order;
- exit at the first barrier; if both are touched in one bar, book the adverse
  stop execution unless higher-resolution ordering authority exists;
- if neither barrier is touched, exit at the close of `t+10`.

This preserves the one-ATR/ten-source-bar scientific geometry while moving the
price anchor to the first executable price. It does not test H1 against H2.
Gap-through-barrier fill mechanics remain a required Phase 2 execution detail
and must be conservative, deterministic, and fixed before PnL inspection.

## Eligibility and failures

An event is skipped with an explicit reason if the next source bar or valid
positive `ATR_t` is unavailable. Missing feature state, nonfinal bars,
noncanonical timestamps, or unknown predicate values fail closed. Skips are
reported; they do not silently change the predicate.

## Forbidden adaptations

- no holding-period or entry-delay optimization;
- no direction flipping;
- no stop-loss or take-profit optimization;
- no candidate-specific leverage or sizing optimization;
- no edge deletion after results without recording post-selection;
- no cost assumption selected to preserve profitability;
- no portfolio combination selected using realized Sharpe.
