# Testing and Quality Expectations

## Current Test Architecture

The inspected repository contains 479 `test_*.py` files and approximately
1,568 test functions. Tests mirror source boundaries under datasource,
features, research subpackages, and scripts. `pytest.ini` sets
`pythonpath = .`.

Tests were not executed during discovery; this document describes structure
and expectations evidenced by test code.

## Tested Concerns

### Data and datasource

- provider/request/bar contracts;
- TwelveData mapping and transport;
- checkpoint safety and resumability;
- no-data behavior;
- HistData parsing and merging;
- gap, freshness, coverage, and writer behavior;
- DuckDB integration and script wiring.

### Features and signals

- mathematical calculations;
- feature classes, names, metadata, inputs, dependencies, and registries;
- pipeline ordering and missing dependencies;
- breakout generation;
- triple-barrier and forward outcomes;
- observation construction and enrichment;
- signal-filter configuration and composition.

### Candidate discovery

- config parsing and defaults;
- dimension providers and registries;
- candidate construction, parsing, naming, uniqueness, and ranking;
- filter semantics;
- mask index/resolver/prefix-state equivalence and profiling;
- focused and expansion behavior;
- artifact isolation.

### Temporal and statistical validity

- incremental walk-forward state and yearly transforms;
- training/test outcome collection;
- quantile artifacts and boundaries;
- one-sample p-values/effect/power;
- bootstrap intervals;
- Benjamini-Hochberg correction;
- cached/streaming/reference equivalence;
- missing-column, empty-result, and invalid-value behavior.

### Evidence organization

- stability and survival;
- scoring and classification boundaries;
- selection and report schemas;
- canonical patterns, dominance, clusters, attribution, expansion, and
  refinement analysis;
- readiness and baseline quality.

## Test Design Patterns

The suite uses:

- `tmp_path` for filesystem isolation;
- `monkeypatch` for dependencies and script constants;
- parametrization for value and boundary coverage;
- `pytest.raises` for explicit contract failure;
- dataframe equality for immutability and optimized/reference equivalence;
- empty-frame assertions that preserve output schemas;
- integration tests at datasource, DuckDB, readiness, and script boundaries.

## Quality Invariants

Tests establish recurring expectations:

- input frames are not unexpectedly mutated;
- output ordering is deterministic;
- missing required columns fail explicitly;
- invalid thresholds and values fail explicitly;
- empty inputs do not silently change schemas;
- cached/streaming optimizations preserve reference results;
- walk-forward state excludes future information;
- artifact paths remain isolated between workflows;
- public constructor/factory wiring remains replaceable for tests.

## Readiness and Quality Gates

The readiness subsystem checks candidate config, dimension availability,
annual observation cache presence/schema, walk-forward classes, statistical
methods, market-property registry, edge stability, discovery script/config,
and run configuration.

The baseline quality gate requires:

- at least one validated edge;
- at least one market property;
- available stability evidence;
- passed readiness.

This gate is a coarse repository quality condition, not a substitute for
scientific acceptance criteria.

## Missing Quality Infrastructure

No repository evidence establishes:

- code coverage percentage or minimum;
- CI platform/workflow;
- lint or formatting gate;
- type-checking gate;
- mutation/property testing policy;
- required full-suite runtime;
- supported Python/platform matrix.

Do not claim those gates exist. New documentation or infrastructure should
record them explicitly if adopted.

## Change-specific Testing

- Mathematical changes require formula and boundary tests.
- Statistical changes require assumption, invalid-input, empty-input,
  reference comparison, and deterministic tests.
- Performance changes require equivalence plus measured benchmarks.
- Schema changes require readers, writers, migration/compatibility, and
  artifact tests.
- Script changes require input/output wiring and isolated-path tests.
- Research-policy changes require ADR review and regenerated-evidence planning.
