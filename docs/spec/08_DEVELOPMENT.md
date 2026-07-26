# Development and Extension Guide

## Development Standard

Repository work is governed by the priority order in
[01_IDENTITY.md](01_IDENTITY.md). Implementation convenience may not weaken
scientific, mathematical, statistical, reproducibility, data, or architectural
requirements.

## Environment

The repository contains a local `.venv` and `pytest.ini`, but no
`pyproject.toml`, requirements file, lockfile, Makefile, or CI workflow was
found. Therefore:

- do not claim a canonical install command;
- use the existing environment only when appropriate;
- record dependency/environment evidence for reproducible research changes;
- treat adding a supported dependency manifest as future work requiring
  deliberate scope.

Observed runtime libraries include pandas, NumPy, DuckDB, YAML, and Parquet
support.

## Configuration

- `configs/features.yaml`: ordered feature selection.
- `configs/research.yaml`: generic registered hypotheses.
- `configs/research/candidate_discovery.yaml`: candidate dimensions, depth,
  single-dimension policy, and base filters.

No repository code writes these files. Config changes can alter research
outputs and should be reviewed as scientific changes, not merely operational
edits.

## Adding a Feature

Use the existing `Feature` contract and registry:

1. Define measurable semantics and required inputs.
2. Implement transformation without hidden future-data dependence.
3. Declare feature metadata/dependencies.
4. Register the feature.
5. Place it in configuration after its dependencies.
6. Add formula, metadata, dependency, null/boundary, and pipeline tests.
7. Determine whether cached observations/boundaries and downstream artifacts
   must be rebuilt.
8. Record methodological decisions when durable meaning changes.

## Adding a Signal or Outcome

Implement the signal-generator or forward-outcome interface. Keep event
generation separate from outcome evaluation. Define direction, horizon,
metadata, missing-path behavior, and boundary semantics in tests. Do not allow
strategy goals to predetermine upstream conclusions.

## Adding a Candidate Dimension

Use a dimension provider and registry entry. Provide:

- dimension values and canonical serialization;
- observation column or derivation;
- compatible signal filter;
- walk-forward handling if the dimension is fitted;
- parser/filter/mask tests;
- configuration and readiness support;
- artifact-impact analysis.

Avoid adding feature dimensions merely to evade unresolved weaknesses in the
current validation process.

## Adding a Datasource

Implement the provider/mapping/writer contracts. Preserve source provenance,
UTC behavior, bar identity, OHLC validity, gap reporting, resumability where
needed, and storage/catalog consistency.

## Adding a Statistical Method

Define assumptions, inputs, outputs, invalid/empty behavior, determinism, and
comparison with the existing reference path. A durable change to statistical
methodology, FDR, edge definition, acceptance, ranking, or robustness requires
an ADR. See [10_DECISIONS.md](10_DECISIONS.md).

## Adding Analysis or Reports

Keep analysis pure where practical: read explicit predecessor artifacts,
validate required columns, return a dataframe/model, and separate export from
calculation. Name outputs consistently and document producer, consumer,
schema, and lifecycle in [07_ARTIFACTS.md](07_ARTIFACTS.md).

## Performance Work

Follow the constitutional sequence:

1. establish correctness;
2. preserve reproducibility;
3. measure;
4. identify the bottleneck;
5. improve scalability;
6. optimize.

Current supported techniques include annual partitioning, streaming,
incremental state, selected-column loads, candidate batches, mask indexes,
prefix reuse, caching, and profiling. Preserve observable research contracts
when optimizing.

## Operational Entry Points

Scripts under `scripts/` are composition roots. The main families are data/
cache construction, candidate discovery, statistical validation, stability,
registry generation, expansion, refinement, canonical analysis, clustering,
and baseline quality. See [05_RESEARCH_PIPELINE.md](05_RESEARCH_PIPELINE.md).

No canonical one-command orchestration is evidenced. Confirm predecessor files
and default path constants before running a workflow.

## Change Checklist

Before completing a research-relevant change:

- identify constitutional and ADR constraints;
- identify source, config, cache, and artifact contracts affected;
- prevent leakage;
- add/update proportional tests;
- compare optimized/reference outputs where applicable;
- run readiness checks relevant to the stage;
- record reproducibility inputs;
- update domain docs;
- preserve unrelated user changes and historical evidence;
- state unknowns rather than guessing.
