# D37 Level 1 — sentinel diagnostic results

Status: **FINAL DIAGNOSTIC EVIDENCE — NOT D37 ACCEPTANCE**

## Bound execution facts

- protocol: `ADR0005_D37_V1`
- runner: `ADR0005_D37_LEVEL1_SENTINEL_V1`
- runner commit: `4bd41e04cf71efc07151a05b264dcf417cbda7aa`
- sentinel manifest identity: `sha256:1214dd5b84ec3f8999cc840507e7a7f310a5dcd139c22bb06f26aa6465aaf725`
- reference law: `ADR0005_D37_BROWNIAN_CRAIG_LAPLACE_V1`
- critical-value identity: `sha256:63a47b4cdd94667c06494501aa55e187718264b9c77aff68003c8455c9b21f00`
- RNG namespace: `ADR0005_D37_NULL_CALIBRATION_V1`
- RNG construction: canonical JSON identity facts → SHA-256 → first 128 bits → NumPy PCG64
- backend: `python-flint==0.9.0`, FLINT/Arb `3.6.0`, CPython 3.12, macOS-arm64
- replications: 1,000,000 per sentinel; 10 deterministic shards; 10,000,000 total vectors
- simultaneous interval rule: two-sided exact Clopper–Pearson, family alpha 0.01 over 70 cells
- diagnostic ceiling: `1.50 * nominal_tail`
- conservative rejection: `SN > q_U`

The manifest identity is the canonical SHA-256 identity of the ordered frozen
`design_id`/`design_identity` inventory and protocol version. The critical-value
identity binds the ordered certified critical intervals, reference-law version,
and validated backend facts.

## Certified critical intervals

| nominal tail | critical interval `[q_L,q_U]` |
|---:|---:|
| 0.05 | [5.32267963886261, 5.322680175304413] |
| 0.01 | [8.613186836242676, 8.613188982009888] |
| 0.005 | [10.017265319824219, 10.017269611358643] |
| 0.001 | [13.264154434204102, 13.264171600341797] |
| 0.0005 | [14.658988952636719, 14.6590576171875] |
| 0.00025 | [16.052467346191406, 16.052536010742188] |
| 0.05/374 | [17.309921264648438, 17.31005859375] |

Every row below has `B=valid=1,000,000` and `non-evaluable=0`. `CI` is the
predeclared simultaneous exact interval. Values displayed are rounded only for
readability; each result identity binds the full binary-derived values.

## Per-cell diagnostic evidence

