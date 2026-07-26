# Repository Identity

## Authority

This document summarizes `PROJECT_CONSTITUTION.md`; it does not supersede it.
Constitutional language controls if this summary is incomplete.

## Identity

Market Discovery Engine is a quantitative-trading research platform. It uses
mathematics, statistics, empirical data, and the scientific method to
discover, validate, reduce, organize, and rank market edges.

The repository is a research system. Validated knowledge is its primary
product. A downstream strategy or model may use that knowledge, but strategy
objectives must not distort upstream feature construction, validation,
selection, or reporting.

## Mission

Build a rigorous, reproducible foundation that produces reliable evidence for
systematic strategy development, machine learning, and future quantitative
research. Research conclusion quality is more important than execution speed
or developer convenience.

## Definition of an Edge

An edge is a statistically validated and reproducible market property or
relationship with predictive value that may improve downstream decisions.

An edge is not:

- a buy or sell signal;
- an entry or exit rule;
- a complete strategy;
- an execution instruction;
- a position-sizing or risk-management rule;
- a discretionary market interpretation.

Significance alone does not confer edge status. Applicable evidence also
includes magnitude, stability, sample reliability, multiple-testing control,
temporal robustness, reproducibility, practical interpretation, and known
limitations.

## Scientific Commitments

Research proceeds through observation, hypothesis, measurable variables,
experiment design, evidence collection, validation, falsification,
replication where appropriate, and documented acceptance, rejection, or
revision.

The repository prefers:

- truth over agreement;
- evidence over opinion;
- falsification over confirmation;
- measurable mathematics over handcrafted assumptions;
- research before strategy;
- reproducibility and intellectual honesty;
- incremental complexity;
- architectural integrity and research continuity.

The absence of an edge is a valid result. Results are not successful merely
because they support a desired trading conclusion.

## Decision Priority

When objectives conflict, the constitutional priority is:

1. scientific integrity;
2. mathematical correctness;
3. statistical validity;
4. reproducibility;
5. data integrity;
6. architectural consistency;
7. research continuity;
8. maintainability;
9. scalability;
10. performance;
11. developer convenience.

Lower-priority goals must not silently degrade higher-priority goals.

## Current Scope and Future Vision

The implemented scope is described in
[02_ARCHITECTURE.md](02_ARCHITECTURE.md). Constitutionally permitted future
domains include temporal and regime behavior, interactions, cross-asset
relationships, macro/events, liquidity and microstructure, machine learning,
and systematic strategy research. Expansion must use the established research
pipeline and preserve validity, reproducibility, and interpretability.

## Non-goals

The repository does not currently exist primarily to provide broker
connectivity, order routing, execution, live positions, portfolio accounting,
or operational trading infrastructure. Adding those capabilities requires
explicit design decisions and may not bypass research controls.

## Evolution

Algorithms, architecture, data sources, and research priorities may evolve as
stronger evidence appears. Durable changes remain traceable through ADRs.
Constitutional changes require evidence, consequences, risks, an ADR, and
dependent documentation updates. See [10_DECISIONS.md](10_DECISIONS.md).
