# REPOSITORY DISCOVERY CHECKLIST

## Purpose and Completion Status

This document records the repository evidence collected before generation of
`PROJECT_MASTER_SPEC.md`. It describes the repository as inspected on
2026-07-26. It does not authorize implementation or modify any source, test,
configuration, data, or result artifact.

Completion status: COMPLETE, subject to the explicitly recorded unknowns.

---

## 1. Repository Overview

### Evidence

- `PROJECT_CONSTITUTION.md`
- `README.md`
- `CHANGELOG.md`
- `docs/data_contract.md`
- `docs/decisions/README.md`
- `src/`, `scripts/`, `tests/`, `configs/`, `data/`, and `results/`

### Findings

Market Discovery Engine is a Python quantitative-trading research platform.
Its constitutional purpose is to discover, validate, reduce, organize, and
rank empirical market properties and predictive edges. Its primary output is
validated research knowledge rather than orders, strategies, broker
connectivity, or portfolio operations.

The implemented scope includes market-data acquisition, parsing, validation,
feature construction, breakout-event generation, triple-barrier outcomes,
observation caching, combinatorial candidate discovery, leakage-aware
walk-forward evaluation, statistical testing, Benjamini-Hochberg
multiple-testing correction, stability and survival analysis, canonical
pattern selection, clustering, refinement analysis, research registries, and
artifact reporting.

The governing constraints are scientific integrity, mathematical correctness,
statistical validity, reproducibility, data integrity, architectural
consistency, and research continuity. The Constitution explicitly ranks those
above scalability, performance, and developer convenience.

### Confidence: High

### Unknowns

- Human and organizational ownership is **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Production deployment and service-level requirements are **UNKNOWN FROM
  REPOSITORY EVIDENCE**.
- External consumers of the research registries are **UNKNOWN FROM REPOSITORY
  EVIDENCE**.

---

## 2. Repository Structure

### Evidence

- Top-level directory listing
- Python import paths
- Script path constants
- `.gitignore`

### Findings

| Path | Actual purpose | Dependencies and consumers |
|---|---|---|
| `.codex/` | Repository task and discovery-control documents | Read by repository agents |
| `.git/` | Git history and repository state | Git tooling and snapshot script |
| `.pytest_cache/` | Generated pytest cache | pytest |
| `.venv/` | Local Python runtime and installed dependencies | Scripts and tests |
| `configs/` | YAML feature, research, and candidate-discovery configuration | Feature/research factories, readiness, discovery, registry, expansion |
| `data/` | Raw archives, downloaded files, extracted CSVs, checkpoints, backups, feature boundaries, observation caches | Datasource, feature, signal, observation, discovery, validation |
| `database/` | DuckDB database and SQL schema | Database repository, writer, coverage analysis |
| `docs/` | Data contract, ADR governance, research documentation | Contributors and future documentation |
| `results/` | Active research artifacts, stream intermediates, logs, backups, and historical archives | Research scripts and downstream analysis |
| `scripts/` | Executable data and research workflows | `src`, configs, data, database, results |
| `src/` | Application, mathematical, statistical, and research implementation | Imported by scripts and tests |
| `tests/` | Unit, contract, integration, boundary, and script tests | pytest, source modules, scripts |

No `AGENTS.md`, dependency manifest, packaging manifest, CI workflow, Makefile,
or task runner was found at repository root.

### Confidence: High

### Unknowns

- Directory-level maintainers are **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Whether `.venv` is the supported canonical environment is **UNKNOWN FROM
  REPOSITORY EVIDENCE**.

---

## 3. Source Architecture (`src`)

### Evidence

- 366 Python modules under `src/`
- 35 package directories including the `src` root
- Package imports, classes, protocols, ABCs, registries, factories, and tests

### Findings

#### Data and infrastructure packages

| Package | Responsibilities | Public-facing APIs | Principal dependencies |
|---|---|---|---|
| `src.database` | DuckDB inserts, queries, and dataset catalog updates | `MarketDataRepository`, `insert_price_bars`, catalog functions | DuckDB, pandas |
| `src.datasource` | HistData readers and monthly/yearly merging | `HistDataReader`, `HistDataMarketReader`, merger functions | pandas, filesystem |
| `src.datasource.download` | Download orchestration, resumability, checkpoint safety | download pipelines, checkpoint stores, result models | Provider and writer protocols |
| `src.datasource.mapping` | Provider payload-to-bar conversion | mapper base and TwelveData mapper | `MarketBar` |
| `src.datasource.providers` | Datasource contracts and value models | provider ABC, `HistoricalRequest`, `MarketBar` | ABCs, dataclasses |
| `src.datasource.twelve_data` | TwelveData HTTP transport, client, provider, adapter | client/provider/adapter constructors | HTTP transport, mapping |
| `src.datasource.validation` | Coverage, freshness, gap detection/classification | analyzers, calculators, coverage/freshness reports | DuckDB, pandas |
| `src.datasource.writers` | Storage writer interface and DuckDB implementation | writer ABC, `DuckDBWriter` | DuckDB |
| `src.importers` | TwelveData import orchestration | importer function | datasource/database |
| `src.models` | Candle and validation-report data structures | `Candle`, validation report classes | dataclasses |
| `src.market` | Market-session classification | session functions | timestamp data |
| `src.pipeline` | Canonicalization, dataframe validation, resampling, HistData loading/import | `validate_dataframe`, `resample_ohlc`, loaders | pandas, data models |

#### Feature and generic research packages

| Package | Responsibilities | Public-facing APIs | Principal dependencies |
|---|---|---|---|
| `src.features` | Feature definitions, dependency metadata, registries, pipelines, quantiles, boundaries | `Feature`, `FeaturePipeline`, `create_feature`, `list_features` | pandas, NumPy |
| `src.experiment` | Generic experiment execution | experiment runner | research hypotheses |
| `src.reporting` | Generic report models and builders | report builder/models | research results |
| `src.research` | Generic hypothesis, dataset, result, registry, pipeline, and runner abstractions | `ResearchHypothesis`, `ResearchDataset`, `ResearchPipeline`, `ResearchRunner` | pandas |
| `src.statistics` | General bootstrap, confidence, effect-size, and t-test functions | module functions | NumPy, pandas |

#### Active research subsystem packages

| Package | Responsibilities | Public-facing APIs | Principal dependencies |
|---|---|---|---|
| `src.research.signals` | Breakout signals, event/outcome models, triple barrier, observation building, enrichment | generator/outcome ABCs, `SignalPipeline`, `TripleBarrierOutcomeGenerator` | features, pandas |
| `src.research.signal_filters` | Configurable filters for session, calendar, regimes, breakout, and previous-day features | `SignalFilter`, registry, factory, builder | signal observations |
| `src.research.observations` | Observation schemas, caches, repositories, services, annual cache builder | `ObservationCacheRepository`, schema constants, cache builders | pandas, Parquet |
| `src.research.candidate` | Dimension providers, candidate construction, parsing, filtering, mask reuse, evaluation, ranking, focused and expansion workflows | `Candidate`, builders, sources, rankers, registries | observations, walk-forward |
| `src.research.walk_forward` | Incremental yearly evaluation and training-only quantile states | `IncrementalWalkForward`, `WalkForwardQuantileState`, `ArtifactQuantileState` | NumPy, pandas |
| `src.research.statistics` | One-sample edge test, effect size, bootstrap, power, FDR | statistical method classes | NumPy, pandas |
| `src.research.statistics.validation` | Per-candidate, cached, streaming, and batch validation orchestration | pipeline runners, validators, reports | candidate parser, observation repository |
| `src.research.robustness` | Candidate stability, property survival, edge-stability validation | validators and result/report classes | pandas |
| `src.research.scoring` | Edge evidence adaptation, scoring, classification, and selection | scorer, policy, selection-summary builder | validation and stability artifacts |
| `src.research.analysis` | Canonical patterns, dominance, clustering, dependencies, attribution, expansion and refinement analysis | analyzer/ranker/selector classes | pandas, registries |
| `src.research.reporting` | Domain artifact builders/exporters | baseline, contribution, stability, registry, interaction reports | analysis results |
| `src.research.market_properties` | Market-property models, loading, registry | registry loader/models | CSV, pandas |
| `src.research.artifacts` | Baseline snapshot and quantile-boundary storage | snapshot/boundary builders and stores | JSON, feature estimators |
| `src.research.readiness` | Config, cache, candidate, walk-forward, statistics, registry, and execution preflight checks | readiness checks, runner, report | most research subsystems |
| `src.research.quality` | Accepted-baseline quality gate | `BaselineQualityGate` | readiness and registries |
| `src.research.policy` | Partial-forward-year policy | `PARTIAL_FORWARD_YEARS` and helpers | None |
| `src.research.interaction` | Interaction summaries | interaction summary API | candidate results |

