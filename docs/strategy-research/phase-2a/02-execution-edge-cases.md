# Execution edge cases

## OHLC evaluation order

For each held bar, including the entry bar:

1. if short-position open is at/above SL, exit at that adverse open;
2. if open is at/below TP, exit conservatively at TP, not the better open;
3. otherwise evaluate high/low touches;
4. if both barriers are touched, exit at SL;
5. otherwise exit at the single touched barrier;
6. if this is holding bar 10, exit at its close.

OHLC does not reveal intrabar ordering. The collision rule is intentionally
adverse and was frozen before historical strategy results. With positive ATR,
one opening price cannot simultaneously be below short TP and above short SL.

## Canonical failures

- timestamps must be timezone-naive canonical UTC and bars strictly ordered;
- event timestamps must be nondecreasing and bind exact bars;
- immediate next bar means exactly one minute later;
- OHLC must be finite, positive, and internally consistent;
- ATR must be finite and positive;
- incomplete ten-bar horizon without an earlier exit produces no completed
  trade and records `insufficient_exit_horizon`;
- lineage mismatch fails before evaluation.

The timeout index is explicit: signal at `t`, entry at `t+1`, and the tenth
held bar is `t+10`.
