# Priority strategy-research shortlist

## Boundary and common evidence contract

Nine of 34 representative edges pass every declared triage gate. This is an
ordered research queue, not a combined-score ranking, trading rule, or claim of
profitability. Ordering follows the gate dimensions and then descriptive
strength; it does not change the status of the underlying evidence.

For every entry:

- condition is the conjunction of the tokens in its canonical pattern;
- source-event direction is `+1`, but frozen economic outcome direction is
  short (`trade_direction=-1`);
- observed property is positive conditional mean triple-barrier R outcome in
  `{-1, 0, +1}` under symmetric 1-ATR barriers;
- maximum outcome horizon is 10 XAUUSD one-minute source bars;
- evidence status is `GENERATION_1_EXPLORATORY_VALIDATED` and
  `NOT_PROSPECTIVE_CONFIRMED`;
- exact source candidates are recovered from S02 by filtering
  `canonical_pattern` to the recorded pattern and joining the S04 significant
  cohort; the recorded hash is SHA-256 of compact canonical JSON for that
  sorted candidate list;
- the edge is an existing cluster representative, so other members remain
  redundancy context rather than separate priority hypotheses;
- canonical parent evidence is descriptive. HP-LOPO has no cohort comparison
  with q<=.05, so no added raw dimension receives multiplicity-adjusted
  incremental or causal attribution;
- known risks include selection effects, overlapping lineage, unmodelled costs
  and execution, and absence of prospective confirmation.

Summary metrics use representative sources: consistency and sample are
`median / minimum`; mean-r is the worst source; effect is median S04 effect;
q is the minimum S04 adjusted p-value; canonical values are
`confidence / lift / support reliability`.

| Priority | Edge | Cluster | Representative condition | Sources | Consistency | Sample | Worst mean-r | Median mean-r | Median effect | Min q | Canonical evidence |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | EDGE_G1_0001 | CLUSTER_0001 | `breakout_strength_bucket=Q3__parkinson_volatility_regime=high__pdl_distance_bucket=above` | 13 | .90 / .70 | 16,637 / 8,695 | .023864 | .031652 | .027118 | 5.112e-10 | .492037 / 6.082875 / .583333 |
| 2 | EDGE_G1_0013 | CLUSTER_0013 | `pdh_distance_bucket=below__pdl_distance_bucket=above__range_compression_regime=normal` | 9 | .80 / .70 | 34,382 / 16,021 | .012765 | .020463 | .021212 | 3.069e-08 | .232356 / 2.872527 / .600000 |
| 3 | EDGE_G1_0002 | CLUSTER_0002 | `parkinson_volatility_regime=high__pdh_distance_bucket=below__weekday=Wednesday` | 10 | .85 / .60 | 16,957.5 / 6,057 | .007682 | .025345 | .025307 | 3.067e-06 | .339517 / 4.197324 / .565217 |
| 4 | EDGE_G1_0016 | CLUSTER_0016 | `pdh_distance_bucket=below__session=London` | 33 | .80 / .60 | 21,159 / 1,211 | .001163 | .031595 | .025217 | 3.350e-07 | .130785 / 1.616850 / .866667 |
| 5 | EDGE_G1_0019 | CLUSTER_0019 | `weekday=Wednesday` | 53 | .80 / .60 | 10,125 / 768 | .002883 | .032811 | .030431 | 2.424e-06 | .115393 / 1.426566 / .927007 |
| 6 | EDGE_G1_0024 | CLUSTER_0024 | `session=London__weekday=Thursday` | 8 | .75 / .60 | 11,583.5 / 7,105 | .002565 | .040833 | .026812 | 9.475e-05 | .082222 / 1.016484 / .545455 |
| 7 | EDGE_G1_0027 | CLUSTER_0027 | `breakout_strength_bucket=Q2__pdl_distance_bucket=above` | 13 | .80 / .50 | 24,640 / 5,297 | .002090 | .015688 | .017008 | 8.064e-04 | .128015 / 1.582598 / .836066 |
| 8 | EDGE_G1_0023 | CLUSTER_0023 | `breakout_strength_bucket=Q2__parkinson_volatility_regime=high` | 17 | .80 / .50 | 15,428 / 232 | .009430 | .021120 | .020416 | 8.064e-04 | .160801 / 1.987930 / .836066 |
| 9 | EDGE_G1_0022 | CLUSTER_0022 | `breakout_strength_bucket=Q3` | 120 | .80 / .50 | 8,922 / 2,071 | .002750 | .032485 | .030994 | 5.112e-10 | .103612 / 1.280918 / .967427 |