The public API is convention-based rather than formally versioned:
non-underscore classes/functions imported by scripts and tests, registries,
ABCs, protocols, and factory functions act as public interfaces.
Underscore-prefixed functions and implementation helpers act as internal APIs.

### Confidence: High

### Unknowns

- Which generic `src.research` and `src.statistics` APIs are legacy is
  **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Public API compatibility guarantees are **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Package ownership is **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 4. Testing Architecture

### Evidence

- `pytest.ini`
- 479 `test_*.py` files
- Approximately 1,568 test functions
- Test directories mirror datasource, feature, research, and script packages

### Findings

Tests cover mathematical formulas, feature metadata and dependencies, mapping
contracts, download checkpoint safety, resumption, gap validation, database
loading, signal/outcome construction, observation schemas and caching,
candidate uniqueness/filtering/ranking, mask optimization, leakage-safe
walk-forward transformation, statistical methods, cached-versus-streaming
equivalence, robustness, scoring boundaries, reporting, readiness, CLI wiring,
artifact isolation, and end-to-end download paths.

The suite uses `tmp_path` extensively for filesystem isolation,
`monkeypatch` for dependency replacement, `pytest.raises` for invalid
contracts, and parametrization for boundary cases. Tests frequently assert
input immutability, deterministic ordering, empty-frame schemas, explicit
missing-column errors, and equivalence between optimized and reference paths.

`pytest.ini` only sets `pythonpath = .`. No coverage threshold, CI workflow,
lint gate, type-check gate, or platform matrix was found.

### Confidence: High

### Unknowns

- Current test pass rate is **UNKNOWN FROM REPOSITORY EVIDENCE** because tests
  were not executed during discovery.
- Coverage percentage and mandatory CI gates are **UNKNOWN FROM REPOSITORY
  EVIDENCE**.

---

## 5. Script Inventory

### Evidence

- All 67 Python files under `scripts/`
- Imported source modules
- Path constants, main functions, CLI parsers, and test references

### Findings

#### Data acquisition, preparation, and diagnostics

| Script | Inputs | Outputs/artifacts | Dependencies and consumers |
|---|---|---|---|
| `scripts/download_market_data.py` | Provider, request, writer supplied to `run` | `DownloadResult` and writer side effects | Generic datasource provider/writer APIs; library caller |
| `scripts/download_xauusd_history.py` | TwelveData HTTP API, request parameters, checkpoint, DuckDB schema | `database/market.duckdb`, `data/checkpoints/xauusd_2026.checkpoint` | TwelveData client/provider/adapter, resumable pipeline, DuckDB writer |
| `scripts/merge_histdata_year.py` | Monthly HistData files | Annual merged CSV | `HistDataMonthlyMerger`; observation build |
| `scripts/build_feature_boundaries.py` | Annual HistData, `configs/features.yaml` | `data/cache/boundaries/*.json` | feature pipeline, streaming quantile estimator; artifact quantile state |
| `scripts/build_observation_cache.py` | `data/unzipped/xauusd_*/*.csv`, feature config | `data/cache/observations/observations_<year>.parquet` | discovery data loader, signal pipeline; all discovery/validation |
| `scripts/run_dataset_coverage_report.py` | `database/market.duckdb` | Console coverage report | `DatasetCoverageAnalyzer`; researcher |
| `scripts/benchmark_candidate_prefix_mask_state.py` | Synthetic observations/candidates | Console benchmark profiles | mask index/resolver/prefix state/profiler; performance work |
| `scripts/profile_candidate_mask_resolver_paths.py` | Profile records | Formatted profile text | Benchmark script |

#### Archived and exploratory research

| Script | Inputs | Outputs/artifacts | Dependencies and consumers |
|---|---|---|---|
| `scripts/archive/run_atr_regime_research.py` | Signal observations | Console/research result | `atr_regime_research`; current consumer unknown |
| `scripts/archive/run_breakout_research.py` | Configured CSV | Console/research result | `breakout_research`; current consumer unknown |
| `scripts/research_atr_regime_filter.py` | Observation CSV | Configured output CSV | pandas ATR extraction; current consumer unknown |
| `scripts/research_candidate_discovery.py` | Candidate config | Candidate listing/result | candidate package; current consumer unknown |
| `scripts/research_candidate_regime.py` | Observation CSV | Configured output CSV | pandas ATR extraction; current consumer unknown |
| `scripts/research_candidate_stability.py` | Observation CSV | Stability output CSV | pandas; current consumer unknown |
| `scripts/research_multi_year_walk_forward.py` | Annual CSVs and both feature/candidate configs | Multi-year walk-forward CSV | feature, signal, candidate, walk-forward modules |
| `scripts/research_session_filter.py` | Observation CSV | Session summary CSV | session-filter research |
| `scripts/research_session_weekday_filter.py` | Observation CSV | Session/weekday output CSV | pandas |
| `scripts/research_walk_forward.py` | Observation CSV | Walk-forward output CSV | pandas |
| `scripts/research_weekday_filter.py` | Observation CSV | Weekday output CSV | pandas |
| `scripts/run_triple_barrier_sweep.py` | Configured market CSV and parameter sweep | Sweep result and observation CSV | ATR, breakout, signal pipeline, triple barrier |

#### Baseline discovery, validation, and registry

| Script | Inputs | Outputs/artifacts | Dependencies and consumers |
|---|---|---|---|
| `scripts/run_candidate_discovery.py` | Candidate config, feature config, annual observation cache | `.candidate_discovery_summaries.csv`, walk-forward, timing, ranking, forward, feature summary/importance, interaction survival | candidate masks/ranking, signals, walk-forward; statistical validation and registry |
| `scripts/run_candidate_statistical_validation.py` | Ranking and annual observation cache | `validated_edge_report.csv` | streaming validation, effect/power/p-value, FDR; registry |
| `scripts/run_candidate_stability_report.py` | Candidate walk-forward CSV | `candidate_stability.csv` | stability analyzer; registry, contributions, expansion |
| `scripts/run_edge_stability_report.py` | Candidate walk-forward CSV | edge-stability report | edge-stability validator/report; readiness/quality |
| `scripts/run_three_way_interaction_summary.py` | Candidate stability | `candidate_three_way_interactions.csv` | three-way report; expansion/attribution |
| `scripts/run_feature_contribution_report.py` | Stability, survival, validated report | `feature_contribution_report.csv` | contribution report; canonical attribution/expansion |
| `scripts/run_validated_edge_registry.py` | Candidate config, ranking, validation, forward, stability, survival | edge registry, selection/failure summaries, pattern summary/ranking/dominance, canonical patterns, clusters, robustness ranking | selection, pattern and cluster analyzers; baseline and expansion |
| `scripts/run_baseline_candidate_stability.py` | Validated registry and observation cache | `baseline_candidate_stability.csv` | baseline stability report |
| `scripts/run_baseline_property_survival.py` | Property registry and expansion walk-forward | `baseline_property_survival_report.csv` | property-survival analyzer |
| `scripts/run_baseline_quality_check.py` | Edge/property registries, walk-forward, readiness | baseline quality Markdown | quality gate; researcher |
| `scripts/run_baseline_snapshot.py` | Registry counts and Git revision | `baseline_snapshot.json` | snapshot builder; frozen baseline record |

