# Regime and Bucket Fitting Authority

## Expanding fitted regimes

ATR, range compression, and Parkinson regimes use tertile probabilities
`(1/3, 2/3)` over accumulated prior observations. The first year establishes
training state and is not evaluated. Each later year is transformed using state
available before that year's update; the current year is appended only after
transformation. This is **PAST_ONLY_INFORMATION** with an expanding window, not
full-sample fitting.

`QuantileBucketFeature` creates right-inclusive intervals with the lowest edge
included. Null source values remain unassigned. Normal fitting rejects
non-increasing boundaries; historical code includes a reduced-label fallback
when both estimated tertiles coincide. The confirmation meaning of that
insufficient-variation path is not approved.

## Fixed buckets

- breakout: `<=0→none`, `(0,.25]→Q1`, `(.25,.50]→Q2`,
  `(.50,1.00]→Q3`, `>1.00→Q4`;
- PDH/PDL: `[-inf,-.5]→below`, `(-.5,.5]→near`,
  `(.5,inf]→above` under the historical pandas cut behavior.

These require no fitted category state but depend on their rolling/point-in-time
F1 features.

## Candidate meaning requirement

For the three regimes, historical reproduction requires both algorithm and
year-specific fitted state. A prospective confirmation definition still needs
a decision among historical-parameter reuse, prospective past-only refitting,
or a new frozen feature-state authority. None is selected here.

For fixed buckets, the algorithm is sufficient only after upstream F1,
timezone, numeric and null contracts are frozen.

## Leakage classification

- past-only/training-only: ATR regime, range-compression regime, Parkinson
  regime, breakout bucket, PDH bucket, PDL bucket;
- static calendar: session, weekday;
- full-sample-dependent dimensions: **none in the traced S04 validation path**;
- unknown historical temporal authority: **none**, subject to the exact
  provenance-bound workflow;
- confirmation application authority: **open for all eight**.