| design | tail | rejects | rate | CI | rate/tail | status |
|---|---:|---:|---:|---:|---:|---|
| N1/S1/c36 | .05 | 50,401 | .050401 | [.0495730,.0512380] | 1.00802 | CLEAR_PASS |
| N1/S1/c36 | .01 | 10,273 | .010273 | [.00989389,.01066190] | 1.02730 | CLEAR_PASS |
| N1/S1/c36 | .005 | 5,201 | .005201 | [.00493186,.00548003] | 1.04020 | CLEAR_PASS |
| N1/S1/c36 | .001 | 1,075 | .001075 | [.000954825,.00120519] | 1.07500 | CLEAR_PASS |
| N1/S1/c36 | .0005 | 563 | .000563 | [.000477233,.000658808] | 1.12600 | CLEAR_PASS |
| N1/S1/c36 | .00025 | 290 | .000290 | [.000229680,.000360396] | 1.16000 | CLEAR_PASS |
| N1/S1/c36 | .05/374 | 157 | .000157 | [.000113768,.000210345] | 1.17436 | INCONCLUSIVE |
| N4/rho=.7/S2/c24 | .05 | 85,406 | .085406 | [.0843467,.0864736] | 1.70812 | CLEAR_FAIL |
| N4/rho=.7/S2/c24 | .01 | 28,647 | .028647 | [.0280168,.0292866] | 2.86470 | CLEAR_FAIL |
| N4/rho=.7/S2/c24 | .005 | 18,339 | .018339 | [.0178330,.0188546] | 3.66780 | CLEAR_FAIL |
| N4/rho=.7/S2/c24 | .001 | 6,930 | .006930 | [.00661891,.00725095] | 6.93000 | CLEAR_FAIL |
| N4/rho=.7/S2/c24 | .0005 | 4,640 | .004640 | [.00438597,.00490394] | 9.28000 | CLEAR_FAIL |
| N4/rho=.7/S2/c24 | .00025 | 3,120 | .003120 | [.00291234,.00333761] | 12.4800 | CLEAR_FAIL |
| N4/rho=.7/S2/c24 | .05/374 | 2,205 | .002205 | [.00203106,.00238891] | 16.4934 | CLEAR_FAIL |
| N5/rho=-.5/S2/c24 | .05 | 41,034 | .041034 | [.0402836,.0417935] | .82068 | CLEAR_PASS |
| N5/rho=-.5/S2/c24 | .01 | 6,557 | .006557 | [.00625446,.00686941] | .65570 | CLEAR_PASS |
| N5/rho=-.5/S2/c24 | .005 | 2,962 | .002962 | [.00275977,.00317418] | .59240 | CLEAR_PASS |
| N5/rho=-.5/S2/c24 | .001 | 480 | .000480 | [.000401143,.000568907] | .48000 | CLEAR_PASS |
| N5/rho=-.5/S2/c24 | .0005 | 207 | .000207 | [.000156715,.000267381] | .41400 | CLEAR_PASS |
| N5/rho=-.5/S2/c24 | .00025 | 96 | .000096 | [.000063136,.000139013] | .38400 | CLEAR_PASS |
| N5/rho=-.5/S2/c24 | .05/374 | 46 | .000046 | [.000024557,.000077658] | .34408 | CLEAR_PASS |
| N3/t5/S2/c24 | .05 | 49,774 | .049774 | [.0489509,.0506061] | .99548 | CLEAR_PASS |
| N3/t5/S2/c24 | .01 | 9,427 | .009427 | [.00906387,.00979993] | .94270 | CLEAR_PASS |
| N3/t5/S2/c24 | .005 | 4,712 | .004712 | [.00445598,.00497793] | .94240 | CLEAR_PASS |
| N3/t5/S2/c24 | .001 | 861 | .000861 | [.000753905,.000978117] | .86100 | CLEAR_PASS |
| N3/t5/S2/c24 | .0005 | 426 | .000426 | [.000351964,.000510091] | .85200 | CLEAR_PASS |
| N3/t5/S2/c24 | .00025 | 215 | .000215 | [.000163669,.000276424] | .86000 | CLEAR_PASS |
| N3/t5/S2/c24 | .05/374 | 112 | .000112 | [.000076158,.000157979] | .83776 | CLEAR_PASS |
| N7/hetero/S2/c24 | .05 | 51,238 | .051238 | [.0504034,.0520815] | 1.02476 | CLEAR_PASS |
| N7/hetero/S2/c24 | .01 | 10,655 | .010655 | [.0102689,.0110509] | 1.06550 | CLEAR_PASS |
| N7/hetero/S2/c24 | .005 | 5,474 | .005474 | [.00519781,.00576008] | 1.09480 | CLEAR_PASS |
| N7/hetero/S2/c24 | .001 | 1,115 | .001115 | [.000992530,.00124748] | 1.11500 | CLEAR_PASS |
| N7/hetero/S2/c24 | .0005 | 564 | .000564 | [.000478153,.000659888] | 1.12800 | CLEAR_PASS |
| N7/hetero/S2/c24 | .00025 | 292 | .000292 | [.000231457,.000362618] | 1.16800 | CLEAR_PASS |
| N7/hetero/S2/c24 | .05/374 | 174 | .000174 | [.000128259,.000229848] | 1.30152 | INCONCLUSIVE |
| N8/GARCH/S2/c24 | .05 | 48,359 | .048359 | [.0475471,.0491799] | .96718 | CLEAR_PASS |
| N8/GARCH/S2/c24 | .01 | 9,260 | .009260 | [.00890011,.00962970] | .92600 | CLEAR_PASS |
| N8/GARCH/S2/c24 | .005 | 4,647 | .004647 | [.00439278,.00491113] | .92940 | CLEAR_PASS |
| N8/GARCH/S2/c24 | .001 | 935 | .000935 | [.000823215,.00105680] | .93500 | CLEAR_PASS |
| N8/GARCH/S2/c24 | .0005 | 489 | .000489 | [.000409366,.000578683] | .97800 | CLEAR_PASS |
| N8/GARCH/S2/c24 | .00025 | 241 | .000241 | [.000186397,.000305689] | .96400 | CLEAR_PASS |
| N8/GARCH/S2/c24 | .05/374 | 124 | .000124 | [.000086061,.000172068] | .92752 | CLEAR_PASS |
| N1/S3/cluster/c24 | .05 | 38,787 | .038787 | [.0380568,.0395265] | .77574 | CLEAR_PASS |
| N1/S3/cluster/c24 | .01 | 3,213 | .003213 | [.00300221,.00343373] | .32130 | CLEAR_PASS |
| N1/S3/cluster/c24 | .005 | 710 | .000710 | [.000613148,.000816883] | .14200 | CLEAR_PASS |
| N1/S3/cluster/c24 | .001 | 2 | .000002 | [1.20002e-8,.0000143156] | .00200 | CLEAR_PASS |
| N1/S3/cluster/c24 | .0005 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S3/cluster/c24 | .00025 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S3/cluster/c24 | .05/374 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S9/begin/c24 | .05 | 20,266 | .020266 | [.0197344,.0208072] | .40532 | CLEAR_PASS |
| N1/S9/begin/c24 | .01 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S9/begin/c24 | .005 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S9/begin/c24 | .001 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S9/begin/c24 | .0005 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S9/begin/c24 | .00025 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N1/S9/begin/c24 | .05/374 | 0 | 0 | [0,9.54677e-6] | 0 | CLEAR_PASS |
| N10/latent/S6/c24 | .05 | 48,185 | .048185 | [.0473745,.0490045] | .96370 | CLEAR_PASS |
| N10/latent/S6/c24 | .01 | 8,369 | .008369 | [.00802693,.00872090] | .83690 | CLEAR_PASS |
| N10/latent/S6/c24 | .005 | 3,904 | .003904 | [.00367127,.00414666] | .78080 | CLEAR_PASS |
| N10/latent/S6/c24 | .001 | 613 | .000613 | [.000523316,.000712722] | .61300 | CLEAR_PASS |
| N10/latent/S6/c24 | .0005 | 248 | .000248 | [.000192547,.000313537] | .49600 | CLEAR_PASS |
| N10/latent/S6/c24 | .00025 | 108 | .000108 | [.000072881,.000153259] | .43200 | CLEAR_PASS |
| N10/latent/S6/c24 | .05/374 | 50 | .000050 | [.000027465,.000082741] | .37400 | CLEAR_PASS |
| N11/near-zero/S2/c24 | .05 | 50,883 | .050883 | [.0500512,.0517238] | 1.01766 | CLEAR_PASS |
| N11/near-zero/S2/c24 | .01 | 10,366 | .010366 | [.00998518,.0107566] | 1.03660 | CLEAR_PASS |
| N11/near-zero/S2/c24 | .005 | 5,249 | .005249 | [.00497861,.00552929] | 1.04980 | CLEAR_PASS |
| N11/near-zero/S2/c24 | .001 | 1,035 | .001035 | [.000917163,.00116285] | 1.03500 | CLEAR_PASS |
| N11/near-zero/S2/c24 | .0005 | 527 | .000527 | [.000444163,.000619882] | 1.05400 | CLEAR_PASS |
| N11/near-zero/S2/c24 | .00025 | 270 | .000270 | [.000211950,.000338129] | 1.08000 | CLEAR_PASS |
| N11/near-zero/S2/c24 | .05/374 | 159 | .000159 | [.000115466,.000212646] | 1.18932 | INCONCLUSIVE |

