# Research Pipeline

## Overview

The active research flow is a filesystem-oriented sequence of Python scripts
and reusable source modules. No external scheduler or workflow engine is
evidenced. Commands, paths, and output filenames are defined by scripts.

## Stage 1: Acquire and Validate Market Data

Two evidenced paths exist:

1. HistData archives/monthly files are downloaded or placed under `data/`,
   extracted, and merged into annual XAUUSD minute CSVs.
2. TwelveData is accessed through a transport/client/provider/adapter chain and
   written to DuckDB with resumable checkpoints.

Relevant scripts:

- `download_market_data.py`
- `download_xauusd_history.py`
- `merge_histdata_year.py`
- `run_dataset_coverage_report.py`

The long research baseline uses annual HistData CSVs. The inspected DuckDB is
not the source of the 2015-2026 observation baseline.

## Stage 2: Build Features and Boundaries

`FeaturePipeline.from_config("configs/features.yaml")` constructs the ordered
feature pipeline. The current config selects returns, true range, ATR,
breakout strength and bucket, range compression, previous-day levels, and
Parkinson volatility.

`build_feature_boundaries.py` can stream annual data to fit and store reusable
quantile boundaries. Dynamic walk-forward regimes are separately fitted from
prior-year state during evaluation.

## Stage 3: Build Signal Observations

`build_observation_cache.py` discovers annual XAUUSD CSV files and delegates to
`YearlyObservationCacheBuilder`.

For each year:

1. Parse OHLCV.
2. Apply configured features.
3. Derive ATR, session, and weekday context.
4. Generate breakout events.
5. Evaluate triple-barrier outcomes.
6. Build and enrich signal observations.
7. Persist `observations_<year>.parquet`.

See [06_DATA_MODEL.md](06_DATA_MODEL.md) for the observation schema.

## Stage 4: Candidate Discovery

`run_candidate_discovery.py` loads
`configs/research/candidate_discovery.yaml`. The current candidate universe
contains session, weekday, ATR regime, range-compression regime, Parkinson
volatility regime, breakout-strength bucket, PDH/P​​DL distance buckets, and
hour bucket. `atr_regime=high` is injected as a base filter.

Candidates are generated deterministically, split into static and
walk-forward-dependent predicates, and processed in batches of five.
Mask indexes and prefix reuse reduce repeated boolean filtering.

Annual observation caches are evaluated chronologically. Fold summaries are
streamed to `.candidate_discovery_summaries.csv`, then aggregated into:

- `candidate_discovery_walk_forward.csv`;
- `candidate_discovery_ranking.csv`;
- `candidate_discovery_forward_report.csv`;
- `candidate_discovery_timing.csv`;
- candidate feature summary/importance;
- interaction survival report.

## Stage 5: Walk-forward Evaluation

`IncrementalWalkForward` owns accumulated training values and quantile states.
The first year trains only. For every later year:

1. Fit boundaries from previous years.
2. Transform the current test year.
3. Apply candidate predicates.
4. Summarize out-of-sample outcomes.
5. Add the completed year to future training state.

The partial-forward-year policy currently identifies 2026.

## Stage 6: Statistical Validation

`run_candidate_statistical_validation.py`:

1. reads candidate ranking;
2. loads selected observation columns;
3. streams leakage-safe filtered outcomes;
4. calculates mean, effect size, power, and p-value;
5. applies Benjamini-Hochberg correction;
6. joins statistics to ranking;
7. writes `validated_edge_report.csv`.

See [04_STATISTICS.md](04_STATISTICS.md).

## Stage 7: Stability, Interaction, and Contribution

- `run_candidate_stability_report.py` builds fold stability.
- `run_three_way_interaction_summary.py` connects triples to pairwise parents.
- `run_feature_contribution_report.py` combines validation, stability, and
  survival.
- `run_edge_stability_report.py` supplies readiness/quality evidence.

These artifacts provide evidence distinct from raw significance.

## Stage 8: Edge Selection and Registry

`run_validated_edge_registry.py` joins ranking, validation, forward, stability,
and survival evidence. It emits:

- selection report and summary;
- failure summary;
- validated edge registry;
- pattern summary and ranking;
- pattern dominance;
- canonical patterns;
- clusters;
- robustness ranking.

Every candidate remains visible in the selection report, including rejected
candidates and failed rules.

## Stage 9: Interaction Expansion

`run_interaction_expansion.py` uses stability, interaction, registry, pattern,
cluster, contribution, robustness, and configuration evidence to propose new
candidate refinements.

Expansion candidates proceed through:

1. candidate manifest/evaluation;
2. expansion walk-forward;
3. ranking and stability;
4. incremental comparison with base candidates;
5. incremental audit/ranking;
6. canonical and dominance classification;
7. survivor registry;
8. hierarchy and validated-registry overlap audits.

## Stage 10: Refinement Research

Expansion survivors feed:

- validated refinement registry;
- contribution and cluster summaries;
- refinement family hierarchy;
- family overlap and ranking;
- family temporal robustness and ranking;
- refinement property registry;
- property dominance;
- allowed expansion frontier;
- completeness and cluster-overlap audits.

## Stage 11: Canonical and Cluster Research

Refinement family, robustness, and dominance evidence is combined into a
canonical edge research summary. Representative candidates are selected for
families and joined to validated clusters in a canonical edge map.

The system then ranks cluster robustness, consolidates cluster properties,
attributes canonical properties, maps property dependencies, and emits a
ranked dependency audit.

## Stage 12: Baseline Freeze and Quality

Baseline scripts produce:

- selected-candidate stability;
- property survival;
- readiness-backed quality report;
- snapshot containing dataset, coverage, edge/property counts, status, and Git
  revision.

The current narrative baseline says Phase 1 edge discovery is complete.
Current later expansion artifacts do not replace that frozen statement unless
an explicit new baseline is accepted.

## Failure and Recovery Characteristics

- Missing source/cache/config artifacts fail explicitly.
- Checkpoint backup supports resumable downloads.
- Discovery streams summaries so partial work is visible.
- Results contain timestamped/pre-change archives, but no formal recovery
  procedure exists.
- Readiness checks validate config, candidates, caches, walk-forward support,
  statistical methods, property registry, stability, and execution setup.

## Operational Unknowns

No canonical command sequence, workflow scheduler, dependency lock, runtime
budget, or run manifest is documented. Treat filename dependencies in
[07_ARTIFACTS.md](07_ARTIFACTS.md) as the evidenced graph, not an automated
orchestration guarantee.
