# Joint Estimand–Outcome Models

## Mathematical layers

For candidate `c`, eligible occurrence `i`, and calendar month `m`:

- `y_ci`: D03b observation quantity;
- `M_cm`: valid D03b records for `c,m`;
- `n_cm = |M_cm|`;
- `g(M_cm)`: D05 within-month functional;
- `z_cm = g(M_cm)`: canonical candidate-month outcome;
- `S_c`: months satisfying the frozen support policy;
- `w_cm`: D06 across-month weight;
- `theta_c`: D02 population estimand.

Observation quantity is not monthly evidence. Monthly evidence is not an
estimand. An estimand is not a test statistic, and neither a test statistic nor
its p-value belongs to D02/D03b.

## Estimand families

Three coherent families are paired with each of M1–M4:

```text
E-M: theta_c = E_m[g(M_cm) | m belongs to the frozen supported-month population]

E-O: theta_c = E_occurrence[y_ci | i is eligible and valid]

E-S: theta_c = Pr(y_ci > 0) - Pr(y_ci < 0)
```

E-M is month-population based; E-O is occurrence-population based; E-S is a
sign-balance target and discards magnitude. `g` is not assumed to be an
arithmetic mean. E-S is a materially distinct claim, not a robust estimator of
E-M or E-O.

Pair IDs are `P{model}-{estimand}`: P1-M/P1-O/P1-S through P4-M/P4-O/P4-S,
where P1=M1 unsigned return, P2=M2 direction-aligned return, P3=M3 barrier
payoff, and P4=M4 normalized/relative return.

Initial pairs: **12**. Scientifically coherent surviving pairs: **12**.
Scientifically rejected pairs: **0**. None is identifiable enough for approval
until its open quantity, horizon, direction, aggregation, support, and identity
facts are frozen.

Any pair applying direction twice, selecting `d_c` from future outcomes,
describing E-S as mean effect, or using an unspecified normalization is rejected
by rule even though no listed pair is yet instantiated that way.
