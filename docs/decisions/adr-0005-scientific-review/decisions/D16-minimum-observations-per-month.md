# D16 — Minimum Observations per Supported Month

- Decision ID: D16
- Status: **SELECTED / FORMAL_APPROVAL_PENDING**
- Approval: **NONE**

## Meeting 2A.1 decision

```text
MIN_OBSERVATIONS_PER_SUPPORTED_MONTH = 1
```

One valid eligible observation is the mathematical minimum defining the frozen
monthly arithmetic mean. This is a support/definability rule, not a precision or
stability claim. Overlap and clustering are handled through the monthly
inferential unit and D10 dependence contract rather than an arbitrary larger K.

An incomplete boundary month cannot be supported in the primary run. D17/D18
own other missingness and partial-month consequences. Implementation gate:
**CLOSED**.
