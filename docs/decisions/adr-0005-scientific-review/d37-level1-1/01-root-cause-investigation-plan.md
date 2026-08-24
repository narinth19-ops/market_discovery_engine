# D37 Level 1.1 — positive-dependence invalidity investigation plan

Status: **FROZEN BEFORE NEW DIAGNOSTIC OUTCOMES**

This bounded, synthetic-only investigation starts from repository checkpoint
`6721ce796482b24a0fb175191500b77a26005efe`. It diagnoses the committed Level-1
positive-AR(1) failure. It cannot remediate the method, alter D10/D09/D11, open
Level 2, or constitute D37 acceptance.

## Questions

1. Does the final chunk-stable runner reproduce the committed rho=0.7 carrier?
2. Does the generator implement a stationary unit-variance Gaussian AR(1)
   without chunk/shard resets or stream reuse?
3. Does production compute the frozen score mean, centered partial sums,
   self-normalizer, and statistic exactly?
4. Does the statistic use the scaling associated with the certified Brownian
   functional, or is there a missing/extra `T` or `sqrt(T)`?
5. How do null rejection rates and statistic quantiles change with rho and T?
6. How much of the T=36 failure is due to positive dependence alone, and how
   much is amplified by the frozen regular 24-of-36 support?
7. Does the current selected method remain unacceptable for an in-envelope
   D10 process at the frozen 36-month horizon?

## Frozen diagnostics

### Exact replay

- design: `d37v1-n04-p03-s02-c24-v01` exactly as committed;
- replications: 1,000,000;
- shards: 10;
- chunk size: 10,000;
- required result identity:
  `sha256:3f349a9db6b7bd6a600329ab2f27384bb2234b9f3b104131976c4196ba6ceb88`.

Any mismatch stops the milestone as a reproducibility defect.

### Generator and statistic audit

- generator moment/acorrelation diagnostic: rho=0.7, T=36, full support,
  250,000 paths from a predeclared diagnostic stream;
- innovation checks: mean, variance, lag-1 through lag-10 correlations,
  innovation/state correlation, and innovation cross-time correlations;
- analytic targets: `E[X_t]=0`, `Var(X_t)=1`, `Corr(X_t,X_(t-k))=rho^k`;
- tolerances are Monte Carlo 99% bands reported from the known Gaussian target,
  not acceptance thresholds for D37;
- pathwise statistic audit: first 256 deterministic paths for each of full
  support and frozen regular 24-of-36 support;
- independent reference implementation uses explicit scalar loops and compares
  `U_m`, `U_bar`, every `C_t`, `V`, and `SN` to production with `rtol=1e-12`,
  `atol=1e-12`.

### Convergence grid

- rho: `0, 0.25, 0.50, 0.70`;
- T: `36, 72, 144, 288, 576`;
- support: full calendar support;
- replications: 250,000 per `(rho,T)` cell;
- deterministic shards: 10 per cell;
- streaming chunk size: 2,500;
- rejection tails: `0.05, 0.01, 0.001, 0.05/374`;
- empirical quantiles: `0.95, 0.99, 0.995, 0.999` and `1-0.05/374`, using
  the deterministic order-statistic definition `ceil(p*B)-1` (zero based);
- certified asymptotic comparison uses the already committed upper critical
  interval for each corresponding tail.

The grid contains 20 cells and 5,000,000 synthetic paths. It is fixed and may
not be expanded or searched adaptively after outcomes are observed.

### Support interaction

- rho=0.7, T=36 only;
- replications: 250,000;
- compare full support with the already-frozen regular 24-of-36 mask;
- use the same four rejection tails and five quantiles;
- no other support policy is introduced.

## Recorded facts

For every grid/support cell record design facts, B, valid/non-evaluable counts,
rejection counts/rates, exact diagnostic intervals, empirical/nominal ratios,
empirical quantiles, certified critical intervals, absolute differences, and
relative distortions. For rho=0.7 also record the analytic long-run variance
ratio `(1+rho)/(1-rho)=5.666666666666667`.

## Predeclared interpretation

- `IMPLEMENTATION_DEFECT`: exact replay, generator identities, pathwise
  statistic, or frozen scaling contract fails.
- `FINITE_SAMPLE_REFERENCE_LAW_FAILURE_AT_T=36`: implementation/scaling audit
  passes, T=36 is materially anti-conservative, and the positive-rho distortion
  decreases systematically toward the certified law as T increases.
- `STRUCTURAL_METHOD_D10_INCOMPATIBILITY`: an implementation-correct method is
  materially anti-conservative at T=36 for the frozen in-envelope rho=0.7 case,
  regardless of better large-T behavior.
- `COMBINATION`: evidence supports more than one of the above.
- `UNRESOLVED`: the frozen diagnostics cannot distinguish them.

For descriptive gross-invalidity comparison, each convergence rejection cell
uses a two-sided exact Clopper–Pearson interval with family alpha 0.01 divided
over the 80 grid rejection cells. A cell is a gross clear failure when its
lower endpoint exceeds `1.50*u`; it is clear pass when its upper endpoint does
not exceed `1.50*u`; otherwise it is inconclusive. Support-interaction cells
are reported separately and do not alter the 80-cell grid family.

“Diminishes with T” requires the rho=0.7 empirical/nominal ratios at the three
well-resolved tails (`0.05`, `0.01`, `0.001`) to show a lower maximum at T=576
than T=36 and no reversal that restores the T=36 maximum. The minimum Holm tail
is reported but cannot alone decide convergence with only 250,000 paths.

Even if distortion diminishes, the current method is unacceptable at frozen
T=36 if the exact Level-1 in-envelope sentinel retains any `CLEAR_FAIL`.

## Stop conditions

Stop without remediation if exact replay fails, generator/statistic/scaling
audit exposes a defect, a frozen diagnostic cannot execute, or future/candidate
outcome input would be required. A discovered defect first requires a separate
RED regression contract. Otherwise stop after root-cause classification.

No future confirmation outcomes, candidate rankings, or Generation-1 outcomes
may be accessed. No result may be used to tune this plan.
