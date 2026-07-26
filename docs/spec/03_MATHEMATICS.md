# Mathematical Components

## Purpose

Mathematics expresses market behavior as measurable variables. Repository
evidence does not support treating subjective trading narratives as facts.
Feature definitions live primarily in `src/features/`; this document organizes
them without replacing implementation or tests.

## Price and Candle Measurements

Implemented components include:

- returns and price change;
- candle range and true range;
- candle body size and body ratio;
- upper/lower wick and wick ratios;
- close position inside the candle;
- rate of change;
- binary feature transforms.

OHLC validity is governed by `docs/data_contract.md`: the high must not be
below open, close, or low; the low must not exceed open or close.

## Rolling Level and Trend Measurements

- arithmetic rolling mean;
- exponential moving average distance;
- rolling-mean distance, velocity, curvature, and z-score;
- rolling standard deviation;
- linear/rolling regression slope;
- regression distance and curvature;
- regression residual volatility;
- rolling regression R-squared;
- directional persistence;
- trend-efficiency ratio.

Several components have ATR-normalized variants so quantities with price units
can be expressed relative to current range/volatility scale.

## Volatility and Range Structure

- average true range;
- Parkinson high-low volatility;
- volatility ratio;
- range-compression ratio;
- quantile-based volatility and compression regimes.

Walk-forward regime boundaries are fitted from earlier training years. The
current test year does not fit its own boundary state. A persisted Parkinson
boundary artifact also exists for fixed-boundary workflows.

## Breakout Structure

The feature layer includes breakout distance, breakout strength, and
breakout-strength quantile buckets. The signal layer uses a breakout generator
to identify event times and directions. The exact formulas and tolerances
remain defined by their modules and tests.

## Previous-day Price Location

The system calculates:

- previous-day high and low;
- ATR-normalized distance from each level;
- distance buckets;
- high/low sweep distances;
- high/low recovery distances;
- high/low rejection indicators;
- bucketed sweep and recovery distances.

These are measurable price-location and liquidity-context variables, not
discretionary chart labels.

## Temporal Context

Implemented context variables include hour of day, hour bucket, day of month,
week of month, month, weekday, and Asia/London/NewYork session labels.
Repository scripts construct sessions from hour ranges. These labels should be
treated as implemented conventions, not universally valid market-session law.

## Quantile Mathematics

Quantile estimators produce boundaries used by bucket classifiers. The active
walk-forward states use tertile probabilities `(1/3, 2/3)` for ATR, range
compression, and Parkinson volatility. Training values accumulate only after
the year has been evaluated.

The boundary artifact for `parkinson_volatility_20` records the training years,
probabilities, and numeric boundaries. Boundary lifecycle and migration are
not formally documented.

## Triple-barrier Outcome

The primary observation pipeline instantiates a triple-barrier outcome with:

- take profit: 1 ATR;
- stop loss: 1 ATR;
- maximum holding: 10 bars;
- trade direction: `-1`.

The generator follows the future price path from an event until take profit,
stop loss, or maximum holding determines the exit. Outcome metadata records
entry, ATR, barriers, exit reason, bars held, direction, and multiples.

These parameter values describe current implementation, not a constitutional
research requirement.

## Dependency and Correctness Rules

- A feature declares required input columns.
- `FeaturePipeline` validates dependencies before transformation.
- Features run in configured order and receive a copied dataframe.
- Composite features may consume outputs of earlier features.
- Tests are the executable source for formulas, boundaries, null handling, and
  numerical behavior.
- Future mathematical changes that alter research meaning require appropriate
  decision and artifact-impact review.

## Known Documentation Gaps

The repository does not contain a consolidated equation catalog, units table,
numeric tolerance policy, or formal reference bibliography. Those facts must
remain sourced from implementation/tests until documented.
