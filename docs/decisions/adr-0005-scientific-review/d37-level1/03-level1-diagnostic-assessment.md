# D37 Level 1 — diagnostic assessment

## Overall classification

**LEVEL1_CLEAR_INVALIDITY_DETECTED**

This is diagnostic evidence only. It neither accepts nor completes D37.

## Assessment

All ten frozen sentinels executed for 1,000,000 replications each. All
10,000,000 paths were evaluable. Of the 70 predeclared cells:

- 60 were `CLEAR_PASS`;
- 3 were `INCONCLUSIVE`;
- 7 were `CLEAR_FAIL`.

All seven clear failures belong to the positive-dependence sentinel
`d37v1-n04-p03-s02-c24-v01` (stationary AR(1), rho=0.7, regular 24-month
support). Its empirical/nominal ratio rises from 1.70812 at tail 0.05 to the
observed maximum 16.4934 at `0.05/374`. The simultaneous exact lower bound is
above the frozen `1.50*u` ceiling at every diagnostic tail. This is not
ordinary Monte Carlo ambiguity under the preregistered rule.

The inconclusive cells are the smallest tail for IID Gaussian/full support,
alternating heteroskedasticity, and near-degenerate variance. They do not
override or soften the positive-dependence clear failures.

## Execution-integrity finding and resolution

The first replay exposed chunk-size-dependent random draw ordering in the AR(1)
and latent-state generators. Those preliminary counts were discarded. A RED
contract demonstrated the defect for exactly those sentinels. The generator
was corrected to bind one canonical innovation row to each replication, and
the complete Level 1 run was repeated. Complete carriers then matched exactly
across chunk sizes 10,000 and 25,000. No scientific rule, sentinel, critical
value, threshold, or statistic was changed.

## Consequences

- Do not progress automatically to the 1,916-design Level 2 calibration.
- Do not tune, replace, or selectively exempt the positive-dependence design.
- D09/D11 remain `SCIENTIFICALLY_SELECTED_PENDING_D37`.
- The confirmation implementation gate remains closed.
- No future confirmation outcomes were accessed.

## Recommended next milestone

Open a bounded **D37 positive-dependence invalidity investigation**. It should
first reproduce and analytically diagnose the frozen AR(1) null case, verify
the statistic/support/generator mapping against their frozen mathematical
contracts, and determine whether the observed inflation is an implementation
defect or a limitation of the selected asymptotic reference law at the frozen
horizon. Any scientific remediation requires a new explicit decision
milestone; Level 2 must remain blocked meanwhile.
