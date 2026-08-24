# Meeting 2C — Calibration design family

Status: **PROTOCOL_FROZEN**

## Score–estimand bridge

For integrable supported outcome `X` and support indicator `A`:

```text
E[A*X] = Pr(A=1) * E[X | A=1].
```

No independence or missing-at-random assumption is required. When
`Pr(A=1)>0`, the score mean and supported-month estimand have the same sign.
The bridge fails when support probability is zero, the conditional expectation
does not exist, the score/target populations or calendar weights differ, or
time variation prevents one stable experiment-level conditional mean.

## Mandatory null DGP families

Every primary design enforces `E[X|A=1]=0` analytically or by a certified
centering constant.

| ID | Frozen family |
|---|---|
| N1 | independent standard Gaussian |
| N2 | centered standardized lognormal `exp(Z)-exp(1/2)` |
| N3 | centered standardized Student-t with 5 degrees of freedom |
| N4 | Gaussian AR(1), positive dependence grid |
| N5 | Gaussian AR(1), negative dependence grid |
| N6 | MA(2) with coefficients `(0.5,0.25)` and `(-0.5,0.25)` |
| N7 | independent Gaussian with alternating standard deviations `0.75,1.25` |
| N8 | Gaussian-innovation GARCH(1,1), `(omega,alpha,beta)=(0.05,0.10,0.85)` |
| N9 | Gaussian with repeating deterministic 12-month variance schedule |
| N10 | latent-state-dependent support and conditional variance with zero conditional mean |
| N11 | Gaussian short-range process scaled to near-zero positive long-run variance |
| N12 | centered mixture `0.95*N(0,1)+0.05*N(0,25)` |
| N13 | short-range linear process driven by centered exponential innovations |
| N14 | stable-zero-mean Gaussian with deterministic variance increasing from `0.5^2` to `1.5^2` over 36 months |

N9 uses standard-deviation cycle
`(0.75,0.90,1.10,1.25,1.15,0.95,0.80,0.85,1.05,1.20,1.10,0.90)`.
All mandatory families must satisfy the selected finite-fourth-moment and
short-range D10 envelope. Boundary-null calibration is primary; matching
negative-mean variants at `theta=-0.25` and `theta=-0.50` standardized units
verify conservatism away from the boundary.

The executable manifest must enumerate every mandatory design identity,
parameters, support pattern, supported count, seed shard and replication count
before simulation. No unregistered design may replace a failure.
