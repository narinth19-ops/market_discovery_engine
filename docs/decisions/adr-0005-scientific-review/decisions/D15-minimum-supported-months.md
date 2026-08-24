# D15 — Minimum Supported Months

- Decision ID: D15
- Status: **SELECTED / FORMAL_APPROVAL_PENDING**
- Approval: **NONE**

## Meeting 2A.1 decision

```text
MIN_SUPPORTED_MONTHS = 24
```

A candidate with fewer than 24 supported months in the fixed 36-month family
window is not statistically evaluable and proceeds to the later `INSUFFICIENT`
policy without additional collection. Supported months retain original calendar
indices; gaps are neither compressed nor encoded as zero.

The threshold represents a minimum two-annual-cycle temporal evidence count,
not guaranteed precision, power or Type-I calibration. D37/D38 must establish
feasibility before formal acceptance. Implementation gate: **CLOSED**.
