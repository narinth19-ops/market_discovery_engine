# D05 Within-Month Aggregation Review Packet

For valid observation multiset `M_cm`, D05 defines `z_cm = g(M_cm)`.

| Functional | Population quantity | Robustness / count interaction | Continuity and target effect |
|---|---|---|---|
| arithmetic mean | average observation magnitude in month | sensitive to extremes; each observation equal within month | closest to historical mean arithmetic but month layer is new; changes `theta` relative to other `g` |
| median | conditional 0.5 quantile | robust to magnitude outliers; weak response to counts beyond order | new target, not “robust mean” |
| trimmed/robust location | explicitly trimmed or M-estimated location | rule and minimum count constitutive | new target unless exact historical authority exists |
| other justified functional | complete mathematical functional | must state count, zero, ties, and bounds | admissible only when claim identifies it |

VALID_ZERO enters `g`; UNAVAILABLE/INVALID never become zero. Missing records
and support are governed by D17/D25 and the joint population interpretation.
D05 is `PART_OF_ESTIMAND_DEFINITION`, not implementation, whenever changing
`g` changes `z_cm` and `theta_c`. No functional is selected.
