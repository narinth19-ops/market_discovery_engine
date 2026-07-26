# Repository Architecture

## Architectural Style

The repository is a Python research codebase organized around layered modules
and script composition roots. Protocols, ABCs, registries, factories, and
builders provide extension points. Dataframes and filesystem artifacts form
the principal runtime boundaries.

## Top-level Responsibilities

| Path | Responsibility |
|---|---|
| `src/` | Reusable implementation |
| `scripts/` | Executable workflow composition |
| `configs/` | Feature, hypothesis, and candidate-search selection |
| `data/` | Source data, checkpoints, boundaries, and observation caches |
| `database/` | DuckDB schema and current database |
| `results/` | Generated research evidence and historical copies |
| `tests/` | Contracts, unit behavior, integration, and script wiring |
| `docs/` | Governance, contracts, and repository knowledge |

## Package Map

### Data acquisition and storage

- `src.datasource.providers`: provider contracts and request/bar models.
- `src.datasource.mapping`: provider payload mapping.
- `src.datasource.twelve_data`: transport, client, adapter, and provider.
- `src.datasource.download`: download, checkpoint, and resumption workflows.
- `src.datasource.writers`: writer abstraction and DuckDB implementation.
- `src.datasource.validation`: coverage, freshness, gaps, and classification.
- `src.datasource`: HistData readers and merging.
- `src.database`: DuckDB insertion, catalog updates, and queries.
- `src.pipeline`: canonicalization, validation, loading, and resampling.

### Mathematical transformation and research inputs

- `src.features`: feature definitions, metadata, dependencies, registry,
  pipeline, quantile estimation, and boundaries.
- `src.market`: market-session context.
- `src.models`: shared candle and validation models.

### Research construction

- `src.research.signals`: events, outcomes, triple barrier, observations.
- `src.research.signal_filters`: configurable observation filters.
- `src.research.observations`: schemas, annual caches, repositories, services.
- `src.research.candidate`: search dimensions, candidates, masks, evaluation,
  ranking, expansion, and focused manifests.
- `src.research.walk_forward`: temporal state and incremental evaluation.

### Evidence validation and organization

- `src.research.statistics` and `.validation`: tests, effect size, power, FDR,
  streaming/cached validation.
- `src.research.robustness`: stability and survival.
- `src.research.scoring`: evidence adaptation and selection.
- `src.research.analysis`: canonicalization, dominance, clusters,
  dependencies, attribution, expansion, and refinement.
- `src.research.reporting`: domain report and registry construction.
- `src.research.market_properties`: property registry.
- `src.research.artifacts`: snapshot and boundary artifacts.
- `src.research.readiness` and `.quality`: preflight and baseline gates.
- `src.research.policy`: partial-forward-year policy.

Generic `src.research`, `src.statistics`, `src.reporting`, and
`src.experiment` APIs coexist with the richer research-specific system. Their
legacy/current boundary is not documented.

## Dependency Direction

```text
models/contracts
  <- provider, mapper, writer, database layers

bars
  -> features
  -> signals
  -> observations
  -> candidates
  -> walk-forward
  -> statistical validation
  -> robustness and scoring
  -> reporting and analysis
  -> registries and durable artifacts

configs -> factories and workflows
scripts -> source layers and artifacts
tests -> source layers and scripts
```

Downstream analysis may consume validated evidence. Strategy or execution code
must not feed requirements backward into upstream evidence production.

## Runtime Boundaries

- DuckDB stores canonical hourly bars from TwelveData in the inspected state.
- Annual HistData CSVs are the observed source for the long research baseline.
- Annual Parquet observation partitions are the main reusable research cache.
- CSV/JSON/Markdown artifacts connect research stages.
- Scripts are the current workflow entry points; no external orchestrator is
  evidenced.

## Public and Internal APIs

Public interfaces are conventional rather than formally versioned. They
include imported non-underscore classes/functions, ABCs, protocols, registry
functions, factories, builders, schema constants, and script `run`/`main`
functions. Underscore-prefixed functions and implementation helpers are
internal by convention.

## Extension Points

- provider, mapper, transport, checkpoint, and writer interfaces;
- feature ABC and registry;
- signal and outcome interfaces;
- signal-filter registry and builder;
- dimension-provider and candidate registries;
- candidate source/evaluator/ranker/filter abstractions;
- observation repositories and caches;
- quantile-state implementations;
- cached, streaming, and method validation pipelines;
- scoring/selection policies;
- report/analyzer builders;
- readiness checks.

See [08_DEVELOPMENT.md](08_DEVELOPMENT.md) before extending these boundaries.

## Architectural Risks

- No machine-enforced dependency-boundary rule was found.
- Several generic and specialized abstractions overlap.
- Scripts and CSV paths encode much of the workflow graph.
- No artifact manifest or schema registry exists.
- No package/dependency manifest exists.
- Database catalog state does not match stored price-bar state.
