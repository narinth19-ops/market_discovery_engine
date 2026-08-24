# D37 Level 1.1 — positive-dependence root-cause results

Status: **FINAL BOUNDED DIAGNOSTIC EVIDENCE**

No future confirmation or candidate outcome data were accessed. All results
use the plan frozen in commit `8491c21` and diagnostic tooling version
`ADR0005_D37_LEVEL1_1_POSITIVE_DEPENDENCE_V1`.

## Exact Level-1 replay

The frozen rho=0.7 regular-24-of-36 sentinel replayed exactly:

- valid/non-evaluable: 1,000,000 / 0;
- rejection counts: 85,406; 28,647; 18,339; 6,930; 4,640; 3,120; 2,205;
- classifications: seven `CLEAR_FAIL`;
- result identity:
  `sha256:3f349a9db6b7bd6a600329ab2f27384bb2234b9f3b104131976c4196ba6ceb88`.

## Generator audit

The independent 250,000-path rho=0.7 audit found:

| fact | empirical | target |
|---|---:|---:|
| mean | 0.000653714 | 0 |
| variance | 1.000958923 | 1 |
| initial mean | 0.003948770 | 0 |
| initial variance | 1.003812866 | 1 |
| innovation mean | 0.000294413 | 0 |
| innovation variance | 1.000261324 | 1 |
| innovation lag-1 correlation | 0.000157429 | 0 |
| innovation/previous-state correlation | 0.000256972 | 0 |

Empirical lag-1 through lag-10 autocorrelations were
`(.700261,.490344,.343237,.240238,.168312,.117816,.082674,.058084,.040520,.028315)`;
their targets were
`(.7,.49,.343,.2401,.16807,.117649,.082354,.057648,.040354,.028248)`.
Initialization is stationary, and deterministic tests verify that neither
chunk boundaries nor shard execution order reset or reuse streams.

## Direct statistic audit

For 256 deterministic paths under each of full and regular-24-of-36 support,
the public production statistic and a separate scalar-loop recomputation agreed:

| support | max mean error | max cumulative error | max V error | max SN error | non-evaluable |
|---|---:|---:|---:|---:|---:|
| full | 0 | 9.104e-15 | 1.776e-15 | 1.243e-14 | 0 |
| regular 24/36 | 0 | 5.440e-15 | 7.772e-16 | 8.882e-15 | 0 |

## Scaling and reference-law audit

Under the frozen short-range FCLT,

```text
T^(-1/2) sum_(m<=Tr) U_m  =>  sigma B(r).
```

Therefore `C_[Tr]/sqrt(T) => sigma(B(r)-rB(1))`, and

```text
V = T^(-2) sum C_t^2
  => sigma^2 integral_0^1 (B(r)-rB(1))^2 dr,

sqrt(T) Ubar = T^(-1/2) sum U_m
  => sigma B(1).
```

The ratio converges to the certified `Q` functional exactly. No missing or
extra `T`/`sqrt(T)` factor was found. The certified evaluator remains correct
for this intended asymptotic law; the present question is finite-sample use.

For stationary unit-variance AR(1), `LRV/Var(X)=(1+rho)/(1-rho)`. At rho=0.7
this is `5.666666666666667`.

## Full-support convergence grid

Every cell has 250,000 valid and zero non-evaluable paths. Counts and ratios
correspond in order to tails `.05`, `.01`, `.001`, `.05/374`.

