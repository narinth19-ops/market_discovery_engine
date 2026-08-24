# ADR-0005 Estimand Decision Options

- Decisions: D02, D03, D05, D06
- Status: **OPTIONS FOR REVIEW — NONE SELECTED**
- Generation 1 outcomes used for ranking options: **NO**

## Notation

For candidate `c` and eligible calendar month `m`:

- `I(c,m)` is the set of eligible observations satisfying the frozen candidate
  mask in month `m`;
- `Y(c,m,i)` is the approved candidate-aligned observation outcome;
- `n(c,m)` is the number of valid supported observations;
- `M(c)` is the set of supported months; and
- `L_m` is an approved within-month location functional.

The definitions of `Y`, support, and `M` remain OPEN.

## D03 — Observation-level candidate outcome options

### Option O1 — Frozen historical outcome semantics

#### Mathematical definition

```text
Y(c,m,i) = the canonical outcome_value produced by a specifically identified,
           frozen outcome generator and parameter set for observation i
```

#### Population interpretation

The outcome measures the same event-level quantity historically associated
with the candidate, once that quantity is recovered and preregistered.

#### Relationship to Generation 1

Closest semantic continuity, but current authority has not identified one
canonical generator/parameter set for the 374 SHA identities.

#### Assumptions and consequences

- The historical outcome is scientifically meaningful for future data.
- Its horizon and transformation remain appropriate.
- Any historical direction alignment is recoverable and deterministic.

#### Advantages

- Strongest continuity with candidate provenance.
- Reduces estimand substitution risk.

#### Scientific risks

- Historical outcome ambiguity may make the option impossible to specify.
- Preserving an exploratory implementation may preserve an unsuitable
  estimand.
- Missing direction binding may reverse interpretation.

#### Information required

- candidate-to-outcome generator mapping;
- complete generator parameters and horizon;
- direction/sign mapping;
- evidence that the mapping predates future-data exposure; and
- scientific rationale independent of historical effect magnitudes.

### Option O2 — Direction-aligned forward return

#### Mathematical definition

```text
Y(c,m,i) = d_c × (P(t_i + h) - P(t_i)) / P(t_i)
```

where `d_c` and horizon `h` are preregistered.

#### Population interpretation

Expected directional forward return conditional on the candidate mask.

#### Relationship to Generation 1

Potentially related to the repository's forward-return outcome, but candidate
direction is not currently frozen and historical `outcome_value` was generic.

#### Assumptions and consequences

- Price, horizon, alignment, overlap, and corporate/session conventions must
  be frozen.
- Overlapping horizons can create dependence.

#### Advantages

- Direct mathematical interpretation.
- Preserves outcome magnitude rather than only sign.

#### Scientific risks

- May define a new estimand rather than preserve the candidate's historical
  meaning.
- Horizon and direction selection create material degrees of freedom.

#### Information required

- canonical direction authority;
- horizon authority;
- price and timestamp convention;
- overlap/dependence treatment; and
- evidence that selection is not outcome-driven.

### Option O3 — Preregistered payoff-normalized outcome

#### Mathematical definition

```text
Y(c,m,i) = a preregistered normalized payoff functional of the future path
```

Examples cannot become normative without a separately approved payoff and
direction contract.

#### Population interpretation

Expected normalized payoff conditional on the candidate mask.

#### Relationship to Generation 1

Could match an historical R-like or barrier outcome only if provenance proves
that mapping. Otherwise it changes the candidate claim.

#### Assumptions and consequences

- Barrier, timeout, ambiguous-hit, cost, and direction rules become part of the
  estimand.
- Path dependence changes the dependence structure.

#### Advantages

- Can provide scale normalization and bounded outcomes.

#### Scientific risks

- Encodes strategy-like choices not authorized by ADR-0004.
- May improperly convert confirmation into a trading-rule evaluation.

#### Information required

- claim-boundary review;
- historical provenance;
- complete payoff rules;
- direction and horizon authority; and
- proof that no trading-rule claim is introduced.

## D02/D05/D06 — Estimand and aggregation options

### Option E1 — Equal-weight mean of monthly candidate means

#### Mathematical definition

```text
L_m = (1 / n(c,m)) × Σ_i Y(c,m,i)
θc  = E_month[L_m | month is supported]
estimate = (1 / |M(c)|) × Σ_m L_m
```

#### Population interpretation

Average candidate outcome for a typical supported calendar month.

#### Generation 1 relationship

Uses the same broad event-outcome concept but changes historical pooled-event
weighting into equal month weighting.

#### Assumptions

- Supported months form the intended temporal population.
- Each supported month deserves equal scientific weight.

#### Weighting consequences

Sparse and dense supported months contribute equally after within-month
averaging.

