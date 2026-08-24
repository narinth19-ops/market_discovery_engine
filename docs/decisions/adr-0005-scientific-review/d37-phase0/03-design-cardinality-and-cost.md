# Mandatory design cardinality and cost

Status: **RESOLVED BY D37 PHASE 0.1**

The frozen protocol names 14 DGP families, nine support families, supported
counts 24–36, dependence variants and 374 thresholds. It also requires a
“frozen compatible cross-product recorded in the manifest.” No such manifest
exists at the frozen checkpoint.

The documents leave these cardinality facts unresolved:

- which DGP/support/dependence combinations are compatible;
- how “as applicable” maps the six rho values to parameterized DGP IDs;
- whether patterns that coincide at `n=36` remain distinct design instances;
- the exact deterministic phase/orientation inventory; and
- whether joint latent-state designs replace or cross with standalone support
  families.

Inventing those combinations in calibration code would modify scientific
design authority. Therefore exact mandatory design instances and
`M=designs*374` are not currently computable.

## Tight planning bounds, not authority

Interpreting the named parameter variants yields 18 outcome/dependence
parameterizations. Expanding the stated support/count variants yields at most
121 support layouts. A full Cartesian product would therefore contain at most
2,178 design instances and 814,572 design-threshold cells. A minimal covering
pairing could contain as few as 121 instances and 45,254 cells. Neither bound is
the frozen inventory.

At 74,800,000 replications per design, those bounds imply:

| Quantity | Lower planning bound | Upper planning bound |
|---|---:|---:|
| simulated 36-month vectors | 9,050,800,000 | 162,914,400,000 |
| simulated month-score elements | 325,828,800,000 | 5,864,918,400,000 |

Streaming chunks of 100,000 float64 paths require 28.8 MB for one raw
`100000x36` score matrix before work arrays; a practical per-process target
below 100 MB is feasible. One int64 rejection counter per upper-bound threshold
cell is about 6.5 MB, excluding metadata. Raw paths need not be stored.

Vectorization and distributed deterministic shards can preserve scientific
results when each shard identity fixes its stream and aggregation uses exact
integer counts. They change execution cost, not the frozen calculations.

## Phase 0.1 resolution

The compatibility-constrained manifest now contains exactly 1,916 mandatory
designs and 716,584 design-threshold cells. The exact minimum execution is
143,316,800,000 simulated vectors, or 5,159,404,800,000 month-score elements.
The earlier bounds remain historical planning evidence and are superseded by
the Phase 0.1 manifest for execution authority.
