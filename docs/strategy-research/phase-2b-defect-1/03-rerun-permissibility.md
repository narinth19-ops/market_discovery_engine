# Phase 2B-D1 Corrected-Rerun Permissibility

Status: `CORRECTED RERUN AUTHORIZED — EXECUTION NOT PERFORMED`

## Validation decision

- Deterministic root cause understood: yes.
- Repair restores existing canonical ordering and exact-duplicate authority:
  yes.
- Strategy or metric parameter change: no.
- Partial PnL inspected: no.
- Original seven partial ledgers preserved: yes.
- RED regression committed: `e55f3f5`.
- Minimal correction committed: `fb16bfa0142a1a48feedfdedde3c648edab5271c`.
- Global raw-bar verification: pass.
- Corrected run uses a new identity: yes.
- Corrected run label frozen as `CORRECTED_FIRST_COMPLETE_BATCH`: yes.

The corrected rerun is therefore authorized for a separate milestone. It is
not executed by Phase 2B-D1.

## Global corrected-bar verification

- Raw input rows: 4,016,454.
- Canonical output bars: 4,016,034.
- Exact duplicate rows collapsed: 420.
- Conflicting duplicate timestamps: 0.
- Corrected annual streams strictly increasing: 12/12.
- Corrected adjacent year boundaries strictly increasing: 11/11.
- Observation partitions strict and unique: 12/12.

## Impact on preserved partial ledgers

Classification: `NO_IMPACT_POSSIBLE`

Every one of the first seven evaluator calls traversed the same input
validation before any trade execution. Each completed call therefore proved
that its selected raw-bar subset was already strictly increasing and contained
no repeated timestamp. The defective source rows are exact duplicates, and
the correction changes only selected subsets that contain those duplicates.
Consequently this defect cannot have changed the bar sequence used by the
seven completed evaluator calls. This conclusion uses control flow and
timestamp/OHLC integrity only; no ledger outcome was inspected.

The partial ledgers remain scientifically incomplete and must not be used as
the corrected nine-edge comparison.

## Corrected run identity

- Original pre-execution run identity:
  `sha256:85cdea51b5166ddd9fd250aa31b563ed6e87084fccc47cea6b51e770d9ac1efe`
- Corrected assembly commit:
  `fb16bfa0142a1a48feedfdedde3c648edab5271c`
- Corrected assembly module SHA-256:
  `1b61a7bcec3b2da11f18931ef7efbc6b11afc3ab944205d87d21aba106bfb5d7`
- Defect-remediation authority identity:
  `sha256:bda4b3b40039c83f0767c75b9fc4cef12d6bda9779b4f660b5b3d51af6f65dbf`
- Corrected pre-execution run identity:
  `sha256:e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc`

The corrected identity is the canonical SHA-256 of a JSON preimage using
sorted keys and compact separators. It binds the corrected-run version and
label; original run and manifest identities; exact correction commit and
module identity; remediation authority; the ordered nine hypothesis
identities; execution, metric, and feature authorities; all raw and
observation partition records; and `GROSS_ONLY` cost mode.

The next execution must use the corrected identity and must preserve explicit
lineage to the failed original run. It must invoke canonical assembly and its
strict global verification before evaluating any edge.

## Regression evidence

- Canonical assembly focused regression: 6 passed.
- Strategy and canonical-data focused regression: 62 passed.
- Broader research regression: 4,466 passed; one Unix-domain-socket case was
  blocked only by the filesystem sandbox.
- The isolated socket case passed outside that sandbox: 1 passed.

No historical strategy evaluation or outcome inspection occurred during
these tests.
