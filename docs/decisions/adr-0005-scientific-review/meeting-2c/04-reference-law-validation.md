# Brownian reference-law validation

The mathematical reference remains

```text
Q = B(1) / sqrt(integral_0^1 (B(r)-rB(1))^2 dr).
```

Using the Brownian-motion decomposition, `B(1)` is independent of the Brownian
bridge and

```text
integral bridge(r)^2 dr
  = sum_(k>=1) Z_k^2/(pi^2*k^2).
```

The primary evaluator must use an arbitrary-precision spectral/Karhunen–Loève
representation with a certified truncation bound and deterministic quadrature
or inversion. An independently implemented bridge-discretization with
Richardson refinement or generalized-chi-square inversion must cross-check the
reported survival probabilities.

## Numerical error budget

At every Holm threshold `u`, the evaluator must return certified lower and
upper survival-probability bounds with width no greater than

```text
min(1e-8, 0.005*u).
```

Decision comparisons use the conservative bound. Survival probabilities must
be monotone, remain in `[0,1]`, reproduce `Pr(Q>=0)=0.5`, and agree with the
independent evaluator within the combined certified bounds.

Ordinary low-precision Monte Carlo lookup tables are not authoritative at Holm
tails. D07 later freezes canonical representation, rounding and serialization;
D37 freezes the mathematical accuracy requirement without waiting for those
bytes.
