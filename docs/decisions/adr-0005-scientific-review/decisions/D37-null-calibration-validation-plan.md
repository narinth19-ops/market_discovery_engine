# D37 — Null-Calibration Validation Plan

- Decision ID: D37
- Status: **PROTOCOL_FROZEN / EXECUTION_NOT_STARTED**
- Approval: **NONE**

## Scope

D37 validates the Meeting 2B self-normalized candidate p-value without future
confirmation outcomes. The mandatory manifest covers 14 null DGP families,
nine support-process families, supported counts 24–36, short-range dependence
and heteroskedasticity, degenerate behavior, and all thresholds
`{0.05/j:j=1,...,374}`.

## Acceptance

Every mandatory design-threshold cell must satisfy a simultaneous one-sided
exact-binomial upper bound at confidence `1-0.01/M` no greater than `1.10*u`.
Each mandatory design uses at least 74,800,000 replications. All mandatory cells
must pass; no averaging or silent exclusion is allowed.

The Brownian-functional survival evaluator must return certified bounds of
width at most `min(1e-8,0.005*u)` and pass an independent numerical cross-check.
Validation-only deterministic streams bind protocol, design and shard
identities and never use future outcomes.

Any mandatory failure blocks D09/D11 freeze and invokes the documented
remediation policy. Power is not part of the Type-I gate. Full execution has not
started and the implementation gate remains **CLOSED**.
