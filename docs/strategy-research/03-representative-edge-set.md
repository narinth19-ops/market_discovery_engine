# Generation-1 representative edge set

## Reduction decision

The frozen evidence contains 34 existing clusters, so this phase retains one
canonical representative per cluster: 374 raw candidates become 34 edge
hypotheses. Although an earlier planning range contemplated 10–30 edges,
forcing that range would require new clustering or subjective merging without
authority. The complete 34-edge set is therefore the smallest faithful
cluster-level representation.

Each lineage identity is SHA-256 of canonical compact JSON for the sorted list
of significant source candidates containing that representative. Exact members
are reconstructed by filtering S02 lineage on the representative pattern and
joining to the S04 significant cohort.

| Edge | Cluster | Canonical representative | Sources | Source-set identity | Selection basis |
|---|---|---|---:|---|---|
| EDGE_G1_0001 | CLUSTER_0001 | `breakout_strength_bucket=Q3__parkinson_volatility_regime=high__pdl_distance_bucket=above` | 13 | `sha256:f52dc1efd7dd9841161fcba57639043fdcc0352ef0883da0a809bdc427e148c9` | Existing representative; canonical incremental improvement |
| EDGE_G1_0002 | CLUSTER_0002 | `parkinson_volatility_regime=high__pdh_distance_bucket=below__weekday=Wednesday` | 10 | `sha256:214c040140d65d7f153831759a5ad72f23a3b6e2be7c361b6d6ac58d40060e35` | Existing representative; canonical incremental improvement |
| EDGE_G1_0003 | CLUSTER_0003 | `pdl_distance_bucket=above__session=London__weekday=Wednesday` | 5 | `sha256:6f2f9ad6ba90fe135cf8b166ed5700dcdceda8b03efc0fc49135f000439da768` | Existing representative; canonical incremental improvement |
| EDGE_G1_0004 | CLUSTER_0004 | `parkinson_volatility_regime=high__session=Asia` | 45 | `sha256:c8deeb99e5785b8f359663f2ca3b1616cd7e11e6b3e8aa89aa166149f85ece7f` | Existing representative; canonical incremental improvement |
| EDGE_G1_0005 | CLUSTER_0005 | `breakout_strength_bucket=Q3__range_compression_regime=normal__session=NewYork` | 3 | `sha256:66ddaf7ee923592fdd0c86402b8c37b75007eec51b40f934fe9d9f108f23546d` | Existing representative; canonical incremental improvement |
| EDGE_G1_0006 | CLUSTER_0006 | `parkinson_volatility_regime=high__pdl_distance_bucket=below__session=London` | 2 | `sha256:e8f2d90c5a8e3c83fca5a281c04b02e3020d69fd10900dfd911a65922dae3b57` | Existing representative; canonical incremental improvement |
| EDGE_G1_0007 | CLUSTER_0007 | `breakout_strength_bucket=Q3__range_compression_regime=expanded__session=Asia` | 3 | `sha256:9e9c6052630c7ba7d751100b8395103ee70d8828245ecb33ed2e38af99e274f5` | Existing representative; canonical incremental improvement |
| EDGE_G1_0008 | CLUSTER_0008 | `breakout_strength_bucket=Q2__pdh_distance_bucket=below__weekday=Monday` | 3 | `sha256:9e6011296122069ab35855df8843c59e41de0c61495508f05244766df20cb230` | Existing representative; canonical incremental improvement |
| EDGE_G1_0009 | CLUSTER_0009 | `pdl_distance_bucket=above__session=Asia__weekday=Friday` | 3 | `sha256:dbad6fce6b7dafb3f8fd6ea051627bbf7222428d9887a421d87dff3026cbd3a3` | Existing representative; canonical incremental improvement |
| EDGE_G1_0010 | CLUSTER_0010 | `breakout_strength_bucket=Q3__pdh_distance_bucket=below__range_compression_regime=compressed` | 5 | `sha256:194fdda980f89b3e8fb5b3b1691f0ae0f925f0c09a4c646ac6e6c83f823e9985` | Existing representative; canonical incremental improvement |
| EDGE_G1_0011 | CLUSTER_0011 | `breakout_strength_bucket=Q2__session=Asia` | 5 | `sha256:e5abf94397f32b6b9b8e5b0fe86589999a31e889d37db0c9df6687504ae45b41` | Existing representative; canonical incremental improvement |
| EDGE_G1_0012 | CLUSTER_0012 | `breakout_strength_bucket=Q4` | 53 | `sha256:f823b1480127558887b982ed6b8723d6a5bba7c571b5e8b4f05e895c4ea2857d` | Existing representative; root pattern |
| EDGE_G1_0013 | CLUSTER_0013 | `pdh_distance_bucket=below__pdl_distance_bucket=above__range_compression_regime=normal` | 9 | `sha256:546c30b02c1d38fdebd3b10b193840dee19b8248ccd346c209eda0786f2aa3b6` | Existing representative; canonical incremental improvement |
| EDGE_G1_0014 | CLUSTER_0014 | `range_compression_regime=compressed__session=Asia` | 3 | `sha256:05db34524675179ddfb1d4393d2e99faa8a9a193c0d8a6ab4aa73613472cb5c6` | Existing representative; canonical incremental improvement |
| EDGE_G1_0015 | CLUSTER_0015 | `pdh_distance_bucket=above` | 34 | `sha256:6df5c1955ae37c2a9f4c4fef7ce6715b3e979598c7a2aa23c1ffc3f576f67adf` | Existing representative; root pattern |
| EDGE_G1_0016 | CLUSTER_0016 | `pdh_distance_bucket=below__session=London` | 33 | `sha256:261e02fd8c81d8129c07c0fa0dce5f02c903bd679a9c574923a4c66913595514` | Existing representative; canonical incremental improvement |
| EDGE_G1_0017 | CLUSTER_0017 | `parkinson_volatility_regime=high__session=NewYork__weekday=Monday` | 2 | `sha256:2c6bf412c71ec02069a7614df12c0b06ab6af04749856f2db129a7f150d9d038` | Existing representative; canonical incremental improvement |
| EDGE_G1_0018 | CLUSTER_0018 | `pdh_distance_bucket=below__session=Asia` | 27 | `sha256:fdd1f605a342d90e84484dc420a1739ce81f892597c19f96f11ed6a37c852648` | Existing representative; canonical incremental improvement |
| EDGE_G1_0019 | CLUSTER_0019 | `weekday=Wednesday` | 53 | `sha256:024dc0694767e0fc5629b64ebdb953a40f50ebad6827362973327918063fa151` | Existing representative; root pattern |
| EDGE_G1_0020 | CLUSTER_0020 | `range_compression_regime=compressed__session=London` | 4 | `sha256:f96f2229c232c11792fc9e1f347a2e625fff545af7deac18126eeaaaf0cf58bb` | Existing representative; canonical incremental improvement |
| EDGE_G1_0021 | CLUSTER_0021 | `pdl_distance_bucket=above__weekday=Monday` | 27 | `sha256:1246722929a68a042680972f5ef02b1e2d25dfeffc2a57756e85ee0b98ea0d72` | Existing representative; canonical incremental improvement |
| EDGE_G1_0022 | CLUSTER_0022 | `breakout_strength_bucket=Q3` | 120 | `sha256:a03c400603db5653a0b4396159032c9585ecebe8378a5e3ec0694bcdac5cbdc6` | Existing representative; root pattern |
| EDGE_G1_0023 | CLUSTER_0023 | `breakout_strength_bucket=Q2__parkinson_volatility_regime=high` | 17 | `sha256:23c3b05004d6d03b513a882646a025589a28fb12850f22a92ac63cf996c27a3d` | Existing representative; canonical incremental improvement |
| EDGE_G1_0024 | CLUSTER_0024 | `session=London__weekday=Thursday` | 8 | `sha256:8b93871a30fb0d1c376e58bb2839baf6a03fc68376bbb74e88daa775d6079754` | Existing representative; canonical incremental improvement |
| EDGE_G1_0025 | CLUSTER_0025 | `breakout_strength_bucket=Q1__session=London` | 1 | `sha256:67794591aeae393af1431b7d6f6c5c0c879cfccd28db0bf855f48fc50b9aa0ef` | Existing representative; canonical incremental improvement |
| EDGE_G1_0026 | CLUSTER_0026 | `breakout_strength_bucket=Q2__session=London` | 3 | `sha256:9b494b6dc00adbb909d958186445f50fd2ad284de9eb35a58fa7ed732773071b` | Existing representative; canonical incremental improvement |
| EDGE_G1_0027 | CLUSTER_0027 | `breakout_strength_bucket=Q2__pdl_distance_bucket=above` | 13 | `sha256:c5f231fb7c1215feca1e0d49caacf7e0b1bc8f08e654a3d5848f15e9e46a3570` | Existing representative; canonical incremental improvement |
| EDGE_G1_0028 | CLUSTER_0028 | `weekday=Friday` | 39 | `sha256:1058e01ac1497502576297954d279fe59e0d9a72e620b214accd1582723992ac` | Existing representative; root pattern |
| EDGE_G1_0029 | CLUSTER_0029 | `pdl_distance_bucket=below` | 34 | `sha256:6a0dc96615566fd67ad126353896905aedc6845fab385d89c8717d47ef91e4db` | Existing representative; root pattern |
| EDGE_G1_0030 | CLUSTER_0030 | `range_compression_regime=expanded` | 104 | `sha256:0fe6c9f081f9670ef2859cf6210613d9781df9a74c6675938663293fb55bff0c` | Existing representative; root pattern |
| EDGE_G1_0031 | CLUSTER_0031 | `session=NewYork` | 49 | `sha256:873846d489a695906fdd9da0ab6017e218fc6d7c72aeec5f6fc29b94ab0b852b` | Existing representative; root pattern |
| EDGE_G1_0032 | CLUSTER_0032 | `pdh_distance_bucket=below__pdl_distance_bucket=below__session=NewYork` | 2 | `sha256:982d79cb183e4a66fedf76112619f2baed8c004348b1e3668e461a2d506fe974` | Existing representative; canonical incremental improvement |
| EDGE_G1_0033 | CLUSTER_0033 | `range_compression_regime=normal` | 101 | `sha256:82bb4310d3801d1cd1128738e30c4125977fc7c65bdbf457490e25cb0ef71f9c` | Existing representative; root pattern |
| EDGE_G1_0034 | CLUSTER_0034 | `weekday=Tuesday` | 42 | `sha256:4ce34d77b64279680cd52411e296bdfadfc1b70fd3837d11ff91c9d501568c6f` | Existing representative; root pattern |

Representation is not endorsement. Only edges satisfying the declared
priority gates enter the initial edge-to-strategy translation shortlist.
