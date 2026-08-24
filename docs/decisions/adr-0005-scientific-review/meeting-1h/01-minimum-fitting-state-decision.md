# Meeting 1H — Minimum fitting-state decision

Status: **SELECTED**

```text
MIN_R4A_FITTING_POPULATION = 2
```

The threshold applies identically to `atr_regime`,
`range_compression_regime`, and `parkinson_volatility_regime`.

## Mathematical basis

For sorted finite values and the selected linear fractional-rank quantiles,
`h=(n-1)p` at `p=1/3` and `p=2/3`:

| n | Quantile behavior | State |
|---:|---|---|
| 0 | neither quantile exists | UNAVAILABLE |
| 1 | both exist but necessarily equal the sole value | UNAVAILABLE |
| 2 | both exist; if `x[0] < x[1]`, then `q_low < q_high` and all three classification intervals exist | AVAILABLE when boundaries are strictly ordered; otherwise UNAVAILABLE |
| 3 | both exist deterministically; strict ordering depends on values | AVAILABLE when boundaries are strictly ordered; otherwise UNAVAILABLE |
| 4 | both exist deterministically; even a non-constant sample can yield equal tertile boundaries | AVAILABLE when boundaries are strictly ordered; otherwise UNAVAILABLE |

Two is the smallest population for which three classification regions are not
structurally impossible solely because of sample count. Selecting a larger
number would introduce an unapproved quantile-stability or evidence-sufficiency
claim. This decision does not assert that quantiles from two observations are
stable, precise or adequate for later inference.

## Duplicate and degenerate values

Eligible observations remain distinct population members even when their
feature values are equal. Population size and value degeneracy are separate.
For any `n >= 2`, if `q_low == q_high` or the boundaries are not finite and
strictly ordered, the feature state is `UNAVAILABLE`. It is not `INVALID`
unless the equality arose from a contract, provenance, ordering or numeric
integrity violation.

The system must not silently increase the population threshold to avoid a
legitimate degenerate distribution.

## INIT-D interaction

At confirmation start, a fitted feature is `AVAILABLE` only when its verified
INIT-D state contains at least two eligible finite values and yields finite,
strictly ordered tertile boundaries. Otherwise it begins `UNAVAILABLE` and
remains so until the frozen transition rule produces both conditions.

Candidate outcomes, support, p-values and dispositions never influence this
transition.
