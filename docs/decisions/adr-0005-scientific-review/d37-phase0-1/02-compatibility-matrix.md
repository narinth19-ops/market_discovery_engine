# Compatibility-constrained product

Decision: **COMPATIBILITY_CONSTRAINED**

## DGP parameterizations

| Families | Variants |
|---|---:|
| N1, N2, N3 | 1 each |
| N4 positive Gaussian AR(1) | `rho=0.25,0.50,0.70` |
| N5 negative Gaussian AR(1) | `rho=-0.50,-0.25` |
| N6 Gaussian MA(2) | `(0.5,0.25)`, `(-0.5,0.25)` |
| N7–N12, N14 | 1 each |
| N13 centered-exponential MA(1) | coefficient `0.5` |

Total DGP/dependence parameterizations: **18**. The AR rho grid applies only to
N4/N5. N10's `latent_rho=0.5` is latent support-state persistence, not an
outcome AR-grid expansion.

## Support layouts

| Family | Compatible counts/variants | Layout count |
|---|---|---:|
| S1 | full support, `n=36` only | 1 |
| S2 | regular, `n=24..35` | 12 |
| S3 | split beginning/end clusters, `n=24..35` | 12 |
| S4 | Markov persistence `0.25,0.50,0.75`, `n=24..35` | 36 |
| S5 | frozen seasonal weights, `n=24..35` | 12 |
| S6 | latent-state exact count, `n=24..35` | 12 |
| S7 | variance-correlated exact count, `n=24..35` | 12 |
| S8 | centered consecutive cluster, `n=24..35` | 12 |
| S9 | beginning, end and split boundary layouts, `n=24` only | 3 |

Total support layouts: **112**. Variable-support families at `n=36` collapse
scientifically to S1 and are not duplicated.

## Cross rules

- The 17 parameterizations outside N10 cross with all 112 support layouts.
- N10 is a joint latent support/outcome-variance design and pairs only with S6
  at counts 24–35: 12 designs.
- No other Cartesian combinations are mandatory.

Therefore:

```text
D = 17*112 + 12 = 1,916.
```
