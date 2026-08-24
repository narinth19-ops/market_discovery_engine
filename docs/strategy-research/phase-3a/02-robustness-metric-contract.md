# Phase 3A Robustness Metric Contract

## Temporal diagnostics

- Full period and every entry calendar year, including non-positive years.
- First half: 2016–2020; second half: 2021–2026.
- Existing fixed segments: 2015–2018, 2019–2022, 2023–2026.
- Rolling three-calendar-year windows with one-year steps: 2016–2018 through
  2024–2026. The 2024–2026 window retains the available partial 2026 period.

No window may be shifted, removed, or added after Phase 3 execution.

## Trade concentration

Rank trades by gross return descending, then signal timestamp, entry
timestamp, and original ledger row ascending. Let `k = ceil(p*n)` for top 1%
and 5% diagnostics. Report:

- largest positive trade / sum of positive returns;
- top `ceil(1%*n)` contribution / sum of positive returns;
- top `ceil(5%*n)` contribution / sum of positive returns;
- gross cumulative result after removing each frozen top set.

Winner removal is sensitivity analysis only.

## Path diagnostics

- Additive maximum drawdown from zero.
- Drawdown duration in executed trades from a prior peak until recovery at or
  above that peak; an unfinished final drawdown is reported as censored.
- Longest streak of strictly negative returns.
- Worst entry year and worst fixed segment.

These diagnostics are calculated for gross returns and at every cost level.
They do not authorize a new stop or exit rule.

## Pairwise overlap

For every edge pair report signal-timestamp Jaccard, entry-timestamp Jaccard,
inclusive entry-through-exit exposure-minute Jaccard, and exposure-minute
intersection divided by the smaller exposure set. Overlap is descriptive and
cannot be used to combine or weight edges in Phase 3.
