# Exact design cardinality

```text
mandatory design instances D = 1,916
Holm thresholds J = 374
mandatory design-threshold cells M = D*J = 716,584
```

The simultaneous exact-binomial confidence level is exactly

```text
1 - 0.01/M
= 1 - 1/71,658,400
= 71,658,399/71,658,400
```

The current binary64 materialization is `0.9999999860449019`; D07 later owns
canonical numeric representation.

Every mandatory design binds the frozen minimum:

```text
B_extreme = 74,800,000.
```

The exact minimum Level-2 replication requirement is

```text
1,916 * 74,800,000 = 143,316,800,000
```

36-month score elements:

```text
143,316,800,000 * 36 = 5,159,404,800,000.
```

All 1,916 design IDs and identities are unique, every row is mandatory, and
all N1–N14, S1–S9 and supported counts 24–36 are represented.

## Frozen Level-1 sentinels

1. `d37v1-n01-p01-s01-c36-v01` — IID Gaussian/full support
2. `d37v1-n04-p03-s02-c24-v01` — positive AR dependence
3. `d37v1-n05-p01-s02-c24-v01` — negative AR dependence
4. `d37v1-n03-p01-s02-c24-v01` — heavy-tail boundary
5. `d37v1-n07-p01-s02-c24-v01` — heteroskedasticity
6. `d37v1-n08-p01-s02-c24-v01` — GARCH volatility clustering
7. `d37v1-n01-p01-s03-c24-v01` — clustered support gaps
8. `d37v1-n01-p01-s09-c24-v01` — exact 24-month boundary
9. `d37v1-n10-p01-s06-c24-v01` — latent support/state dependence
10. `d37v1-n11-p01-s02-c24-v01` — near-degenerate variance

Sentinel success has no D37 acceptance meaning; sentinel failure may stop
diagnostic work for remediation.