## Lineage and research rationale

### 1. EDGE_G1_0001

- Source set: 13 candidates;
  `sha256:f52dc1efd7dd9841161fcba57639043fdcc0352ef0883da0a809bdc427e148c9`.
- Canonical parent: `parkinson_volatility_regime=high__pdl_distance_bucket=above`;
  canonical review labels the representative an incremental improvement.
- Why advance: strongest canonical lift and confidence in the shortlist, with
  positive worst-source mean-r and distributed temporal/sample support.

### 2. EDGE_G1_0013

- Source set: 9 candidates;
  `sha256:546c30b02c1d38fdebd3b10b193840dee19b8248ccd346c209eda0786f2aa3b6`.
- Canonical parent: `pdh_distance_bucket=below__pdl_distance_bucket=above`;
  canonical review labels the representative an incremental improvement.
- Why advance: highest median and minimum sample support, stable positive
  worst-source mean-r, and canonical lift comfortably above one.

### 3. EDGE_G1_0002

- Source set: 10 candidates;
  `sha256:214c040140d65d7f153831759a5ad72f23a3b6e2be7c361b6d6ac58d40060e35`.
- Canonical parent: `parkinson_volatility_regime=high__pdh_distance_bucket=below`;
  canonical review labels the representative an incremental improvement.
- Why advance: strong canonical lift, .85 median consistency, and ten source
  candidates with a positive worst-source historical outcome.

### 4. EDGE_G1_0016

- Source set: 33 candidates;
  `sha256:261e02fd8c81d8129c07c0fa0dce5f02c903bd679a9c574923a4c66913595514`.
- Canonical parent: `pdh_distance_bucket=below`; canonical review labels the
  representative an incremental improvement.
- Why advance: broad source coverage and high support reliability. The low
  minimum sample and small worst-source mean-r require explicit robustness work.

### 5. EDGE_G1_0019

- Source set: 53 candidates;
  `sha256:024dc0694767e0fc5629b64ebdb953a40f50ebad6827362973327918063fa151`.
- Canonical parent: none; this is a root pattern.
- Why advance: simple one-token hypothesis with very broad and reliable
  support, positive worst-source mean-r, and no need to attribute child tokens.

### 6. EDGE_G1_0024

- Source set: 8 candidates;
  `sha256:8b93871a30fb0d1c376e58bb2839baf6a03fc68376bbb74e88daa775d6079754`.
- Canonical parent: `session=London`; canonical review labels the representative
  an incremental improvement.
- Why advance: large descriptive median outcome/effect and adequate distributed
  samples, while lift only marginally above one makes fragility a priority.

### 7. EDGE_G1_0027

- Source set: 13 candidates;
  `sha256:c5f231fb7c1215feca1e0d49caacf7e0b1bc8f08e654a3d5848f15e9e46a3570`.
- Canonical parent: `pdl_distance_bucket=above`; canonical review labels the
  representative an incremental improvement.
- Why advance: strong sample support and support reliability with a compact
  two-token condition; the small worst-source mean-r is a robustness risk.

### 8. EDGE_G1_0023

- Source set: 17 candidates;
  `sha256:23c3b05004d6d03b513a882646a025589a28fb12850f22a92ac63cf996c27a3d`.
- Canonical parent: `parkinson_volatility_regime=high`; canonical review labels
  the representative an incremental improvement.
- Why advance: canonical lift near two, reliable support, and positive
  worst-source mean-r despite one very small source sample.

### 9. EDGE_G1_0022

- Source set: 120 candidates;
  `sha256:a03c400603db5653a0b4396159032c9585ecebe8378a5e3ec0694bcdac5cbdc6`.
- Canonical parent: none; this is a root pattern.
- Why advance: simplest broadest-supported condition in the shortlist, with
  positive worst-source mean-r. Modest lift makes economic testing essential.

## Next milestone

The next Track A milestone is edge-to-strategy translation: specify falsifiable
execution hypotheses and cost/robustness test plans without optimizing them in
this triage record. The next Track B milestone remains preregistration of the
R1/R2 D37 remediation bakeoff; this shortlist does not amend that contract.