#### Interaction expansion

| Script | Inputs | Outputs/artifacts | Dependencies and consumers |
|---|---|---|---|
| `scripts/run_interaction_expansion.py` | Stability, three-way summary, registry, canonical patterns, clusters, contributions, robustness, candidate config | `expansion_candidate_proposals.csv`, `candidate_expansion.csv` | expansion selector/expander; expansion evaluation |
| `scripts/run_expansion_discovery.py` | Expansion list and observations | Expansion evaluation CSV | expansion evaluator |
| `scripts/run_candidate_expansion_walk_forward.py` | Expansion candidates and observation cache | `candidate_expansion_walk_forward.csv` | walk-forward adapter/frontier filter; expansion ranking and analysis |
| `scripts/run_candidate_expansion_ranking.py` | Expansion walk-forward | `candidate_expansion_ranking.csv` | candidate ranker |
| `scripts/run_candidate_expansion_stability_report.py` | Expansion walk-forward | `candidate_expansion_stability.csv` | standard stability script |
| `scripts/run_expansion_incremental_report.py` | Expansion candidates, folds, stability | `expansion_incremental_analysis.csv` | incremental analyzer |
| `scripts/run_expansion_incremental_audit.py` | Incremental analysis | `expansion_incremental_audit.csv` | incremental audit report |
| `scripts/run_expansion_incremental_ranking.py` | Incremental audit | `expansion_incremental_ranking.csv` | expansion ranker |
| `scripts/run_expansion_canonical_audit.py` | Incremental analysis | `expansion_canonical_audit.csv` | canonical audit analyzer |
| `scripts/run_expansion_dominance_report.py` | Incremental analysis | `expansion_dominance_report.csv` | dominance analyzer |
| `scripts/run_expansion_dominance_summary.py` | Dominance report | `expansion_dominance_summary.csv` | pandas aggregation; canonical summary |
| `scripts/run_expansion_survivor_registry.py` | Dominance report | `expansion_survivor_registry.csv` | pandas filtering; hierarchy/overlap |
| `scripts/run_expansion_hierarchy_audit.py` | Survivor and validated registries | `expansion_hierarchy_audit.csv` | pandas; refinement registry |
| `scripts/run_expansion_registry_overlap_audit.py` | Survivor and validated registries | `expansion_registry_overlap_audit.csv` | pandas; researcher |

#### Focused discovery and refinement

| Script | Inputs | Outputs/artifacts | Dependencies and consumers |
|---|---|---|---|
| `scripts/run_focused_candidate_discovery.py` | `focused_depth_4_candidate_manifest.csv`, standard cache/config | Isolated focused summaries, timing, ranking, forward, feature, survival artifacts | standard discovery engine |
| `scripts/run_validated_refinement_registry.py` | Expansion hierarchy audit | `validated_refinement_registry.csv` | pandas; refinement analyses |
| `scripts/run_refinement_contribution_analysis.py` | Validated refinements | `refinement_contribution_analysis.csv` | pandas aggregation |
| `scripts/run_refinement_cluster_analysis.py` | Validated refinements | Refinement cluster analysis output | pandas aggregation |
| `scripts/run_refinement_family_hierarchy.py` | Validated refinements | `refinement_family_hierarchy.csv` | hierarchy analyzer |
| `scripts/run_refinement_family_overlap_audit.py` | Family hierarchy | `refinement_family_overlap_audit.csv` | overlap analyzer |
| `scripts/run_refinement_family_ranking.py` | Family hierarchy | `refinement_family_ranking.csv` | family-ranking report |
| `scripts/run_refinement_family_robustness.py` | Hierarchy and expansion folds | `refinement_family_robustness.csv` | robustness analyzer |
| `scripts/run_refinement_family_robustness_ranking.py` | Family robustness | `refinement_family_robustness_ranking.csv` | robustness ranker |
| `scripts/run_refinement_property_registry.py` | Family robustness ranking | `refinement_property_registry.csv` | property-registry analyzer |
| `scripts/run_refinement_property_dominance_audit.py` | Refinement property registry | `refinement_property_dominance_audit.csv` | dominance audit |
| `scripts/run_refinement_expansion_frontier.py` | Property registry and dominance audit | `refinement_expansion_frontier.csv` | frontier analyzer |
| `scripts/run_refinement_frontier_completeness_audit.py` | Hierarchy and frontier | `refinement_frontier_completeness_audit.csv` | completeness audit |
| `scripts/run_refinement_edge_cluster_overlap_audit.py` | Refinements and validated clusters | `refinement_edge_cluster_overlap_audit.csv` | overlap analyzer |

#### Canonical and cluster research

| Script | Inputs | Outputs/artifacts | Dependencies and consumers |
|---|---|---|---|
| `scripts/run_canonical_edge_research_summary.py` | Hierarchy, family ranking, robustness, dominance | `canonical_edge_research_summary.csv` | pandas joins; representative registry/map |
| `scripts/run_canonical_edge_representative_registry.py` | Canonical research summary | `canonical_edge_representative_registry.csv` | representative analyzer |
| `scripts/run_canonical_edge_map_summary.py` | Canonical summary, refinement overlap, validated clusters, cluster audit | `canonical_edge_map_summary.csv` | edge-map analyzer; cluster/property analysis |
| `scripts/run_cluster_robustness_ranker.py` | Canonical edge map | `cluster_robustness_ranking.csv` | cluster ranker |
| `scripts/run_cluster_property_consolidation.py` | Canonical edge map | `cluster_property_consolidation.csv` | consolidation report |
| `scripts/run_canonical_property_attribution.py` | Feature, ablation, pair, and triple interaction evidence | `canonical_property_attribution.csv` | attribution analyzer |
| `scripts/run_canonical_property_dependency_map.py` | Attribution and interaction evidence | `canonical_property_dependency_map.csv` | dependency analyzer |
| `scripts/run_canonical_dependency_audit_report.py` | Dependency map and consolidated properties | `canonical_dependency_audit_report.csv` | dependency audit report |

### Confidence: High

### Unknowns

- The current authoritative status and consumers of archived/exploratory
  scripts are **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Scheduling and orchestration outside manual script execution are **UNKNOWN
  FROM REPOSITORY EVIDENCE**.

---

## 6. Configuration Inventory

### Evidence

- `configs/features.yaml`
- `configs/research.yaml`
- `configs/research/candidate_discovery.yaml`
- Corresponding YAML loaders and tests

### Findings

| Configuration | Contents | Readers | Writers/owner |
|---|---|---|---|
| `configs/features.yaml` | `returns`, `true_range`, `atr`, breakout strength/bucket, compression ratio, previous-day levels, Parkinson volatility | `FeaturePipeline.from_config`, discovery and boundary scripts | No code writer; human owner unknown |
| `configs/research.yaml` | `session_effect`, `weekday_effect`, `month_effect` | `ResearchPipeline.from_config` | No code writer; human owner unknown |
| `configs/research/candidate_discovery.yaml` | Single-dimension policy, max depth, nine dimension universes, and base `atr_regime=high` filter | candidate config loader, discovery, readiness, registry, interaction expansion | No code writer; human owner unknown |

