# Resampling and determinism

## D12 and D13

- **D12:** `NOT_APPLICABLE`
- **D13:** `NOT_APPLICABLE`

The selected primary method does not bootstrap, permute, simulate a
candidate-specific null distribution or use random numbers. It therefore has no
block family, block length, resample count, plus-one Monte Carlo correction or
seed.

The Brownian-functional reference distribution in D11 is a mathematical law,
not a data resampling procedure. Any numerical approximation must be a frozen,
deterministic D07 implementation of that common law with a verified uniform
tail-error bound. It must not depend on candidate outcomes, candidate identity,
execution order or a runtime random seed.

Repeated evaluation of identical evidence and contract identities must produce
the identical statistic and p-value representation. Numerical-method or lookup
table changes that can alter a p-value are identity-bearing contract changes.

For comparison only, a plus-one bootstrap would require `B+1>=7,480`, hence
`B>=7,479`, merely to place one non-zero grid point at or below `0.05/374`;
meaningful resolution would require far more. Avoiding that Monte Carlo grid is
an advantage of the selected continuous reference law, not evidence that its
finite-sample calibration is automatically valid.
