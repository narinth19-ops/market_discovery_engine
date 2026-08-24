# D06 Across-Month Weighting Review Packet

For illustration with monthly arithmetic means:

```text
A = (1/|S_c|) sum_m z_cm
B = sum_m n_cm z_cm / sum_m n_cm
```

`A != B` generally when `n_cm` varies. A targets a typical supported month; B
targets a typical eligible observation.

| D06 population | Coherent target families | Scientific consequence |
|---|---|---|
| equal supported months | all `*-M` variants | month is the population unit; support conditioning is constitutive |
| occurrence-weighted / pooled | all `*-O` variants | high-occurrence months receive more population mass |
| explicit other weights | only a fully identified target | weights define a different estimand and require causal authority |
| sign-balance weighting | all `*-S` variants with stated month/occurrence population | sign rather than magnitude is target; weighting still constitutive |

D06 cannot be selected later without changing `theta_c`. No weighting is selected.