Configuration is validated procedurally by Python loaders and readiness checks;
there is no JSON Schema, Pydantic schema, schema version, or migration system.
Major parameters such as triple-barrier values, batch size, scoring weights,
classification thresholds, paths, and required years remain in code.

### Confidence: High

### Unknowns

- Human owners and approval procedures are **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Whether configuration snapshots are retained per run is **UNKNOWN FROM
  REPOSITORY EVIDENCE**.

---

## 7. Data Architecture

### Evidence

- All 43 files under `data/`
- `docs/data_contract.md`
- `database/sql/schema.sql`
- Observation schema constants and Parquet metadata

### Findings

`data/raw/` contains the 2015 HistData ZIP. `data/downloads/histdata/`
contains the 2025 annual ZIP and six 2026 monthly ZIPs.
`data/unzipped/xauusd_2015` through `xauusd_2026` contain annual minute CSVs;
the 2026 directory also retains six monthly extracted CSVs.
`data/backups/histdata/` contains a timestamped corrupted 2025 backup.
`data/checkpoints/` contains the active 2026 checkpoint and backup.

`data/cache/boundaries/parkinson_volatility_20.json` records tertile
probabilities, fitted boundaries, and training years 2015-2024.
`data/cache/observations/` contains 12 annual Parquet files:

| Year | Rows | Observed timestamp range |
|---|---:|---|
| 2015 | 90,345 | 2015-01-01 18:14 to 2015-12-31 16:55 |
| 2016 | 88,461 | 2016-01-03 18:29 to 2016-12-30 16:48 |
| 2017 | 80,772 | 2017-01-02 18:17 to 2017-12-29 16:58 |
| 2018 | 88,755 | 2018-01-01 18:14 to 2018-12-31 16:55 |
| 2019 | 89,266 | 2019-01-01 18:18 to 2019-12-31 16:51 |
| 2020 | 90,839 | 2020-01-01 18:16 to 2020-12-31 16:55 |
| 2021 | 91,000 | 2021-01-03 18:17 to 2021-12-31 16:58 |
| 2022 | 90,546 | 2022-01-02 18:28 to 2022-12-30 16:48 |
| 2023 | 81,820 | 2023-01-02 18:19 to 2023-12-29 16:56 |
| 2024 | 94,168 | 2024-01-01 18:24 to 2024-12-31 16:53 |
| 2025 | 92,265 | 2025-01-01 18:15 to 2025-12-31 16:57 |
| 2026 | 44,245 | 2026-01-01 18:16 to 2026-06-26 16:57 |

Each observation partition has 47 columns covering signal identity, direction,
outcome, event/outcome metadata, breakout level, ATR, session, weekday,
regimes, price-location buckets, triple-barrier details, calendar values,
previous-day sweep/recovery distances, and rejection booleans.

`data/bronze`, `data/silver`, and `data/gold` exist but are empty.

The DuckDB price-bar contract contains symbol, timeframe, timestamp, OHLC,
optional volume, source, and ingestion time. At inspection time the database
contained 9,668 price bars but no `dataset` or `research_run` rows.

### Confidence: High

### Unknowns

- Data licensing, retention, encryption, and backup policy are **UNKNOWN FROM
  REPOSITORY EVIDENCE**.
- Cache invalidation and schema migration rules are **UNKNOWN FROM REPOSITORY
  EVIDENCE**.
- The intended bronze/silver/gold lifecycle is **UNKNOWN FROM REPOSITORY
  EVIDENCE**.

---

## 8. Results Architecture

### Evidence

- All 157 files under `results/`
- CSV headers and row counts
- Script path constants and filename references

### Findings

There are 123 active top-level files and 34 files in archives/backups.

#### Active discovery, validation, and baseline artifacts

- `.candidate_discovery_summaries.csv`: streamed fold intermediate, 31,998 rows.
- `candidate_discovery_walk_forward.csv`: fold results, 31,998 rows.
- `candidate_discovery_ranking.csv`: aggregate ranking, 2,909 rows.
- `candidate_discovery_forward_report.csv`: forward folds, 2,909 rows.
- `candidate_discovery_timing.csv`: timing output; current file has one row.
- `candidate_feature_summary.csv`: 31 feature/value rows.
- `candidate_feature_importance.csv`: nine feature rows.
- `interaction_survival_report.csv`: 2,909 candidate survival rows.
- `candidate_stability.csv`: 2,909 stability rows.
- `candidate_three_way_interactions.csv`: 458 interaction rows.
- `validated_edge_report.csv`: 2,909 statistically assessed candidates.
- `validated_edge_selection_report.csv`: 2,909 selection decisions.
- `validated_edge_selection_summary.csv`: four summary metrics.
- `validated_edge_failure_summary.csv`: 13 failed-rule rows.
- `validated_edge_registry.csv`: 248 selected edges.
- `validated_edge_registry.rebuilt.csv`: 1,573 rows from an unidentified rebuild.
- `validated_edge_pattern_summary.csv`: 410 patterns.
- `validated_edge_pattern_ranking.csv`: 410 ranked patterns.
- `validated_edge_pattern_dominance.csv`: 653 parent-child comparisons.
- `validated_edge_canonical_patterns.csv`: 70 canonical patterns.
- `validated_edge_clusters.csv`: 70 pattern/cluster rows.
- `validated_edge_robustness_ranking.csv`: 248 ranked edges.
- `validated_edge_feature_contribution.csv`,
  `validated_edge_interaction_contribution.csv`,
  `validated_edge_triple_interaction_contribution.csv`, and
  `validated_edge_feature_frequency.csv`: contribution/frequency evidence.
- `validated_market_properties_registry.csv`: five market properties.
- `baseline_candidate_stability.csv`: 34 baseline candidates.
- `baseline_property_survival_report.csv`: four rows.
- `baseline_snapshot.json`: dataset, coverage, counts, status, Git revision.
- `baseline_edge_discovery_report.md`: narrative frozen-baseline report.
- `final_validated_edge_report.csv`, `core_statistical_edges.csv`, and
  `validated_property_combinations.csv`: additional synthesized research.

#### Active focused-search artifacts

- `.focused_candidate_discovery_summaries.csv`
- `focused_candidate_discovery_walk_forward.csv`
- `focused_candidate_discovery_ranking.csv`
- `focused_candidate_discovery_forward_report.csv`
- `focused_candidate_discovery_timing.csv`
- `focused_candidate_feature_summary.csv`
- `focused_candidate_feature_importance.csv`
- `focused_interaction_survival_report.csv`
- `focused_depth_4_candidate_manifest.csv`
- `focused_depth_4_search_space_size.csv`
- `focused_combination_validation_audit.csv`
- `focused_pair_depth_coverage_audit.csv`
- `focused_pair_expansion_gap_summary.csv`
- `focused_pair_third_property_coverage.csv`
- `focused_search_expansion_matrix.csv`
- `focused_seed_combination_ranking.csv`
- `qualified_focused_pair_zones.csv`

#### Active expansion artifacts

- `expansion_candidate_proposals.csv`
- `candidate_expansion.csv`
- `candidate_expansion_walk_forward.csv`
- `candidate_expansion_ranking.csv`
- `candidate_expansion_stability.csv`
- `candidate_expansion_validated_edge_report.csv`
- `expansion_incremental_analysis.csv`
- `expansion_incremental_audit.csv`
- `expansion_incremental_ranking.csv`
- `expansion_canonical_audit.csv`
- `expansion_dominance_report.csv`
- `expansion_dominance_summary.csv`
- `expansion_survivor_registry.csv`
- `expansion_hierarchy_audit.csv`
- `expansion_registry_overlap_audit.csv`