#### Dependence implications

Serial dependence is concentrated at the monthly series level; within-month
dependence still affects each monthly estimate's precision.

#### Robustness implications

Reduces domination by high-support months but may give noisy sparse months the
same weight as precise dense months.

#### Advantages

- Aligns naturally with a monthly scientific unit.
- Makes temporal support explicit.

#### Scientific risks

- Conditional-on-supported-month estimand may be biased if support is
  informative.
- Minimum observation rules materially affect the population.

#### Information required

- support and missingness definitions;
- horizon and partial-month policy;
- dependence-aware inference justification; and
- scientific rationale for equal month weights.

### Option E2 — Observation-weighted mean represented through months

#### Mathematical definition

```text
L_m = (1 / n(c,m)) × Σ_i Y(c,m,i)
θc  = Σ_m n(c,m)L_m / Σ_m n(c,m)
    = Σ_m Σ_i Y(c,m,i) / Σ_m n(c,m)
```

#### Population interpretation

Average outcome for a typical eligible candidate observation.

#### Generation 1 relationship

Closest to historical pooled `outcome_value` arithmetic mean, but historical
proximity is not sufficient for approval.

#### Assumptions

- Observation frequency is part of the target population rather than a
  nuisance support mechanism.
- High-support periods should receive more weight.

#### Weighting consequences

Months contribute in proportion to candidate observation count.

#### Dependence implications

Clusters of observations and overlapping horizons can dominate effective
sample size; monthly representation alone does not remove dependence.

#### Robustness implications

Sensitive to periods with unusually high support and to informative event
frequency.

#### Advantages

- Clear observation-level interpretation.
- Preserves magnitude and historical pooled-mean continuity.

#### Scientific risks

- Event clustering may overweight particular regimes.
- Nominal sample size may substantially exceed effective sample size.

#### Information required

- scientific justification for observation weighting;
- event overlap/dependence model;
- support-generation analysis; and
- approved observation outcome.

### Option E3 — Prespecified exposure-weighted monthly mean

#### Mathematical definition

```text
L_m = approved within-month location of Y(c,m,·)
θc  = Σ_m w(c,m)L_m / Σ_m w(c,m)
```

where `w(c,m)` is fixed by an outcome-independent exposure rule.

#### Population interpretation

Average monthly effect under a specifically defined exposure distribution.

#### Generation 1 relationship

May preserve aspects of historical support weighting, but the exact weighting
must not be selected from Generation 1 effect magnitudes.

#### Assumptions

- Weight is scientifically meaningful and fixed before exposure.
- Weight is not a proxy for observed outcome.

#### Weighting consequences

Depends entirely on the approved exposure rule; can interpolate between equal
month and observation weighting.

#### Dependence implications

Weight estimation may add dependence or randomness if derived from eligible
data.

#### Robustness implications

May reduce known precision imbalance but can hide discretionary weighting.

#### Advantages

- Can target a clearly defined exposure population.

#### Scientific risks

- High researcher degrees of freedom.
- Outcome-correlated weights can bias the estimand.

#### Information required

- exact weight formula;
- proof of outcome independence;
- identity and numeric representation; and
- sensitivity and validity analysis.

### Option E4 — Robust monthly location with equal month weighting

#### Mathematical definition

```text
L_m = preregistered robust location functional of Y(c,m,·)
θc  = E_month[L_m | month is supported]
```

The robust functional remains unspecified until approved.

#### Population interpretation

Typical supported-month robust location of candidate outcomes.

#### Generation 1 relationship

Historical outputs included medians descriptively, but no reviewed authority
freezes a robust monthly confirmation estimand.

#### Assumptions

- The robust functional targets the scientifically intended quantity.
- Loss of magnitude/tail information is acceptable.

#### Weighting consequences

Months are equal weighted; within-month extremes receive reduced influence
depending on the selected functional.

#### Dependence implications

Inference must be valid for the nonlinear monthly functional.

#### Robustness implications

Potentially less sensitive to extreme outcomes, but may reduce power or change
the claim materially.

#### Advantages

- Protection against isolated extreme observations.

#### Scientific risks

- Robustness choice can become post hoc tuning.
- May no longer confirm the historical mean-like candidate claim.

#### Information required

- exact robust functional;
- scientific interpretation;
- dependence-aware inference method; and
- outcome-independent justification.

## Cross-option approval requirements

No option can be approved before:

- D04 direction authority is resolved where direction alignment is required;
- the candidate-to-mask mapping is identity-bound;
- the observation outcome and horizon are frozen;
- support and missingness policies are defined;
- the dependence-aware inference method is shown to target the estimand;
- numeric representation is canonical; and
- an independent statistical reviewer evaluates the integrated choice before
  future-data exposure.
