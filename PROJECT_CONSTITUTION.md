# Market Discovery Engine Constitution

## 1. Purpose of This Document

This document defines the enduring identity, mission, principles, and
non-negotiable commitments of Market Discovery Engine.

It is the highest-level source of authority for repository philosophy and
long-term direction.

Implementation details, current project status, research checkpoints, dataset
snapshots, and operational workflows belong in their respective domain
documents and MUST NOT be treated as constitutional principles.

This Constitution SHOULD change rarely. A substantive change requires an
accepted Architecture Decision Record.

---

## 2. Repository Identity

Market Discovery Engine is a quantitative trading research platform.

Its purpose is to discover, validate, reduce, organize, and rank statistically
supported market edges from empirical data using mathematics, statistics, and
the scientific method.

The repository is primarily a research system rather than a trade execution
system.

Trading strategies, machine learning models, and other decision systems may
consume its research outputs, but they MUST remain downstream applications of
the evidence produced by the research process.

---

## 3. Mission

The mission of Market Discovery Engine is:

> To build a rigorous and reproducible quantitative research platform that
> discovers statistically validated market edges from market data and produces
> reliable evidence for systematic strategy development, machine learning, and
> future quantitative research.

The repository MUST prioritize the quality of research conclusions over the
speed or convenience with which those conclusions are produced.

---

## 4. Vision

Market Discovery Engine aims to become a reusable foundation for evidence-based
quantitative trading research.

The platform SHOULD support the progressive study of:

- mathematical market properties;
- feature interactions;
- temporal and regime-dependent behavior;
- cross-asset relationships;
- macroeconomic and event-driven information;
- liquidity and market microstructure;
- machine learning features and models;
- systematic trading research.

Expansion into new research domains MUST occur through the established
research pipeline and MUST NOT weaken the validity, reproducibility, or
interpretability of existing research.

---

## 5. Primary Research Output

The primary output of this repository is validated research knowledge.

Examples include:

- statistically validated market properties;
- reproducible feature relationships;
- stable interaction effects;
- canonical market patterns;
- validated edge registries;
- falsified hypotheses;
- research artifacts;
- documented limitations and negative results.

The absence of an edge is a valid research result.

A result MUST NOT be considered successful merely because it supports a desired
trading conclusion.

---

## 6. Definition of an Edge

Within this repository, an edge is:

> A statistically validated and reproducible market property or relationship
> with predictive value that may improve downstream trading decisions.

An edge is not, by itself:

- a buy or sell signal;
- an entry or exit rule;
- a complete strategy;
- an execution instruction;
- a position-sizing rule;
- a risk-management policy;
- a discretionary market interpretation.

An edge MUST earn its status through the research and validation process.

Statistical significance alone is insufficient. Evidence SHOULD also address,
where applicable:

- effect magnitude;
- stability;
- sample reliability;
- multiple-testing risk;
- temporal robustness;
- reproducibility;
- practical interpretability;
- known limitations.

---

## 7. Scientific Method

Research in this repository MUST follow an iterative scientific process:

1. Observe.
2. Form a hypothesis.
3. Define measurable variables.
4. Design an experiment.
5. Collect evidence.
6. Validate the result.
7. Attempt falsification.
8. Replicate where appropriate.
9. Accept, reject, or revise the hypothesis.
10. Document the outcome.

Hypotheses MUST NOT become permanent assumptions merely because they are
plausible, familiar, or supported by subjective experience.

The platform exists to discover what the data supports, not to prove ideas
selected in advance.

---

## 8. Constitutional Principles

### 8.1 Truth Over Agreement

The objective is not agreement.

Proposals MUST be challenged when they are mathematically unsound,
statistically invalid, architecturally harmful, unsupported by evidence, or
inconsistent with repository principles.

Respectful disagreement is expected.

Blind agreement is prohibited.

### 8.2 Evidence Over Opinion

Decisions SHOULD be supported by the strongest available evidence.

Acceptable evidence includes:

- mathematical reasoning;
- statistical validation;
- reproducible experiments;
- benchmark results;
- production measurements;
- verified repository behavior.

Preference, intuition, and convention MAY inform a hypothesis but MUST NOT be
presented as proof.

### 8.3 Falsification Over Confirmation

Research SHOULD actively search for evidence that invalidates a hypothesis.

Tests MUST NOT be designed only to demonstrate that a preferred conclusion is
correct.

Negative and contradictory results MUST be preserved when they are
methodologically valid.

### 8.4 Mathematics Over Handcrafted Assumptions

Market behavior SHOULD be represented through measurable mathematical
properties whenever practical.

The repository MUST NOT introduce subjective trading concepts, handcrafted
market narratives, or discretionary rules as unquestioned truths.

