# Brownian reference-law feasibility

Status: **MATHEMATICALLY CREDIBLE; CERTIFIED EVALUATOR NOT IMPLEMENTED**

For

```text
Q = B(1) / sqrt(integral_0^1 (B(r)-rB(1))^2 dr),
```

Brownian decomposition makes `B(1)` independent of the bridge and gives

```text
S = integral bridge(r)^2 dr
  = sum_(k>=1) Z_k^2/(pi^2*k^2),
Pr(Q>=x) = E[Phi_bar(x*sqrt(S))].
```

This supports an arbitrary-precision primary architecture using a truncated
Karhunen–Loève series, certified remainder bounds and deterministic quadrature
or generalized-chi-square inversion. An independent Brownian-bridge grid with
Richardson refinement can cross-check development values. Final authority must
meet the frozen certified interval width `min(1e-8,0.005*u)`.

## Level-0 development cross-check

These are non-authoritative feasibility values, not D37 results. A 256-term KL
conditional-tail calculation with 2,000,000 deterministic draws and an
independent 512-step Brownian-bridge simulation with 200,000 paths produced:

| x | KL survival estimate | bridge estimate |
|---:|---:|---:|
| 0 | 0.500000 | 0.499225 |
| 1 | 0.354730 | 0.354000 |
| 2 | 0.235734 | 0.234575 |
| 4 | 0.094694 | 0.093955 |
| 8 | 0.013731 | 0.013590 |

A separate 512-term KL feasibility run places survival near `2.62e-4` at
`x=16` and `9.75e-5` at `x=18`, bracketing the smallest Holm probability.
These ordinary Monte Carlo estimates cannot be used as final p-values.

The extreme tail is numerically reachable, but certified spectral truncation,
tail inversion, monotonicity and independent high-precision cross-checks remain
the next reference-law implementation milestone.
