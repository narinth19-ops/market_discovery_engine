# Normative self-normalized test and p-value

For candidate `c`, let `T=36`. For calendar month `m=1,...,T`, let
`A_(c,m)=1` when the month is supported and `0` otherwise. Define the estimating
score at the null boundary as

```text
U_(c,m) = A_(c,m) * X_(c,m)  when A_(c,m)=1
U_(c,m) = 0                   when A_(c,m)=0.
```

The second line is a zero contribution to the supported-month estimating
equation, not an imputed zero monthly outcome. Require `n_c=sum_m A_(c,m) >= 24`.

Define

```text
Ubar_c = (1/T) * sum_(m=1)^T U_(c,m)
C_(c,t) = sum_(m=1)^t (U_(c,m) - Ubar_c)
V_c = (1/T^2) * sum_(t=1)^T C_(c,t)^2
SN_c = sqrt(T) * Ubar_c / sqrt(V_c).
```

`SN_c` is evaluable only when every supported `X_(c,m)` is finite and `V_c` is
finite and strictly positive.

## Reference law

Let `B(r)` be standard Brownian motion on `[0,1]` and define

```text
Q = B(1) / sqrt(integral_0^1 (B(r) - r*B(1))^2 dr).
```

The primary one-sided p-value is the mathematically continuous reference tail

```text
p_c = Pr(Q >= SN_c).
```

Equality is included in the upper-tail comparison. The reference distribution
is continuous, so this convention has probability zero but remains normative.
At `SN_c=0`, symmetry gives `p_c=0.5`. The mathematical p-value has no discrete
Monte Carlo floor and lies in `(0,1)` for every finite evaluable statistic.

Numerical evaluation of this fixed reference law is D07-owned and must meet a
frozen error bound; it may not replace the law with an outcome-tuned simulation.

## Composite null

The supported-month score mean has the same sign as `theta_c` because the
support probability is positive. Under the D10 functional central-limit
envelope, shifting `theta_c` below zero shifts the normalized mean toward the
non-rejection direction. Thus `theta_c=0` is the asymptotic least-favorable
boundary for the one-sided composite null `theta_c<=0`.

## Failure behavior

Non-finite inputs, fewer than 24 supported months, invalid lineage, `V_c<=0`,
or failure of the declared dependence envelope yields `NON_EVALUABLE` and no
candidate p-value. It never yields favorable evidence or removes the candidate
from the family. D20 later owns the family representation of that state.
