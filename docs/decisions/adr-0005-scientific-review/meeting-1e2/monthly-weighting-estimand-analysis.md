# Monthly Weighting and Estimand Analysis

Let an arithmetic monthly functional be used only for illustration:

```text
z_cm = (1/n_cm) * sum_i y_ci
month_equal = (1/|S_c|) * sum_m z_cm
observation_equal = sum_m sum_i y_ci / sum_m n_cm
```

These are unequal whenever `n_cm` varies unless special equalities happen by
coincidence. Month-equal targets a typical supported month; observation-equal
targets a typical eligible occurrence and gives high-occurrence months more
weight.

## D06 classification

| Estimand family | D06 status |
|---|---|
| E-M month-population | PART_OF_ESTIMAND_DEFINITION; equal or other explicit month weights define `theta_c` |
| E-O occurrence-population | CONSTRAINED_BY_ESTIMAND; D06 must reproduce occurrence weights or not interpose month weights |
| E-S sign balance | CONSTRAINED_BY_ESTIMAND; aggregation must preserve the specified occurrence or month population |

D06 is never a free implementation choice if changing weights changes the
population quantity. It must be jointly frozen with D02 for the primary target.

No weighting scheme is selected.
