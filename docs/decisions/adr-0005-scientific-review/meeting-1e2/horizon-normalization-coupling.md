# Horizon and Normalization Coupling

## Observation horizon

For every model with horizon `h`, write `y_ci(h)` and `theta_c(h)`. Changing
`h` changes the future path, endpoint, overlap, missing-endpoint frequency, and
usually the scientific target. Horizon is therefore constitutive of D03b.

Recommended ownership boundary: D03b owns or references one dedicated outcome-
horizon authority; D02 binds the resulting D03b contract identity. D14 remains
the experiment duration and does not own `h`.

## Normalization

| Type | Classification | Consequence |
|---|---|---|
| canonical unit conversion by fixed positive constant | REPRESENTATIONAL_ONLY only if sign, ordering, weighting, and claim are unchanged | D07 can encode after D03b states the mathematical equivalence |
| frozen scientific scale | ESTIMAND_MATERIAL when it changes units or cross-observation weights | bind scale identity in D03b/D02 |
| causal past-only state `s_i` | SCIENTIFICALLY_DISTINCT_TARGET | same raw move can map differently over time; bind state authority and causal cutoff |
| benchmark/excess transform | SCIENTIFICALLY_DISTINCT_TARGET | changes the reference population/claim |

NORM-0/F/P/X remain unapproved. Any normalization that changes `y_ci`, relative
weights, or interpretation is part of the D03b/D02 joint scientific target, not
mere encoding.
