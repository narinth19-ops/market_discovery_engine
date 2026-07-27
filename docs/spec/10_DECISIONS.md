# Decision Governance

## Authority Hierarchy

Repository documentation follows the hierarchy recorded in
`docs/decisions/README.md`:

1. `PROJECT_CONSTITUTION.md`
2. Accepted ADRs relevant to the decision
3. Domain source-of-truth documents
4. Repository agent instructions
5. `README.md`
6. Comments, examples, generated reports, and historical notes

An ADR explains why a durable decision was made. It does not replace current
domain documentation describing how the system works.

## Current Decision Record State

`docs/decisions/README.md` defines ADR policy and format. No accepted
`ADR-NNNN-*.md` files were found during the original repository discovery.
ADR-0001 has since been accepted to define canonical UTC timestamp storage for
covered timezone-naive DuckDB columns. ADR-0002 defines descriptive lineage
between candidates, canonical patterns, and clusters without candidate-level
dominance inference. ADR-0003 defines threshold-free candidate-property
attribution from paired hierarchical evidence without practical-importance
classification. Other architectural and methodological decisions still
lack accepted ADRs and must be inferred from Constitution, implementation,
tests, configuration, and artifacts, with that lower evidentiary confidence
stated explicitly.

## Accepted Decisions

### ADR-0001: Canonical UTC Timestamp Storage

[ADR-0001](../decisions/ADR-0001-canonical-utc-timestamp-storage.md) defines
UTC-instant input semantics and timezone-naive UTC wall-clock storage for the
covered DuckDB market-data columns. Canonicalization belongs at the insertion
boundary; repository readers do not compensate for session-local conversion.

The ADR does not authorize historical-row migration and does not declare
standalone direct SQL import paths, audit timestamps, research-run timestamps,
or annual observation Parquet timestamps compliant.

### ADR-0002: Candidate to Canonical Pattern and Cluster Lineage

[ADR-0002](../decisions/ADR-0002-candidate-canonical-pattern-cluster-lineage.md)
defines deterministic, descriptive lineage from complete candidate identities
to canonical patterns and their clusters. Membership is normalized set
containment and does not imply candidate dominance, equivalence, redundancy,
statistical superiority, causal contribution, or replacement.

Candidate registry, canonical-pattern, and cluster semantics remain separate
and unchanged.

### ADR-0003: Threshold-Free Evidence-First HP-LOPO Attribution

[ADR-0003](../decisions/ADR-0003-threshold-free-evidence-first-hp-lopo.md)
defines deterministic candidate-property contribution as the equal-year
child-minus-immediate-parent `mean_r` contrast. It reports continuous
magnitude, uncertainty, exact zero-null p-values, and continuous global-family
BH q-values without PEM, equivalence, importance, significance, redundancy,
dominance, causality, or registry decisions.

Version 1 requires complete finite evidence for all 11 scheduled test years and
defers second-order interactions.

## Decisions Evidenced by Current Implementation

The repository currently implements these choices:

- research knowledge, not trade execution, is the primary output;
- price bars use the contract in `docs/data_contract.md`;
- feature pipelines declare and validate dependencies;
- the main baseline constructs breakout events and triple-barrier outcomes;
- annual Parquet observations are the reusable research cache;
- candidate identities are predicate strings;
- walk-forward regimes fit earlier years only;
- candidate validation calculates effect size, power, and one-sample p-value;
- batch significance uses Benjamini-Hochberg FDR;
- edge selection combines statistical, temporal, stability, and survival
  evidence;
- canonical patterns and clusters reduce redundant candidate evidence;
- result history is preserved through snapshots and archives.

These are descriptions of current behavior. Except where the Constitution or
data contract says otherwise, they are not permanent law.

## When an ADR Is Required

Repository policy requires an ADR for changes to:

- architectural boundaries or major dependency direction;
- the research or statistical-validation pipeline;
- the definition of an edge;
- acceptance, rejection, ranking, or robustness criteria;
- statistical methodology;
- durable data or artifact contracts;
- repository scope or scientific/documentation governance;
- durable cross-module constraints;
- major long-term trade-offs;
- an earlier accepted ADR.

An ADR should also be used for expensive-to-reverse, cross-module,
reproducibility-sensitive, or disputed decisions.

## ADR Structure

The documented filename is:

```text
ADR-NNNN-short-kebab-case-title.md
```

Required content includes status, date, owners, supersession fields, context,
decision, rationale, alternatives, consequences, risks, validation,
implementation impact, and documentation impact.

## Decision Review Questions

Before accepting a durable change:

1. Which constitutional principle applies?
2. What verified problem or evidence motivates the change?
3. Does it change mathematical meaning or statistical assumptions?
4. Can it introduce leakage or irreproducibility?
5. Which data/cache/artifact contracts change?
6. What alternatives were considered?
7. How will correctness and research-output continuity be validated?
8. What existing artifacts must be regenerated or archived?
9. Which documents and tests must change?

## Known Missing Decisions

No ADR currently explains the triple-barrier baseline, annual walk-forward
policy, FDR choice, scoring/selection thresholds, candidate or pattern
canonicalization, clustering, registry lifecycle, observation artifact
contract, or active baseline supersession. These are documentation gaps; their
rationale is unknown rather than safely inferable.
