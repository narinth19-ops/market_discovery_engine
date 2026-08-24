# Support and dependence grid

Unsupported months remain on the original 36-month lattice.

## Mandatory support families

| ID | Design |
|---|---|
| S1 | all 36 months supported |
| S2 | exactly `n` regularly spaced supported months, indices `1+floor(j*36/n)` for `j=0,...,n-1` |
| S3 | exactly `n` supported months split into beginning/end clusters |
| S4 | Markov support with persistence parameters `0.25,0.50,0.75`, conditioned on exact `n` |
| S5 | deterministic month-of-year support propensities, conditioned on exact `n` |
| S6 | support selected from a latent AR state while conditional outcome mean is exactly zero |
| S7 | support correlated with conditional variance, not conditional mean |
| S8 | one maximal consecutive supported cluster with a long unsupported run |
| S9 | boundary case `n=24`, including beginning-, end-, and split-cluster placements |

For every `n=24,...,36`, the manifest includes S2–S8 where mathematically
distinct; S1 applies at `n=36` and S9 at `n=24`. Pattern phase/orientation is
rotated deterministically so calendar position is not confounded with support
count. S4–S7 use validation-only deterministic streams and exact-count
conditioning fixed by the manifest.

Support may depend on market state or variance. It need not be independent of
`X`; each design must prove or certify `E[X|A=1]=0`.

## Dependence grid

AR-like families use `rho=(-0.50,-0.25,0,0.25,0.50,0.70)` as applicable.
MA(2), GARCH, asymmetric-innovation and latent-support families provide
non-AR short-range structures. Every mandatory design must satisfy the D10
mixing and finite-moment envelope.

The primary inventory is the frozen compatible cross-product recorded in the
manifest, not a post-result subset. Every registered mandatory design must
pass. Unsupported gaps are never compressed.