| rho | T | rejection counts | empirical/nominal ratios | statuses |
|---:|---:|---|---|---|
| 0 | 36 | 12583,2583,264,41 | 1.0066,1.0332,1.0560,1.2267 | P,P,P,I |
| 0 | 72 | 12262,2404,259,35 | .9810,.9616,1.0360,1.0472 | P,P,P,I |
| 0 | 144 | 12542,2516,268,42 | 1.0034,1.0064,1.0720,1.2566 | P,P,P,I |
| 0 | 288 | 12650,2493,266,31 | 1.0120,.9972,1.0640,.9275 | P,P,P,I |
| 0 | 576 | 12587,2461,230,24 | 1.0070,.9844,.9200,.7181 | P,P,P,P |
| .25 | 36 | 14567,3442,478,85 | 1.1654,1.3768,1.9120,2.5432 | P,P,F,F |
| .25 | 72 | 13585,3035,378,68 | 1.0868,1.2140,1.5120,2.0346 | P,P,I,I |
| .25 | 144 | 13229,2786,336,54 | 1.0583,1.1144,1.3440,1.6157 | P,P,I,I |
| .25 | 288 | 12812,2624,279,38 | 1.0250,1.0496,1.1160,1.1370 | P,P,P,I |
| .25 | 576 | 12611,2596,280,55 | 1.0089,1.0384,1.1200,1.6456 | P,P,P,I |
| .50 | 36 | 17436,4922,901,212 | 1.3949,1.9688,3.6040,6.3430 | P,F,F,F |
| .50 | 72 | 14892,3565,544,129 | 1.1914,1.4260,2.1760,3.8597 | P,I,F,F |
| .50 | 144 | 13594,3097,402,58 | 1.0875,1.2388,1.6080,1.7354 | P,P,I,I |
| .50 | 288 | 13218,2746,333,45 | 1.0574,1.0984,1.3320,1.3464 | P,P,I,I |
| .50 | 576 | 12840,2629,289,44 | 1.0272,1.0516,1.1560,1.3165 | P,P,P,I |
| .70 | 36 | 22305,7999,2008,717 | 1.7844,3.1996,8.0320,21.4526 | F,F,F,F |
| .70 | 72 | 17543,5007,992,262 | 1.4034,2.0028,3.9680,7.8390 | P,F,F,F |
| .70 | 144 | 15002,3821,600,139 | 1.2002,1.5284,2.4000,4.1589 | P,I,F,F |
| .70 | 288 | 13777,3109,378,78 | 1.1022,1.2436,1.5120,2.3338 | P,P,I,I |
| .70 | 576 | 12958,2867,317,47 | 1.0366,1.1468,1.2680,1.4062 | P,P,I,I |

`P/I/F` mean `CLEAR_PASS/INCONCLUSIVE/CLEAR_FAIL` under the frozen 80-cell
simultaneous diagnostic rule.

## Distribution-level comparison

Empirical quantiles below correspond to probabilities `.95`, `.99`, `.995`,
`.999`, and `1-.05/374`. Certified upper critical endpoints are respectively
`5.322680`, `8.613189`, `10.017270`, `13.264172`, and `17.310059`.

| rho | T | empirical quantiles |
|---:|---:|---|
| 0 | 36 | 5.3391,8.6832,10.1085,13.3581,17.8820 |
| 0 | 576 | 5.3347,8.5811,10.0353,13.1430,16.5487 |
| .25 | 36 | 5.6640,9.3265,10.9536,14.6546,19.7884 |
| .25 | 576 | 5.3415,8.6921,10.1921,13.5513,18.4532 |
| .50 | 36 | 6.1637,10.5126,12.3911,16.8603,22.5889 |
| .50 | 576 | 5.3772,8.7142,10.1303,13.5421,17.7669 |
| .70 | 36 | 7.1302,12.5031,15.1028,21.4012,29.7107 |
| .70 | 72 | 6.1903,10.6016,12.5557,17.5043,24.1352 |
| .70 | 144 | 5.7533,9.6635,11.4374,15.6113,21.2135 |
| .70 | 288 | 5.5364,9.1013,10.6576,14.1759,19.3175 |
| .70 | 576 | 5.3958,8.9224,10.4268,13.7959,17.9254 |

The positive-rho right-tail shift is systematic at small T and decreases
strongly with T. At rho=.7, T=576 the relative quantile excesses are about
1.37%, 3.59%, 4.09%, 4.01%, and 3.55%, versus 33.96%, 45.16%, 50.77%, 61.35%,
and 71.64% at T=36.

## Support interaction at rho=.7, T=36

The frozen regular-24-of-36 diagnostic produced counts
`21215,7098,1671,500` and ratios `1.6972,2.8392,6.6840,14.9600`; all four were
clear failures. Full support produced ratios `1.7844,3.1996,8.0320,21.4526`.
Positive dependence alone is sufficient. The frozen gaps do not explain the
failure and did not amplify it in this bounded comparison.