#### Active refinement, canonical, and cluster artifacts

- `validated_refinement_registry.csv`
- `refinement_contribution_analysis.csv`
- `refinement_edge_cluster_overlap_audit.csv`
- `refinement_expansion_frontier.csv`
- `refinement_family_hierarchy.csv`
- `refinement_family_overlap_audit.csv`
- `refinement_family_ranking.csv`
- `refinement_family_robustness.csv`
- `refinement_family_robustness_ranking.csv`
- `refinement_frontier_completeness_audit.csv`
- `refinement_property_dominance_audit.csv`
- `refinement_property_registry.csv`
- `canonical_edge_research_summary.csv`
- `canonical_edge_representative_registry.csv`
- `canonical_edge_map_summary.csv`
- `cluster_robustness_ranking.csv`
- `cluster_property_consolidation.csv`
- `canonical_property_attribution.csv`
- `canonical_property_dependency_map.csv`
- `canonical_dependency_audit_report.csv`
- `edge_cluster_research_audit.csv`
- `edge_family_report.csv`
- `edge_attribution_analysis.csv`
- `dimension_research_summary.csv`
- `property_research_summary.csv`

#### Active additional audits and research analyses

- `canonical_motif_exact_vs_family_audit.csv`
- `canonical_motif_exact_vs_family_yearly.csv`
- `canonical_motif_yearly_detail.csv`
- `canonical_motif_yearly_stability.csv`
- `canonical_policy_read_only_audit.csv`
- `core_edge_ablation_coverage_audit.csv`
- `core_edge_ablation_pair_analysis.csv`
- `core_edge_ablation_summary.csv`
- `core_edge_ablation_yearly_analysis.csv`
- `core_edge_feature_frequency.csv`
- `core_edge_stability_summary.csv`
- `core_edge_synergy_context_analysis.csv`
- `core_edge_synergy_coverage_audit.csv`
- `core_edge_synergy_degeneracy_audit.csv`
- `core_edge_synergy_summary.csv`
- `core_edge_synergy_yearly_analysis.csv`
- `core_edge_yearly_stability.csv`
- `pdh_pdl_logical_implication_audit.csv`
- `property_search_space_gap_report.csv`
- `search_expansion_seed_properties.csv`
- `search_expansion_unique_coverage.csv`
- `search_expansion_zones.csv`
- `targeted_search_expansion_candidates.csv`

#### Logs and historical copies

Active logs are
`candidate_discovery_production_restore.log`,
`candidate_discovery_run.log`,
`candidate_discovery_run_after_hour_bucket.log`,
`candidate_expansion_walk_forward.log`,
`candidate_statistical_validation_after_hour_bucket.log`,
`run_candidate_discovery_28319c7.log`,
`run_validated_edge_registry_f693952.log`, and
`validated_edge_registry_after_hour_bucket.log`. Three of these are empty.

Historical directories are `archive_before_parkinson/`,
`archive_before_production_restore_20260720T184601Z/`,
`archive_partial_run/`, `archive_pre_readiness/`,
`pre_f693952_backup/`, and `pre_registry_f693952_backup/`. They contain
prior discovery, ranking, timing, forward, feature, survival, expansion,
stability, registry, and log artifacts.

Current scripts identify producers and consumers for the main discovery,
validation, registry, expansion, refinement, canonical, and cluster chains.
Several additional audit files have no filename reference in current scripts;
their producer is not recoverable from current repository code. Formal
lifetime and authority metadata is absent. Only the baseline snapshot embeds a
Git revision.

### Confidence: High

### Unknowns

- Producers for unreferenced core-edge, motif, focused-gap, and search-planning
  artifacts are **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Formal retention and authoritative-artifact rules are **UNKNOWN FROM
  REPOSITORY EVIDENCE**.
- Reproducibility metadata for most CSVs is **UNKNOWN FROM REPOSITORY
  EVIDENCE**.

---

## 9. Feature Architecture

### Evidence

- `src/features/*.py`
- `src/features/base.py`, `registry.py`, `catalog.py`, and `pipeline.py`
- `configs/features.yaml`
- Feature tests

### Findings

Atomic price/candle features include returns, price change, candle range,
body size/ratio, upper/lower wick and ratios, close position, true range, rate
of change, and binary features.

Rolling and mathematical features include ATR, EMA distance, rolling mean,
rolling mean distance/velocity/curvature/z-score, rolling standard deviation,
linear/rolling regression slope, regression distance/curvature, residual
volatility, rolling R-squared, trend efficiency, directional persistence, and
ATR-normalized variants.

Market-structure and volatility features include breakout distance and
strength, quantile buckets, Parkinson volatility, volatility ratio, range
compression ratio, previous-day high/low levels, distances, sweeps,
recoveries, and rejections.

Calendar/context features include hour of day, hour bucket, day of month, week
of month, month, and market session.

`Feature.inputs` declares dependencies. `FeaturePipeline` copies the input,
checks each required column, and applies features sequentially. Composite
features depend on columns created by earlier stages. Registries/factories are
the construction boundary. Streaming and fixed boundary estimators separate
fitted quantile state from transformations.

### Confidence: High

### Unknowns

- A formal feature DAG and consolidated mathematical definition document are
  **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Stable units and null-handling contracts for every feature are **UNKNOWN FROM
  REPOSITORY EVIDENCE**.

---

## 10. Observation Pipeline

### Evidence

- `scripts/build_observation_cache.py`
- `scripts/run_candidate_discovery.py`
- `src/research/signals/*`
- `src/research/observations/*`
- Observation tests and Parquet schemas

### Findings

1. Annual semicolon-delimited XAUUSD M1 CSV is parsed into timestamp and OHLCV.
2. Timestamp becomes the dataframe index.
3. `FeaturePipeline.from_config` calculates configured features.
4. ATR is exposed through the `atr` observation column.
5. Session and weekday context are derived.
6. `BreakoutSignalGenerator` emits events.
7. `TripleBarrierOutcomeGenerator` uses TP=1 ATR, SL=1 ATR,
   maximum holding=10 bars, and trade direction=-1 in the primary pipeline.
8. `SignalObservationBuilder` joins events and outcomes.
9. An optional configured signal filter is applied.
10. `EnrichedSignalPipeline` adds candidate dimensions and flattened outcome
    metadata.
11. `YearlyObservationCacheBuilder` writes one Parquet artifact per year.

Outputs are 47-column yearly observation frames. Failure modes include absent
annual files, malformed CSVs, missing feature dependencies, invalid signal
metadata, non-computable quantile buckets, missing cache files, and Parquet
I/O/schema failures.

### Confidence: High

### Unknowns

- Observation schema versioning and cache invalidation policy are **UNKNOWN
  FROM REPOSITORY EVIDENCE**.
- The scientific rationale for the selected breakout/triple-barrier parameters
  is **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 11. Candidate Discovery Pipeline

### Evidence

- `configs/research/candidate_discovery.yaml`
- `src/research/candidate/*`
- `scripts/run_candidate_discovery.py`
- Discovery tests and artifacts

### Findings

1. `CandidateDiscoveryConfigLoader` loads dimension values, maximum depth,
   single-dimension policy, and signal filters.
2. `signal_filters_to_base_filters` converts `atr_regime=high` into a mandatory
   base predicate.
3. Configured dimensions are registered: session, weekday, ATR regime, range
   compression, Parkinson volatility, breakout strength, PDH distance, PDL
   distance, and hour bucket.
