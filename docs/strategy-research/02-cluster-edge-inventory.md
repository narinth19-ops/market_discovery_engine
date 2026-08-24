# Generation-1 cluster edge inventory

## Interpretation boundary

This inventory accounts for all 34 clusters and all 90 canonical patterns in
the frozen 374-candidate S04 cohort. `Contributors` counts significant raw
candidates containing any pattern assigned to the cluster; these counts
overlap because a candidate may contain multiple canonical patterns. `Sources`
counts candidates containing the representative pattern itself.

Every source event has breakout signal direction `+1`, while the historical
outcome generator has economic `trade_direction=-1`. It applies symmetric
1-ATR take-profit/stop-loss barriers for at most 10 XAUUSD one-minute source
bars and records `-1`, `0`, or `+1`, not a close-to-close return. These are
descriptive, selection-affected Generation-1 results, not prospective
confirmation or a trading strategy.

Canonical evidence is reported as `confidence / lift / support reliability`.
Temporal evidence is `median / minimum consistency`; sample support is
`median / minimum sample size` across representative sources.

| Cluster | Patterns | Contributors | Representative pattern | Sources | Consistency | Sample support | Worst mean-r | Canonical evidence |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| CLUSTER_0001 | 11 | 148 | `breakout_strength_bucket=Q3__parkinson_volatility_regime=high__pdl_distance_bucket=above` | 13 | .90 / .70 | 16,637 / 8,695 | .023864 | .492037 / 6.082875 / .583333 |
| CLUSTER_0002 | 6 | 112 | `parkinson_volatility_regime=high__pdh_distance_bucket=below__weekday=Wednesday` | 10 | .85 / .60 | 16,957.5 / 6,057 | .007682 | .339517 / 4.197324 / .565217 |
| CLUSTER_0003 | 4 | 36 | `pdl_distance_bucket=above__session=London__weekday=Wednesday` | 5 | .80 / .70 | 11,288 / 7,517 | .041114 | .187259 / 2.315018 / .333333 |
| CLUSTER_0004 | 3 | 232 | `parkinson_volatility_regime=high__session=Asia` | 45 | .80 / .50 | 11,990 / 459 | -.005355 | .290785 / 3.594872 / .866667 |
| CLUSTER_0005 | 5 | 37 | `breakout_strength_bucket=Q3__range_compression_regime=normal__session=NewYork` | 3 | .90 / .80 | 8,852 / 8,571 | .031491 | .139145 / 1.720203 / .230769 |
| CLUSTER_0006 | 5 | 10 | `parkinson_volatility_regime=high__pdl_distance_bucket=below__session=London` | 2 | .70 / .60 | 15,937 / 662 | .040399 | .129206 / 1.597331 / .285714 |
| CLUSTER_0007 | 1 | 3 | `breakout_strength_bucket=Q3__range_compression_regime=expanded__session=Asia` | 3 | .80 / .70 | 17,258 / 1,199 | .033211 | .216068 / 2.671175 / .230769 |
| CLUSTER_0008 | 5 | 29 | `breakout_strength_bucket=Q2__pdh_distance_bucket=below__weekday=Monday` | 3 | .80 / .70 | 11,336 / 7,756 | .033657 | .200635 / 2.480377 / .285714 |
| CLUSTER_0009 | 4 | 34 | `pdl_distance_bucket=above__session=Asia__weekday=Friday` | 3 | .90 / .80 | 19,439 / 10,395 | .033038 | .187259 / 2.315018 / .333333 |
| CLUSTER_0010 | 5 | 66 | `breakout_strength_bucket=Q3__pdh_distance_bucket=below__range_compression_regime=compressed` | 5 | .90 / .60 | 4,519 / 2,368 | .019081 | .158704 / 1.961996 / .583333 |
| CLUSTER_0011 | 2 | 31 | `breakout_strength_bucket=Q2__session=Asia` | 5 | .90 / .60 | 24,659 / 5,304 | .014904 | .200468 / 2.478311 / .473684 |
| CLUSTER_0012 | 1 | 53 | `breakout_strength_bucket=Q4` | 53 | .80 / .30 | 8,077 / 54 | -.023080 | .031220 / .385966 / .918033 |
| CLUSTER_0013 | 3 | 70 | `pdh_distance_bucket=below__pdl_distance_bucket=above__range_compression_regime=normal` | 9 | .80 / .70 | 34,382 / 16,021 | .012765 | .232356 / 2.872527 / .600000 |
| CLUSTER_0014 | 2 | 22 | `range_compression_regime=compressed__session=Asia` | 3 | .80 / .80 | 4,519 / 3,376 | .005248 | .238056 / 2.942995 / .375000 |
| CLUSTER_0015 | 1 | 34 | `pdh_distance_bucket=above` | 34 | .75 / .50 | 9,100 / 354 | .009698 | .018648 / .230543 / .896907 |
| CLUSTER_0016 | 4 | 211 | `pdh_distance_bucket=below__session=London` | 33 | .80 / .60 | 21,159 / 1,211 | .001163 | .130785 / 1.616850 / .866667 |
| CLUSTER_0017 | 3 | 5 | `parkinson_volatility_regime=high__session=NewYork__weekday=Monday` | 2 | .90 / .90 | 5,672 / 3,319 | .034080 | .120593 / 1.490842 / .333333 |
| CLUSTER_0018 | 1 | 27 | `pdh_distance_bucket=below__session=Asia` | 27 | .80 / .50 | 19,664 / 4,236 | -.005355 | .170785 / 2.111355 / .866667 |
| CLUSTER_0019 | 2 | 53 | `weekday=Wednesday` | 53 | .80 / .60 | 10,125 / 768 | .002883 | .115393 / 1.426566 / .927007 |
| CLUSTER_0020 | 1 | 4 | `range_compression_regime=compressed__session=London` | 4 | .70 / .60 | 17,130 / 3,377 | .006666 | .113056 / 1.397665 / .375000 |
| CLUSTER_0021 | 3 | 195 | `pdl_distance_bucket=above__weekday=Monday` | 27 | .80 / .60 | 10,286 / 4,509 | -.001319 | .120137 / 1.485207 / .846154 |
| CLUSTER_0022 | 1 | 120 | `breakout_strength_bucket=Q3` | 120 | .80 / .50 | 8,922 / 2,071 | .002750 | .103612 / 1.280918 / .967427 |
| CLUSTER_0023 | 1 | 17 | `breakout_strength_bucket=Q2__parkinson_volatility_regime=high` | 17 | .80 / .50 | 15,428 / 232 | .009430 | .160801 / 1.987930 / .836066 |
| CLUSTER_0024 | 2 | 39 | `session=London__weekday=Thursday` | 8 | .75 / .60 | 11,583.5 / 7,105 | .002565 | .082222 / 1.016484 / .545455 |
| CLUSTER_0025 | 2 | 8 | `breakout_strength_bucket=Q1__session=London` | 1 | .90 / .90 | 40,490 / 4,049 | .026402 | .095205 / 1.176981 / .473684 |
| CLUSTER_0026 | 1 | 3 | `breakout_strength_bucket=Q2__session=London` | 3 | .80 / .60 | 24,640 / 15,392 | .015796 | .147836 / 1.827646 / .473684 |
| CLUSTER_0027 | 1 | 13 | `breakout_strength_bucket=Q2__pdl_distance_bucket=above` | 13 | .80 / .50 | 24,640 / 5,297 | .002090 | .128015 / 1.582598 / .836066 |
| CLUSTER_0028 | 1 | 39 | `weekday=Friday` | 39 | .80 / .50 | 8,016 / 2,071 | .009094 | .049700 / .614422 / .927007 |
| CLUSTER_0029 | 2 | 34 | `pdl_distance_bucket=below` | 34 | .70 / .50 | 6,103.5 / 2,071 | .002750 | .049576 / .612892 / .896907 |
| CLUSTER_0030 | 1 | 104 | `range_compression_regime=expanded` | 104 | .80 / .30 | 9,093.5 / 232 | -.016314 | .051471 / .636315 / .971098 |
| CLUSTER_0031 | 1 | 49 | `session=NewYork` | 49 | .80 / .40 | 8,025 / 2,875 | .008258 | .054714 / .676404 / .937888 |
| CLUSTER_0032 | 3 | 5 | `pdh_distance_bucket=below__pdl_distance_bucket=below__session=NewYork` | 2 | .65 / .50 | 7,180.5 / 6,045 | .014121 | .129206 / 1.597331 / .285714 |
| CLUSTER_0033 | 1 | 101 | `range_compression_regime=normal` | 101 | .70 / .30 | 10,127 / 54 | -.023080 | .057251 / .707775 / .971098 |
| CLUSTER_0034 | 1 | 42 | `weekday=Tuesday` | 42 | .70 / .50 | 7,920 / 253 | -.005355 | .035101 / .433946 / .927007 |

The inventory preserves every existing cluster. Priority status is assigned
only by the separately documented gate and does not alter this accounting.