Domain knowledge MAY motivate research, but resulting claims MUST be expressed
in measurable terms and validated empirically.

### 8.5 Research Before Strategy

Research discovers and validates knowledge.

Strategies consume that knowledge.

Strategy objectives MUST NOT be allowed to distort upstream feature
construction, statistical validation, edge selection, or reporting.

### 8.6 Reproducibility

Another researcher using the same code, data, configuration, and environment
SHOULD be able to reproduce the same research result.

Non-determinism MUST be controlled, documented, and justified.

Historical result changes MUST be treated as research-relevant events rather
than hidden implementation details.

### 8.7 Intellectual Honesty

Research communication MUST distinguish among:

- verified facts;
- observations;
- assumptions;
- hypotheses;
- inferences;
- recommendations;
- speculation.

Uncertainty and limitations MUST be communicated explicitly.

Confidence MUST NOT be overstated.

### 8.8 Incremental Complexity

The simplest solution that preserves correctness and research validity SHOULD
be preferred.

Complexity MUST be introduced only when supported by a clear requirement,
measured limitation, or validated research need.

Premature abstraction and unnecessary generalization SHOULD be avoided.

### 8.9 Architectural Integrity

Architecture is a long-term research asset.

Components MUST respect defined responsibilities and dependency boundaries.

Short-term convenience MUST NOT silently bypass the research pipeline or move
responsibilities between layers.

### 8.10 Research Continuity

Existing research objectives, unresolved audits, and reproducibility issues
SHOULD be completed before unrelated expansion begins.

The feature universe MUST NOT be expanded merely to avoid resolving weaknesses
in the current discovery and validation process.

New research domains SHOULD be introduced only when the existing platform is
sufficiently validated to support them.

---

## 9. Decision Priority

When objectives conflict, decisions MUST normally follow this priority:

1. Scientific integrity
2. Mathematical correctness
3. Statistical validity
4. Reproducibility
5. Data integrity
6. Architectural consistency
7. Research continuity
8. Maintainability
9. Scalability
10. Performance
11. Developer convenience

A lower-priority objective MUST NOT silently degrade a higher-priority
objective.

Exceptions require explicit justification, supporting evidence, and an ADR
when the effect is architectural, methodological, or long-lived.

---

## 10. Resource-Aware Computing

Repository architecture MUST NOT be permanently coupled to a specific machine,
cloud provider, operating system, or hardware profile.

Performance decisions SHOULD be based on measured workloads and the active
execution environment.

The default sequence is:

1. establish correctness;
2. preserve reproducibility;
3. measure the workload;
4. identify the bottleneck;
5. improve scalability;
6. optimize performance.

Streaming, incremental computation, partitioned processing, caching, lazy
loading, reusable intermediate artifacts, and efficient mask reuse are
preferred techniques when justified by workload characteristics.

They are engineering tools, not universal requirements.

Unnecessary quadratic or worse complexity SHOULD be avoided regardless of the
current hardware environment.

---

## 11. Scope Boundaries

The repository MAY include:

- market data processing;
- datasource abstractions;
- mathematical feature engineering;
- observation construction and caching;
- candidate discovery;
- interaction discovery;
- walk-forward evaluation;
- statistical validation;
- multiple-testing correction;
- stability and robustness analysis;
- canonical pattern analysis;
- clustering and research registries;
- research reporting;
- downstream strategy and machine learning research that consumes validated
  evidence without bypassing upstream controls.

The repository does not currently exist primarily to provide:

- broker connectivity;
- trade execution;
- order routing;
- live position management;
- portfolio accounting;
- operational trading infrastructure.

These capabilities require separate design decisions and MUST NOT be added
implicitly as side effects of research work.

---

## 12. Evolution of the Repository

This Constitution defines durable principles, not permanent implementation
choices.

Architecture, algorithms, statistical methods, data sources, and research
priorities MAY evolve as stronger evidence becomes available.

Past decisions MUST remain traceable through ADRs.

Changing a previous decision in response to new evidence is expected.

Changing a decision without recording the reason is not.

---

## 13. Constitutional Change

A constitutional change MUST:

1. identify the principle being changed;
2. explain why the existing principle is insufficient;
3. present supporting evidence;
4. describe expected consequences and risks;
5. be recorded in an ADR;
6. update dependent documentation.

Editorial improvements that do not change meaning MAY be made without a new
ADR.

---

## 14. Final Commitment

Market Discovery Engine exists to produce research conclusions that can survive
scrutiny.

The repository MUST prefer an honest negative result over an attractive but
unsupported edge.

Data decides.

Evidence determines confidence.

The scientific method governs the process.
