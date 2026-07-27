# Statistical Components and Validation Policy

## Constitutional Standard

Statistical significance alone is insufficient to establish an edge.
Applicable evidence also includes effect magnitude, sample reliability,
multiple-testing risk, temporal robustness, reproducibility, interpretability,
and limitations.

## Implemented Statistical Components

The repository contains:

- one-sample p-value testing;
- one-sample standardized effect size;
- statistical-power estimation;
- bootstrap confidence intervals;
- Benjamini-Hochberg false-discovery-rate correction;
- streaming count, mean, variance-derived statistics, effect, power, and
  p-value;
- fold/year consistency and dispersion;
- survival and stability metrics;
- profit factor and win rate;
- composite edge, pattern, and cluster scores.

General methods exist in `src/statistics`; the active candidate-validation
implementations are in `src/research/statistics` and
`src/research/statistics/validation`.

## Candidate Statistical Validation

The active sequence is:

1. Load ranked candidate identities.
2. Parse identities back into filters.
3. Iterate annual observation partitions in chronological order.
4. Recreate leakage-safe walk-forward regime state.
5. Skip the first training year.
6. Stream each selected `outcome_value` into a candidate accumulator.
7. Omit candidates with insufficient or invalid statistics.
8. Emit sample size, mean return, effect size, power, and raw p-value.
9. Apply Benjamini-Hochberg correction across the batch.
10. Emit FDR rank, threshold, adjusted p-value, and significance.
11. Join statistical evidence with discovery ranking.

Cached and per-candidate validation paths also exist and are tested against the
streaming path.

## Multiple-testing Control

`BatchFDRValidator` applies Benjamini-Hochberg correction. Tests establish that
it preserves input order, does not mutate the input, supplies the output
columns for empty frames, rejects missing columns, and validates alpha.

The repository does not document the scientific rationale for the selected
alpha outside code defaults. A change to multiple-testing methodology or edge
acceptance policy requires an ADR.

## Walk-forward Evidence

Per-candidate fold summaries include:

- count;
- mean and median R;
- win rate;
- gross profit and loss;
- profit factor;
- training start/end and test year;
- fitted quantile boundaries.

Aggregated ranking includes years tested, total trades, mean/median profit
factor, mean R, profitable years, consistency, and robustness score.

The first annual partition establishes training state. Each subsequent year is
transformed using only prior-year quantiles before its values enter future
training.

## Stability and Survival

Candidate stability analyzes fold count, positive-fold count/ratio, mean and
median outcome, standard deviation, minimum/maximum/worst fold, sample counts,
coverage, sign consistency, reliability, and a stability score.

Interaction/property survival analyzes years, rows, mean R and dispersion,
average/minimum profit factor, survival ratio, and robustness. Edge stability
and baseline quality form separate readiness/acceptance evidence.

## Threshold-Free Candidate-Property Attribution

Threshold-Free Evidence-First HP-LOPO compares each focused depth-4 candidate
with its exact depth-3 immediate parent on the same 11 scheduled test years.
The primary estimand is the equal-year mean of signed child-minus-parent
`mean_r` differences.

Supported inference requires all 11 annual pairs to be aligned and finite. The
exact two-sided sign-flip test evaluates a zero-change null over all 2,048 sign
assignments. A deterministic 1,000-resample 95% percentile bootstrap reports
descriptive uncertainty. All supported first-order contrasts form one global
BH family, and q-values remain continuous evidence.

The method emits no significance, practical-importance, equivalence,
redundancy, dominance, causal, or trading-usefulness decision. Second-order
interactions are deferred.

## Selection and Organization

The validated-edge selection process joins ranking, statistical, forward,
stability, and survival evidence. It records failed rules for every evaluated
candidate and writes accepted candidates to a registry.

Pattern analysis aggregates candidate support, validated support, confidence,
lift, posterior confidence/lift, support reliability, historical performance,
stability, and effect evidence. Cluster robustness combines temporal,
evidence, support, independence, and effect components.

Composite formulas and thresholds are implementation policy. Their presence
does not elevate them to constitutional truth.

## Statistical Invariants

- Batch hypotheses require explicit multiple-testing treatment.
- Test-year values do not fit their own regime boundaries.
- Optimized streaming/cached methods must preserve reference results.
- Validators reject missing required columns and invalid parameters.
- Empty-input behavior retains defined output schemas where tests establish it.
- Inputs are not silently mutated.
- Negative and non-significant results remain valid evidence.

## Unknowns

Repository evidence does not provide a formal statistical-analysis plan,
distributional-assumption document, power target rationale, bootstrap seed
policy, or calibration study for composite scores. These are current knowledge
gaps, not facts to infer.