4. `CandidateBuilder` and `CandidateGenerator` enumerate unique compatible
   predicate combinations. Configured non-base depth is capped at three and
   single dimensions are excluded.
5. Candidate names use deterministic `dimension=value` tokens separated by
   `__`.
6. Static predicates are separated from walk-forward regime predicates.
7. Annual observations are loaded in year order.
8. Incremental walk-forward transformations derive current regime labels from
   earlier training years.
9. `CandidateMaskIndex`, `CandidateMaskResolver`, and
   `CandidatePrefixMaskState` reuse masks to reduce repeated filtering work.
10. Each candidate receives yearly out-of-sample summaries.
11. Batch size is five candidates; summaries and timings are streamed to disk.
12. `CandidateRanker` aggregates folds and applies minimum-trade policy.
13. Forward, feature summary, feature importance, and survival artifacts are
    generated from the same run.

### Confidence: High

### Unknowns

- The scientific rationale for the current dimension universe is **UNKNOWN
  FROM REPOSITORY EVIDENCE**.
- The intended distinction between configured `mid` and implemented regime
  labels is unresolved.

---

## 12. Interaction Discovery Pipeline

### Evidence

- `src/research/interaction/summary.py`
- Candidate interaction survival modules
- `src/research/reporting/interaction_expander.py`
- `src/research/analysis/expansion_candidate_selector.py`
- `scripts/run_three_way_interaction_summary.py`
- `scripts/run_interaction_expansion.py`

### Findings

1. Candidate stability rows are parsed into predicate sets and interaction
   depths.
2. Three-way candidates are connected to their pairwise parent candidates.
3. Interaction survival aggregates years, rows, mean outcome, dispersion,
   profit factor, and robustness.
4. Existing validated edges, canonical patterns, clusters, feature
   contributions, and robustness rankings supply seed evidence.
5. `ExpansionCandidateSelector` prioritizes clusters/patterns and recommends
   additional dimensions and values.
6. `InteractionExpander` constructs candidates from the configured dimension
   universe, preserving base filters and excluding invalid/duplicate
   combinations.
7. Proposals and candidate manifests are written for focused or expansion
   walk-forward evaluation.

### Confidence: High

### Unknowns

- The historical producer of several focused-search planning artifacts is
  **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Selection-threshold justification is **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 13. Walk-Forward Validation Pipeline

### Evidence

- `src/research/walk_forward/incremental.py`
- Quantile-state modules and tests
- Candidate discovery scripts and fold artifacts

### Findings

1. Annual observation partitions are processed chronologically.
2. The first non-empty year initializes training state and produces no test
   result.
3. ATR, compression, and Parkinson values from completed training years are
   retained.
4. Training-only quantile boundaries are fitted before transforming the
   current test year.
5. The current year is assigned regime labels using those prior boundaries.
6. Candidate filters are applied to the transformed test frame.
7. Count, mean/median R, win rate, gross profit/loss, and profit factor are
   summarized.
8. Training start/end, test year, and boundary metadata are recorded.
9. Only after evaluation is the current year added to training state.
10. The process repeats; `src/research/policy/forward_years.py` marks 2026 as a
    partial forward year.

This ordering prevents current/future test data from fitting its own regime
thresholds.

### Confidence: High

### Unknowns

- Formal missing-year behavior and minimum training-history policy are
  **UNKNOWN FROM REPOSITORY EVIDENCE** beyond current implementation.

---

## 14. Statistical Validation Pipeline

### Evidence

- `scripts/run_candidate_statistical_validation.py`
- `src/research/statistics/*`
- `src/research/statistics/validation/*`
- Statistical tests and `validated_edge_report.csv`

### Findings

1. Candidate ranking supplies deterministic candidate names.
2. `CandidateParser` reconstructs predicate mappings.
3. `ObservationCacheRepository` loads only required validation columns.
4. `IncrementalWalkForward.transform_and_update_year` recreates leakage-safe
   regime state.
5. The first year is skipped; later filtered outcomes enter
   `StreamingStatistics`.
6. Candidates with fewer than two outcomes or invalid statistics are omitted.
7. Sample size, mean return, one-sample effect size, statistical power, and
   one-sample p-value are calculated.
8. `BatchFDRValidator` applies Benjamini-Hochberg correction over the candidate
   batch and adds rank, threshold, adjusted p-value, and significance.
9. `ValidatedEdgeReportBuilder` joins statistical evidence to the ranking.
10. The validated report becomes registry-selection input.

Alternative per-candidate and prebuilt outcome-cache runners exist and are
tested against streaming behavior.

### Confidence: High

### Unknowns

- The formal null hypothesis, alpha rationale, distributional assumptions, and
  power target are **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 15. Canonical Pattern Pipeline

### Evidence

- Canonical/pattern modules in `src/research/analysis`
- `scripts/run_validated_edge_registry.py`
- Pattern summary, ranking, dominance, and canonical artifacts

### Findings

1. Selected and rejected candidate predicates are normalized into pattern
   identities.
2. Pattern summary aggregates validated support, total candidate support,
   confidence, lift, performance, stability, and effect measures.
3. Pattern ranker adds posterior confidence, posterior lift, support
   reliability, and a composite pattern score.
4. Dominance analyzer compares parent and child patterns and measures
   incremental confidence, lift, and score.
5. Canonical selector removes redundant/dominated descendants and records
   parent, added dimensions, selection reason, support, and evidence.
6. Canonical patterns become inputs to cluster construction and expansion
   selection.

### Confidence: High

### Unknowns

- Formal derivation and calibration of posterior/support thresholds are
  **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 16. Cluster Analysis Pipeline

### Evidence

- `edge_cluster_builder.py`
- Cluster and overlap analyzers
- Cluster scripts and artifacts

### Findings

1. Canonical patterns are represented as normalized predicate sets.
2. Similarity to a representative is calculated and recorded in
   `validated_edge_clusters.csv`.
3. Related patterns receive a cluster ID and representative.
4. Refinement representatives are compared with validated clusters using
   Jaccard similarity.
5. Canonical edge map joins family evidence to cluster evidence.
6. Cluster robustness ranking combines temporal, evidence, support,
   independence, and effect scores.
7. Cluster property consolidation groups cluster/family evidence by property
   and value.
8. Consolidated properties feed dependency auditing.

### Confidence: High

### Unknowns

- The methodological justification for cluster similarity thresholds is
  **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 17. Registry Pipeline

### Evidence

- `validated_edge_registry_builder.py`
- Scoring/selection modules
- Registry scripts and output schemas

### Findings

1. Ranking, statistical validation, forward folds, stability, and survival are
   joined by candidate identity.
2. The selection policy applies historical, forward, statistical, stability,
   and survival rules.
3. Every evaluated candidate is recorded in the selection report with failed
   rules.
4. Accepted candidates receive stable-looking `EDGE_####` identifiers in the
   validated edge registry.
5. Failure and selection summaries are emitted.
6. Registry rows feed pattern, cluster, robustness, expansion, baseline
   stability, baseline quality, and snapshot workflows.
7. Independently curated market-property rows use `PROPERTY_###` identifiers.
8. Expansion survivors are classified by dominance, hierarchy, and overlap,
   then written to validated refinement and canonical representative
   registries.

### Confidence: High

### Unknowns

- Registry versioning, ID allocation guarantees, immutability, and
  supersession policy are **UNKNOWN FROM REPOSITORY EVIDENCE**.
- The reason the active, rebuilt, and frozen-baseline registries have
  different counts is not documented as a single lifecycle.

---

## 18. Artifact Dependency Graph

### Evidence

- Script input/output constants
- Artifact filename-reference scan
- CSV schemas

### Findings

