# Phase 2B Failed-Run Preservation Record

Status: `PRESERVED — INVESTIGATION ONLY`

Recorded at: `2026-08-24T06:53:45Z`

## Frozen authority

- Repository HEAD: `28aa7817f4d87c8b3c192f0d04b554fa0d039207`
- Pre-execution run identity: `sha256:85cdea51b5166ddd9fd250aa31b563ed6e87084fccc47cea6b51e770d9ac1efe`
- Execution contract identity: `sha256:5416b0ad749e27cc3269a72e9ddf3265aa86be38250a5e171c9a574e900c069b`
- Metric contract identity: `sha256:38ec58ab988c992092abf7b641323500e164decefc0f8e55ac43c630334d8c57`
- Cost mode: `GROSS_ONLY`

## Failure

- Batch position: edge 8 of 9
- Exception: `ValueError: bar timestamps must be strictly increasing`
- Complete batch-level result exposure: `NO`
- Batch summary identity: `NOT CREATED`
- Post-execution result identity: `NOT CREATED`
- Corrected rerun performed: `NO`

## Preserved partial outcome artifacts

The following artifacts are preserved exactly as emitted by the failed run.
Their outcome-bearing contents were not inspected during preservation or
defect investigation.

| Artifact | SHA-256 |
|---|---|
| `STRAT_G1_0001_V1.csv` | `38e4a1f7d064cf2a477a8e44031133b3693e14fc79e2d4993a5794a8aab32463` |
| `STRAT_G1_0002_V1.csv` | `c79b9e0250bdf90f412e0fe513058ec208e5ec045a2df2ce2ff0802a3cc63837` |
| `STRAT_G1_0013_V1.csv` | `0b0036023dcb7c27e63d2dbc81d8080640ec6e6975e93f9c7b94a2c0efc065de` |
| `STRAT_G1_0016_V1.csv` | `7d69dd6a2d57332dcd074913f3f5b09bbaf6cb23d52267f396f9aae702669562` |
| `STRAT_G1_0019_V1.csv` | `35f99a64deb0760c674b82181722666032e95b529316751c6cc563efe2172fdb` |
| `STRAT_G1_0024_V1.csv` | `e9f4acada78d88dcf1d74960c1a3ac37a5531acb8df4bd4dbf910da5e4ff8d6` |
| `STRAT_G1_0027_V1.csv` | `71d8e52e4fc5357cadfe3d903bb04a6d10bb95ff0843b514abc7edc68f8e7916` |

The failed-run directory and these seven artifacts must not be deleted,
overwritten, normalized, or reused as a corrected-run carrier.

## Exposure statement

Partial outcome-bearing artifacts exist, but their PnL, returns, win/loss
information, exit distributions, rankings, and summaries have not been
inspected. No outcome information may guide this defect correction.
