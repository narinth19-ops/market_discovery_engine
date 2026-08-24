# Across-month dependence-envelope decision

Status: **D10 SELECTED**

For each candidate, inference uses the original ordered 36-month calendar
timeline with explicit unsupported gaps and at least 24 supported monthly
outcomes.

## Selected envelope

The supported-month process must have:

1. the stable target mean `theta_c` over the frozen experiment;
2. uniformly finite fourth moments;
3. short-range strong-mixing dependence with coefficients `alpha(k)` satisfying
   `sum_(k>=1) alpha(k)^(1/2) < infinity`, paired with the finite-fourth-moment
   condition for mean central-limit and dependence-aware inference;
4. finite, non-zero long-run variance when a p-value is issued; and
5. deterministic chronological indexing with unsupported calendar months
   retained as explicit gaps.

Monthly independence, Gaussianity, symmetry and exchangeability are not
assumed. Conditional and calendar-season heteroskedasticity are allowed subject
to the uniform fourth-moment and weak-dependence envelope. A preregistered
deterministic seasonal mean component is permissible only when its complete
annual-cycle average is part of the same `theta_c`; it may not be estimated or
selected from confirmation outcomes to improve results.

## Structural non-stationarity

Strict stationarity is not required. A stable experiment-level target mean and
short-range dependence are required. Time-varying variance and deterministic
seasonality are allowed. Unrestricted permanent mean drift, structural breaks
or long-range dependence fall outside the primary inference envelope because
one stable `theta_c` and its standard mean asymptotics would no longer have the
declared interpretation.

Envelope failure is not favorable evidence. Its ultimate candidate/family/run
invalidation scope remains D25-owned.

No autocorrelation, mixing rate, lag length or block length may be selected from
future candidate outcomes.