```text
HistData ZIP/monthly files
  -> annual XAUUSD M1 CSV
  -> configured feature frame
  -> breakout events + triple-barrier outcomes
  -> annual observation Parquet cache
  -> candidate fold summary stream
  -> candidate walk-forward CSV
  -> ranking + forward + feature + survival reports
  -> statistical validation + FDR report
  -> candidate stability + interaction reports
  -> selection report/failure summary
  -> validated edge registry
  -> pattern summary/ranking/dominance
  -> canonical patterns
  -> validated clusters + robustness ranking
  -> interaction expansion proposals
  -> expansion candidate manifest
  -> expansion walk-forward/ranking/stability
  -> incremental/canonical/dominance audits
  -> expansion survivor registry
  -> hierarchy/overlap audits
  -> validated refinement registry
  -> refinement families/robustness/properties/frontier
  -> canonical representative registry
  -> canonical edge map
  -> cluster robustness/property consolidation
  -> property attribution/dependency audit
  -> baseline quality and snapshot
```

The `.candidate_discovery_summaries.csv` files are intermediate streamed
artifacts. Rankings consume folds; statistical validation consumes rankings
and observation caches; registry generation consumes ranking, validation,
forward, stability, and survival artifacts. Expansion/refinement/canonical
pipelines consume the preceding registries and audits.

### Confidence: High

### Unknowns

- Dependencies for result files with no current script reference are **UNKNOWN
  FROM REPOSITORY EVIDENCE**.
- There is no machine-readable artifact manifest or DAG.

---

## 19. Data Flow

### Evidence

- Datasource, feature, signal, observation, candidate, validation, and analysis
  implementations

### Findings

External provider data is downloaded or imported as compressed or
semicolon-delimited minute bars. Readers map it to canonical OHLCV frames.
Validators enforce price consistency and gap/coverage checks. Mathematical
features transform bars into measurable state variables. Breakout generators
identify events; triple-barrier evaluation supplies outcomes. Event,
outcome, feature, regime, price-location, and calendar fields become yearly
observation caches.

Candidate predicates select observation subsets. Prior-year state supplies
walk-forward quantile boundaries. Per-year out-of-sample results become
rankings. Raw filtered outcomes become p-values, effect sizes, power, and FDR
results. Fold history becomes stability and survival evidence. Selection
turns this evidence into validated-edge records. Pattern, cluster,
attribution, and refinement layers reduce redundant candidate identities into
organized research knowledge for downstream consumers.

### Confidence: High

### Unknowns

- Actual downstream strategy or machine-learning data flow is **UNKNOWN FROM
  REPOSITORY EVIDENCE**.

---

## 20. Layer Dependency Graph

### Evidence

- Source imports and script imports

### Findings

```text
models
  <- datasource provider/mapping contracts
  <- datasource clients/download/writers
  <- database and ingestion pipeline

market bars
  -> features
  -> signals and signal filters
  -> observations and caches
  -> candidate generation/filtering
  -> walk-forward state
  -> statistical validation
  -> robustness and scoring
  -> reporting and analysis
  -> registries and durable artifacts

configs -> factories, readiness checks, and scripts
scripts -> source packages + filesystem artifacts
tests -> source packages + scripts
```

Research analysis consumes upstream evidence; strategy/execution code does not
appear in the repository. Scripts are composition roots and legitimately
depend on multiple source layers.

### Confidence: High

### Unknowns

- Automated dependency-boundary enforcement is **UNKNOWN FROM REPOSITORY
  EVIDENCE**.

---

## 21. Mathematical Components

### Evidence

- Feature modules
- Signal/outcome modules
- Mathematical tests

### Findings

Implemented mathematical components include arithmetic/simple and log-style
returns, price change, candle range/body/wicks and ratios, close position,
true range, ATR, rolling means and exponential means, distances from means,
rolling standard deviation, rate of change, regression slope/distance/
curvature/residual volatility/R-squared, rolling z-score, directional
persistence, trend efficiency, Parkinson high-low volatility, volatility
ratios, range compression, breakout distance/strength, previous-day high/low
levels and normalized distance, sweep/recovery distances, rejection
indicators, ATR-normalized variants, quantile boundaries/buckets, and temporal
calendar/session transforms.

Triple-barrier outcomes compare price paths with ATR-scaled take-profit and
stop-loss boundaries subject to maximum holding and trade direction.
Walk-forward quantile state estimates tertile boundaries from earlier
observations only.

### Confidence: High

### Unknowns

- Consolidated equations, units, numerical-tolerance policy, and formal
  references are **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 22. Statistical Components

### Evidence

- `src/statistics/*`
- `src/research/statistics/*`
- Robustness, scoring, and pattern-analysis modules
- Statistical tests

### Findings

The repository implements bootstrap confidence intervals, one-sample
hypothesis testing, p-values, standardized one-sample effect size,
statistical power, Benjamini-Hochberg false-discovery-rate correction,
streaming sample moments, win rate, gross profit/loss, profit factor,
positive-year/fold ratios, dispersion, worst-fold outcomes, survival rate,
stability and robustness scores, weighted edge scoring, pattern confidence,
lift, posterior confidence/lift, support reliability, and temporal cluster
scores.

The active batch validation exports sample size, mean return, effect size,
power, raw p-value, FDR rank/threshold, adjusted p-value, and significance.
The result/report classes validate columns and invalid numeric inputs.

### Confidence: High

### Unknowns

- Distribution assumptions, alpha/power rationale, bootstrap seed policy, and
  composite-score calibration are **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 23. Repository Invariants

### Evidence

- Constitution
- Data contract
- Validation code and tests
- Readiness and quality gates

### Findings

- Research evidence remains upstream of strategy decisions.
- An edge is not itself a signal, strategy, order, position rule, or execution
  instruction.
- Statistical significance alone is insufficient for edge status.
- Negative and falsified results remain valid research outputs.
- Feature and research claims must be measurable and evidence based.
- Future test data must not fit current walk-forward regime boundaries.
- Multiple-testing risk must be corrected for batch candidate validation.
- Same code, data, configuration, and controlled environment should reproduce
  the same result.
- Price bars require valid OHLC relationships and unique
  symbol/timeframe/timestamp identity.
- Every price bar retains its source.
- Feature dependencies must exist before transformation.
- Candidate identities and rankings must be deterministic.
- Input dataframes should not be mutated by validators and transformations
  where tests establish copy semantics.
- Research workflows must isolate their artifacts.
- Architectural and durable methodological changes require ADRs.
- Scientific integrity outranks performance and convenience.

### Confidence: High

### Unknowns

- Which invariants are enforced outside tests/readiness checks is **UNKNOWN
  FROM REPOSITORY EVIDENCE**.

---

## 24. Performance Constraints

### Evidence

- Constitution resource-aware computing section
- Annual Parquet partitions
- Streaming validation
- Candidate mask cache/prefix state
- Benchmark/profile scripts
- Batch and timing code

### Findings

The active workload combines approximately 1.02 million observation rows with
thousands of candidate filters. The implementation limits materialization and
repeated work through annual partitions, selected-column Parquet loading,
incremental walk-forward state, streaming statistics, cached outcome paths,
candidate mask indexes, prefix-mask reuse, five-candidate batches,
append-only summary intermediates, explicit object deletion/garbage
collection, profiling, and per-candidate timing.

The Constitution requires correctness and reproducibility before measurement
and optimization and prohibits permanent coupling to one hardware profile.

### Confidence: High

### Unknowns

- Maximum memory, expected runtime, concurrency, throughput, and performance
  acceptance thresholds are **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 25. EC2 Constraints

### Evidence

- Repository-wide search for `EC2`, `ec2`, machine, memory, runtime, cache, and
  performance references
- Constitution resource-aware computing section

### Findings

