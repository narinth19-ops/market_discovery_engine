# Generation-1 edge triage method

## Scope and authority

This is read-only triage of existing Generation-1 evidence. It does not rerun
discovery, define a trading rule, or create a new statistical claim.

Authority chain:

```text
S04 significant cohort: 374 of 1,125 raw candidates
  -> S02 descriptive containment lineage: 2,479 cohort rows
  -> 90 canonical patterns
  -> 34 existing clusters
  -> 34 representative edge hypotheses
```

The cohort identity is
`sha256:bd7dd3e1f543e70bcb630d457596b543bc8234e11f19d833af99804337a2f91f`,
computed as SHA-256 of canonical JSON containing the sorted 374 candidate
strings. Coverage checks found 374/374 candidates, 90/90 patterns, and 34/34
clusters. Because ADR-0002 permits a candidate to contain multiple patterns,
cluster contributor counts overlap and must not be summed as disjoint counts.

## Triage unit

The primary unit is the cluster's existing canonical representative pattern.
It provides clearer semantics than a raw four/five-dimensional candidate while
retaining exact lineage to every significant candidate containing that pattern.
No new clustering or one-cluster assignment is introduced.

For each representative, the lineage identity is SHA-256 of canonical JSON
containing its sorted source-candidate strings. Exact members remain available
from S02 by filtering `canonical_pattern` to the recorded representative and
joining to the S04 significant cohort.

## Evidence scorecard

Dimensions remain separate:

1. temporal: median and minimum ten-year consistency among source candidates;
2. statistical: S04 adjusted p-values and effect sizes, descriptively;
3. support: representative-pattern source count and median/minimum S04 sample;
4. simplicity: representative predicate dimension count;
5. canonical evidence: posterior confidence, lift, and support reliability;
6. parent/child: canonical parent and existing incremental-pattern evidence;
7. redundancy: existing cluster membership and exact-mask evidence;
8. magnitude: historical mean/effect, used only after all earlier dimensions.

No opaque combined score is calculated.

## Priority entry rule

Applied in this order to candidates containing the canonical representative:

1. minimum ten-year consistency at least .50;
2. median sample size at least 5,000;
3. canonical support reliability at least .50;
4. canonical posterior lift greater than 1;
5. only then, worst historical mean-r among sources greater than zero.

These are strategy-research triage gates, not statistical significance tests or
claims of economic profitability. Every source candidate was already an S04
significant Generation-1 member.

## Attribution and equivalence cautions

- The 374 cohort candidates occupy 374 distinct exact-mask groups; no cohort
  candidate is removed as exact-mask equivalent to another.
- The HP-LOPO publication covers all 374 children and 1,496 child-parent
  comparisons (1,492 supported), but none has q<=.05. Added raw-candidate
  dimensions therefore have no multiplicity-adjusted incremental attribution.
- Canonical pattern membership is descriptive containment, not dominance or
  causal contribution.
- Historical evidence is selection-affected and not prospective confirmation.

These findings justify preferring simpler canonical hypotheses while retaining
all raw lineage; they do not authorize deleting or redefining candidates.

## Strategy-research entry boundary

An edge may enter the next phase only with complete lineage, clear semantics,
nonduplicate cluster representation, adequate distributed support, no known
integrity defect, and a documented rationale. Prospective confirmation is not
required. No stop, target, holding-period, sizing, entry-timing, cost, or Sharpe
optimization is performed here.
