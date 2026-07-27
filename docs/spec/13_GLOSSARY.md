# Glossary

## Architecture and Data

**Annual observation cache**<br>
A Parquet partition named `observations_<year>.parquet` containing enriched
signal events, outcomes, features, and research dimensions.

**Artifact**<br>
A persisted research input, intermediate, report, registry, boundary,
snapshot, log, or archive whose content may affect or document conclusions.

**Boundary artifact**<br>
Stored feature name, quantile probabilities, fitted numeric boundaries, and
training years used by an artifact quantile state.

**Candidate**<br>
A named conjunction of `dimension=value` predicates applied to observations.

**Candidate dimension**<br>
A searchable categorical property such as session, weekday, volatility
regime, breakout bucket, or price-location bucket.

**Canonical bar**<br>
A price-bar representation satisfying the repository bar contract and naming.

**Composition root**<br>
A script that constructs concrete implementations and connects workflow
stages.

**Observation**<br>
An enriched signal event joined with its outcome, features, market context,
and metadata.

**Registry**<br>
A persisted set of selected research identities and evidence, such as
validated edges, properties, refinements, or representatives.

## Research

**Baseline**<br>
An accepted frozen research state used as a reference for subsequent changes.
The current recorded baseline has 34 edges and five properties.

**Edge**<br>
A statistically validated and reproducible market property or relationship
with predictive value. It is not a trading instruction or complete strategy.

**Empirical evidence**<br>
Observed, reproducible data or experiment output supporting or contradicting a
hypothesis.

**Falsification**<br>
An active attempt to find evidence that invalidates a hypothesis.

**Market property**<br>
A measurable market state or relationship supported by research evidence and
organized above individual candidate identities.

**Negative result**<br>
A methodologically valid result that does not support an edge. It remains a
valid research output.

**Research continuity**<br>
The principle that unresolved audits, reproducibility problems, and current
objectives should be addressed before unrelated expansion.

## Pipeline and Validation

**Base filter**<br>
A predicate applied to every generated candidate. The current discovery config
uses `atr_regime=high`.

**Benjamini-Hochberg correction**<br>
The implemented batch procedure controlling false-discovery rate across
candidate p-values.

**Effect size**<br>
Standardized magnitude of a candidate outcome relative to the null reference,
separate from significance.

**FDR**<br>
False-discovery rate: the expected proportion of false discoveries among
declared discoveries under the correction’s assumptions.

**Fold**<br>
One chronological train/test evaluation record, normally one test year after
earlier years establish training state.

**Forward year**<br>
A designated later evaluation year. Repository policy treats 2026 as partial.

**Leakage**<br>
Use of current/future test information in fitting or selecting something that
should depend only on earlier training evidence.

**Power**<br>
The implemented estimate of a test’s probability of detecting an effect under
its model.

**Profit factor**<br>
Gross profit divided by gross loss as recorded by the fold summaries.

**R**<br>
The normalized outcome unit used by research outputs. In the current
triple-barrier baseline, outcomes are expressed relative to symmetric
ATR-scaled barriers.

**Readiness check**<br>
A preflight validation of configuration, cache, candidates, walk-forward,
statistics, registries, stability, or executable workflow wiring.

**Stability**<br>
Consistency and reliability of evidence across folds/years, including sign,
dispersion, coverage, sample reliability, and worst outcomes.

**Survival**<br>
Persistence of a candidate or property across evaluated years and associated
performance summaries.

**Triple barrier**<br>
An outcome method with take-profit, stop-loss, and maximum-holding barriers.

**Walk-forward evaluation**<br>
Chronological evaluation in which prior years fit state and the next year is
tested before being added to future training.

## Evidence Reduction

**Canonical pattern**<br>
A selected normalized predicate pattern that represents supported evidence
after parent-child dominance and redundancy analysis.

**Cluster**<br>
A group of similar canonical patterns associated with a representative.

**Candidate-pattern lineage**<br>
A deterministic descriptive relation recording that a normalized canonical
pattern predicate set is contained in a normalized candidate predicate set,
plus that pattern's cluster assignment. Membership does not imply candidate
dominance, equivalence, redundancy, superiority, causal contribution, or
replacement.

**Threshold-Free Evidence-First HP-LOPO**<br>
A descriptive candidate-property attribution method comparing a candidate with
the exact immediate parent obtained by removing one non-base property. It
reports continuous paired fold evidence and uncertainty without practical
importance, equivalence, significance, redundancy, dominance, causal, or
trading-usefulness decisions.

**Parent-evidence lattice**<br>
The deterministic graded DAG of canonical child-property-parent edges and
deduplicated parents used by HP-LOPO. The name does not imply global
order-theoretic meet/join closure.

**Dominance**<br>
Comparison of parent/base and child/refined evidence to determine whether the
added predicate contributes meaningful incremental value.

**Expansion**<br>
Adding candidate dimensions or values to validated/robust seed structures for
new evaluation.

**Refinement**<br>
An expansion that is organized relative to a base candidate or property and
evaluated for incremental, temporal, and family evidence.

**Support reliability**<br>
An implemented pattern-evidence measure that adjusts interpretation of
support/confidence; its exact formula remains defined by source code.

## Governance

**ADR**<br>
Architecture Decision Record: the required durable record for significant
architectural, methodological, data-contract, artifact-contract, scope, or
governance decisions.

**Constitution**<br>
`PROJECT_CONSTITUTION.md`, the highest repository authority for enduring
identity, mission, and principles.

**Repository evidence**<br>
Verified content from governing documents, accepted ADRs, source, tests,
configuration, data schemas, and artifacts. Missing evidence must not be
invented.