No EC2 configuration, instance type, AMI, storage layout, memory limit,
bootstrap script, autoscaling policy, or cloud deployment artifact exists in
the inspected repository. The only applicable architectural rule is that the
repository must not become permanently coupled to a specific cloud provider,
machine, operating system, or hardware profile.

### Confidence: High

### Unknowns

- Current EC2 limitations are **UNKNOWN FROM REPOSITORY EVIDENCE**.
- Instance sizing, cost constraints, EBS policy, and deployment implications
  are **UNKNOWN FROM REPOSITORY EVIDENCE**.

---

## 26. Extension Points

### Evidence

- ABCs, protocols, registries, factories, builders, and config loaders

### Findings

Supported extension mechanisms include datasource provider and writer
interfaces; HTTP transport and provider adapters; bar mappers; feature ABC,
registry, and YAML selection; generic research-hypothesis registry; signal
generator and forward-outcome interfaces; signal-filter registry/factory;
candidate dimension providers and provider registry; candidate sources,
builders, evaluators, rankers, and filters; observation repository/cache
interfaces; walk-forward quantile-state implementations; pluggable statistical
method pipelines and cached/streaming validation runners; robustness
validators; edge scoring/selection policies; analysis and reporting builders;
and composable readiness checks.

New research dimensions can be added through a dimension provider and filter
implementation, then registered/configured without rewriting candidate
generation. New features can be registered and ordered in the feature YAML.

### Confidence: High

### Unknowns

- Third-party compatibility/versioning guarantees are **UNKNOWN FROM
  REPOSITORY EVIDENCE**.

---

## 27. Technical Debt

### Evidence

- Documentation/code comparison
- Repository manifests
- Database state
- Result inventory
- Label and source values

### Findings

- `README.md` and `CHANGELOG.md` describe an early scaffold and omit most
  implemented research systems.
- No `pyproject.toml`, requirements file, lockfile, or environment definition
  was found.
- No accepted ADR exists despite durable architectural and methodological
  choices.
- `docs/research/baseline_market_property_freeze.md` is empty.
- Important scientific/operational values remain hard-coded in scripts and
  classes.
- Generic and domain-specific research/statistics abstractions overlap without
  documented current/legacy status.
- Most result artifacts lack code/config/data hashes, run IDs, and schema
  versions.
- Active outputs, intermediates, logs, backups, and archives share `results/`
  without a manifest.
- DuckDB has price bars but an empty dataset catalog.
- Stored source values include both `twelvedata` and `twelve_data`.
- ATR regime vocabulary includes `mid`, `medium`, and `mid_atr`.
- Several active artifacts have no producer in current scripts.
- Bronze/silver/gold directories are empty.
- Three log artifacts are empty.

### Confidence: High

### Unknowns

- Accepted debt, remediation priorities, and planned migrations are **UNKNOWN
  FROM REPOSITORY EVIDENCE**.

---

## 28. Missing Documentation

### Evidence

- Existing documentation consists of the Constitution, README, changelog, data
  contract, ADR policy, and an empty baseline-freeze document

### Findings

Missing repository documentation includes current architecture and dependency
rules; installation and pinned dependencies; source package/public API
reference; end-to-end runbook; workflow ordering; observation schema;
candidate identity schema; every result artifact contract; artifact authority,
retention, and versioning; feature equations and units; statistical
assumptions and threshold rationale; walk-forward policy; scoring/selection
policy rationale; cache invalidation and migrations; data licensing and
provenance; database-versus-Parquet roles; CI/release process; human ownership;
EC2/runtime constraints; accepted ADRs; and a completed baseline-freeze
document.

### Confidence: High

### Unknowns

- Documentation that may exist outside the repository is **UNKNOWN FROM
  REPOSITORY EVIDENCE**.

---

## 29. Repository Inconsistencies

### Evidence

- README, baseline reports, current artifacts, config, source, tests, and
  DuckDB contents

### Findings

- README lists the validator, resampler, loader, feature store, and research
  engine as future work even though they are implemented.
- The frozen baseline reports 34 validated candidates; the active registry has
  248; `validated_edge_registry.rebuilt.csv` has 1,573. These can represent
  different phases, but the lifecycle is not documented.
- Baseline report evidence labels differ from the active market-property
  registry for some properties.
- Candidate config uses `mid`; exploratory loading produces `medium`; internal
  walk-forward labels use `mid_atr`.
- DuckDB contains both `twelvedata` and `twelve_data`.
- DuckDB `price_bar` has 9,668 rows while `dataset` is empty, despite insertion
  code intending to update both.
- The data contract requires UTC timestamps, while the inspected annual CSV
  loader initially creates timezone-naive pandas timestamps.
- Numerous result artifacts are not referenced by current scripts.
- The documented workflow omits walk-forward quantile state, FDR, survival,
  canonicalization, clusters, expansion, and refinement.

### Confidence: High

### Unknowns

- Which inconsistencies are deliberate historical transitions are **UNKNOWN
  FROM REPOSITORY EVIDENCE**.
- Whether timestamp normalization happens before source CSVs reach production
  research is not documented.

---

## 30. Open Questions

### Evidence

- Unresolved items from all preceding sections

### Findings

The repository does not answer the following:

1. Who owns each package, workflow, and registry?
2. Which result files are authoritative rather than intermediate or historical?
3. What exact commands and environment reproduce the accepted baseline?
4. Which dependency versions produced current artifacts?
5. What formal assumptions justify the statistical methods and thresholds?
6. How are registries versioned, superseded, and consumed?
7. How are observation and artifact schemas migrated?
8. Which generic APIs are retained versus legacy?
9. What generated the unreferenced audit and planning artifacts?
10. What is the intended division between DuckDB and HistData/Parquet?
11. Where and how are timestamps guaranteed to become UTC?
12. What EC2 or other runtime limits apply?
13. What CI, coverage, lint, type, and release gates are mandatory?
14. Which strategy or ML systems consume validated evidence?

Every answer above is **UNKNOWN FROM REPOSITORY EVIDENCE**.

### Confidence: High

### Unknowns

All fourteen questions remain open pending evidence outside the inspected
repository or future architectural decisions.

---

# Final Summary

## Evidence

The inspection covered repository structure, all governing and existing
documentation, every source package, the complete script/configuration/data/
results inventories, representative and orchestration source modules, test
organization, Parquet schemas and row ranges, DuckDB tables and counts, result
headers and row counts, and script-level artifact references.

## Findings

- Task/control files inspected: `.codex/TASK.md` and this checklist.
- Governing/existing documentation inspected:
  `PROJECT_CONSTITUTION.md`, `README.md`, `CHANGELOG.md`,
  `docs/data_contract.md`, `docs/decisions/README.md`, and
  `docs/research/baseline_market_property_freeze.md`.
- Source package directories: 35 including `src`.
- Source Python modules: 366.
- Scripts: 67 including two archived entry points.
- Test files: 479.
- Test functions found by definition scan: approximately 1,568.
- Configuration files: 3.
- Result artifacts: 157 total; 123 active top-level and 34 archived/backup.
- Data files: 43.
- Annual observation-cache partitions: 12.
- Overall repository-understanding confidence: High for architecture,
  implemented pipelines, current schemas, and code-visible artifact
  dependencies; Medium for artifact lifecycle; Low for external operations,
  ownership, and unreferenced historical producers.

## Confidence: High

## Unknowns

Remaining uncertainties are human ownership, authoritative artifact policy,
external consumers, pinned reproducibility environment, runtime/EC2
constraints, formal methodological rationale, and producers of artifacts that
are not referenced by current repository scripts.

This checklist is complete. `PROJECT_MASTER_SPEC.md` has not been generated.
