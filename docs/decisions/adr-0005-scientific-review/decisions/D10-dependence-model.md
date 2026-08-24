# D10 — Dependence Model

- Decision ID: D10
- Status: **SELECTED / FORMAL_APPROVAL_PENDING**
- Approval: **NONE**

## Meeting 2A decision

- Inferential unit: supported calendar-month outcome `M_(c,m)`.
- Within-month dependence: arbitrary; observations are not independent
  candidate-level replicates.
- Across-month dependence: serial dependence must be allowed; independence,
  normality, symmetry and exchangeability are not justified.
- Cross-candidate dependence: arbitrary; Holm needs valid marginal p-values but
  not candidate independence.

## Meeting 2A.1 envelope decision

Select a stable experiment-level target mean, uniformly finite fourth moments,
short-range strong-mixing serial dependence satisfying
`sum_(k>=1) alpha(k)^(1/2) < infinity`, and finite non-zero long-run variance
when a p-value is issued.
Strict stationarity, Gaussianity, symmetry and exchangeability are not required.
Heteroskedasticity and predetermined seasonal structure are allowed;
unrestricted mean drift, structural breaks and long-range dependence are
outside the envelope.

The original 36-month calendar timeline and unsupported gaps are preserved. No
dependence parameter may be fitted from future candidate outcomes.
Implementation gate: **CLOSED**.
