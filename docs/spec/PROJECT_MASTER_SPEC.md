# Market Discovery Engine — Project Master Specification

Status: repository knowledge index<br>
Evidence date: 2026-07-26<br>
Authority: `PROJECT_CONSTITUTION.md`

## 1. Purpose

This specification is the entry point to the repository knowledge system. It
describes the system evidenced by the repository without replacing source
code, tests, configuration, data contracts, accepted ADRs, or generated
research artifacts.

When documents disagree, use this authority order:

1. `PROJECT_CONSTITUTION.md`
2. Accepted ADRs relevant to the subject
3. Current domain source-of-truth documentation
4. Repository instructions
5. `README.md`
6. Comments, examples, generated reports, and historical notes

The discovery evidence behind this specification is
`.codex/REPOSITORY_DISCOVERY_CHECKLIST.md`.

## 2. Executive Summary

Market Discovery Engine is a Python quantitative-research platform. It
discovers, validates, reduces, organizes, and ranks empirical market
properties and predictive edges. Its primary output is validated research
knowledge, not trade execution.

The implemented system ingests market data, validates and transforms bars,
constructs mathematical features, generates breakout events and triple-barrier
outcomes, caches annual observations, discovers predicate-based candidates,
performs leakage-aware walk-forward evaluation, applies statistical validation
and false-discovery-rate correction, measures stability, selects validated
edges, and reduces related edges into patterns, clusters, properties, and
registries.

The currently evidenced research baseline is XAUUSD minute data covering 2015
through partial 2026. This is current repository state, not a constitutional
restriction on future assets or domains.

## 3. Mission

The constitutional mission is to build a rigorous and reproducible
quantitative-research platform that discovers statistically validated market
edges and produces reliable evidence for systematic strategy development,
machine learning, and future research.

Research quality takes priority over speed and convenience. An honest negative
result is preferable to an attractive unsupported edge.

## 4. Scope

Implemented responsibilities include:

- datasource abstractions and downloads;
- HistData and TwelveData ingestion;
- bar validation, gap analysis, canonicalization, storage, and resampling;
- mathematical feature engineering;
- signal and outcome construction;
- observation enrichment and annual Parquet caching;
- candidate and interaction discovery;
- incremental walk-forward evaluation;
- statistical testing, power, effect size, and FDR correction;
- stability, survival, scoring, and selection;
- canonical pattern, dominance, cluster, and attribution analysis;
- expansion and refinement research;
- research reporting, readiness, quality gates, and registries.

## 5. Non-goals

The repository is not primarily responsible for:

- broker connectivity;
- live trade execution or order routing;
- entries, exits, position sizing, or risk policy;
- live position management;
- portfolio accounting;
- operational trading infrastructure;
- discretionary chart interpretation.

Strategies and machine-learning systems may consume validated evidence but
must remain downstream of the research controls.

## 6. Core Flow

```text
market data
  -> validation and canonical bars
  -> mathematical features
  -> signal events and outcomes
  -> annual observation cache
  -> candidate discovery
  -> walk-forward folds and ranking
  -> statistical validation and FDR
  -> stability and survival
  -> validated-edge selection
  -> patterns and clusters
  -> expansion and refinement
  -> canonical properties and registries
```

See [05_RESEARCH_PIPELINE.md](05_RESEARCH_PIPELINE.md) for the operational
sequence and [02_ARCHITECTURE.md](02_ARCHITECTURE.md) for layer boundaries.

## 7. Knowledge Map

| Document | Source of truth for |
|---|---|
| [01_IDENTITY.md](01_IDENTITY.md) | Mission, scope, principles, non-goals |
| [02_ARCHITECTURE.md](02_ARCHITECTURE.md) | Packages, layers, dependency direction, extension boundaries |
| [03_MATHEMATICS.md](03_MATHEMATICS.md) | Feature and outcome mathematics |
| [04_STATISTICS.md](04_STATISTICS.md) | Tests, effect size, power, FDR, stability, selection evidence |
| [05_RESEARCH_PIPELINE.md](05_RESEARCH_PIPELINE.md) | End-to-end research workflow |
| [06_DATA_MODEL.md](06_DATA_MODEL.md) | Bars, observations, candidates, database and cache schemas |
| [07_ARTIFACTS.md](07_ARTIFACTS.md) | Artifact families, producers, consumers, lifecycle caveats |
| [08_DEVELOPMENT.md](08_DEVELOPMENT.md) | Configuration, extension points, workflows, constraints |
| [09_TESTING.md](09_TESTING.md) | Test architecture and quality expectations |
| [10_DECISIONS.md](10_DECISIONS.md) | Decision authority, recorded decisions, ADR requirements |
| [11_AI_WORKFLOW.md](11_AI_WORKFLOW.md) | Evidence-first workflow for future AI agents |
| [12_CURRENT_STATE.md](12_CURRENT_STATE.md) | Current datasets, counts, maturity, debt, unknowns |
| [13_GLOSSARY.md](13_GLOSSARY.md) | Repository terminology |

## 8. Scientific, Mathematical, and Statistical Philosophy

Research follows observation, measurable hypothesis formation, experiment
design, evidence collection, validation, falsification, replication where
appropriate, and explicit acceptance, rejection, or revision.

Subjective trading narratives may motivate hypotheses but do not become facts.
Market behavior should be represented through measurable mathematical
properties. Statistical significance is necessary only where the method
requires it and is never sufficient by itself; magnitude, reliability,
multiple-testing risk, temporal robustness, stability, reproducibility,
interpretability, and limitations also matter.

Detailed components are separated into
[03_MATHEMATICS.md](03_MATHEMATICS.md) and
[04_STATISTICS.md](04_STATISTICS.md).

## 9. Repository Invariants

- Scientific integrity outranks performance and convenience.
- Research remains upstream of strategy.
- An edge is not a trading instruction.
- Data and evidence determine conclusions.
- Negative results are preserved.
- Future information must not fit earlier walk-forward state.
- Batch hypothesis evaluation addresses multiple-testing risk.
- Price bars obey the documented data contract.
- Feature dependencies are explicit and validated.
- Reproducibility-relevant changes are visible and documented.
- Durable architectural or methodological changes require an ADR.
- Missing evidence is reported as unknown rather than invented.

## 10. Known Limits of This Specification

Repository evidence does not establish human ownership, external consumers,
production deployment, EC2 constraints, pinned dependency versions, complete
artifact provenance, or formal calibration rationale for every threshold.
These remain explicit unknowns in [12_CURRENT_STATE.md](12_CURRENT_STATE.md).
