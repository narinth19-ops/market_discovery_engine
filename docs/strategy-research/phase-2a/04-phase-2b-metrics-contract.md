# Phase 2B metrics contract

The first complete run must publish every hypothesis, including losses, with:

- accepted trade count and excluded/ignored event counts;
- gross and net cumulative return under the frozen aggregation convention;
- arithmetic mean and median trade return;
- win rate and profit factor;
- maximum drawdown;
- turnover/trade frequency and exposure fraction;
- average holding bars;
- TP, SL, collision, gap, and timeout counts;
- yearly trade count, net return, and win rate;
- concentration by year and relevant session;
- simultaneous-event and cross-hypothesis exposure overlap.

The aggregation/compounding and drawdown capital-base conventions must be
frozen in the Phase 2B run contract before execution. Sharpe is excluded from
the primary metrics because no dependence-aware sampling and annualization
contract is yet frozen. Trade-level IID significance is prohibited.

No metric is populated in Phase 2A.