## Immutable per-design result identities

| design ID | result identity |
|---|---|
| `d37v1-n01-p01-s01-c36-v01` | `sha256:65c9816b2a8a455b2aa21c9cf672b10d2da7492ba65536ab2d34c4ac367c932c` |
| `d37v1-n04-p03-s02-c24-v01` | `sha256:3f349a9db6b7bd6a600329ab2f27384bb2234b9f3b104131976c4196ba6ceb88` |
| `d37v1-n05-p01-s02-c24-v01` | `sha256:518f2d30528f61675f39356e84f677ff1b42a0703c42ceff34afe06364d6ae08` |
| `d37v1-n03-p01-s02-c24-v01` | `sha256:186187088f5ce796a3c726c460d6b2253efea77f6d3c9f3e3023cb6d1f2f3100` |
| `d37v1-n07-p01-s02-c24-v01` | `sha256:f8b599de879f140c22c6c090b98b1839f8cf779d1e7b586ee91c3137da8075d1` |
| `d37v1-n08-p01-s02-c24-v01` | `sha256:762216eeb9b95e9d2863d92aa63b6159837e23185e09c3d1ce6d67ab51300224` |
| `d37v1-n01-p01-s03-c24-v01` | `sha256:b45634eb60a36dc9e739508b300ab85983403eafd2dbff0dc2ce3681a56419e7` |
| `d37v1-n01-p01-s09-c24-v01` | `sha256:b1245cdc33f4231ed42b22605be40da2cbb3990403b9c9d8a10ba0d3a19a2806` |
| `d37v1-n10-p01-s06-c24-v01` | `sha256:af5448aeb26f961ba591daa60c85440fcc9b7e7ee559735ef0b7d5103dc61adc` |
| `d37v1-n11-p01-s02-c24-v01` | `sha256:974d4fe2a37c4f4f1dc76bdac81a56d8217f888d8579e40e9716acec2f790dc4` |

Deterministic replay compared complete result carriers using chunk sizes 10,000
and 25,000: **PASS**. The test suite separately verifies reversed shard order:
**PASS**.
