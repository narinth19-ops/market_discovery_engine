# Candidate p-value construction status

Status: **NOT SELECTED**

The required object is a marginally valid one-sided p-value for

```text
H0,c: theta_c <= 0
H1,c: theta_c > 0,
```

computed from ordered supported-month units `X_(c,m)`. Under every null value,
it must satisfy the super-uniform property required by Holm:

```text
Pr(p_c <= u) <= u,  for every u in [0,1].
```

No current construction can be specified without inventing unresolved
dependence, moment, sample-horizon or resampling assumptions. Therefore no test
statistic, reference distribution, variance estimator, finite-sample
correction, tie rule or zero-statistic rule is frozen in Meeting 2A.

Universal failure semantics are nevertheless selected:

- non-evaluable, degenerate or numerically failed candidate evaluation cannot
  produce favorable evidence;
- invalid computation fails closed and remains represented in the 374-member
  family;
- missing candidates never shrink the family; and
- cross-candidate independence is not required by Holm once valid marginal
  p-values exist.

Exact method-specific behavior must be defined when D09–D11 are resolved. D07
continues to own numeric representation rather than scientific distributional
assumptions.
