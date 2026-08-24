# D09 — Candidate-Level Inference Method

- Decision ID: D09
- Status: **REMEDIATION_IN_REVIEW**
- Approval: **NONE**

## Decision question

Which candidate-level method tests `H0,c: theta_c <= 0` against
`H1,c: theta_c > 0` using equal-weight supported calendar-month outcomes and
produces a valid one-sided p-value for Holm?

## Meeting 2A decision

No primary method is selected. IID t, sign, sign-flip and permutation methods
are rejected as primary under current authority. HAC, block bootstrap and
self-normalized time-series mean inference remain candidates.

Meeting 2A.1 resolves the upstream design: D10 selects a mean-stable
finite-fourth-moment short-range-mixing envelope, D14 selects 36 complete
calendar months, D15 requires 24 supported months, and D16 requires at least one
valid eligible observation per supported month. Calendar gaps remain explicit.
At the Meeting 2A.1 checkpoint, Meeting 2B still had to select the exact
inference and p-value architecture. That selection is recorded below, with D37
validation required before formal approval.

## Meeting 2B primary-method decision

Select self-normalized time-series mean inference on the complete 36-month
calendar lattice. It targets the D02 supported-month mean through the score
`U_(c,m)=A_(c,m)X_(c,m)`, retains unsupported months as zero score
contributions rather than zero outcomes, and uses centered cumulative scores
for normalization. It has no fitted bandwidth, block length or random seed.

HAC is non-decision-bearing sensitivity only; block bootstrap is not primary.
The method is not final authority until D37 verifies all Holm-relevant tails
under the D10 envelope. Implementation gate: **CLOSED**.

Meeting 2C freezes the D37 protocol before execution. It requires all mandatory
in-envelope design-threshold cells to pass simultaneous exact-binomial
anti-conservatism bounds and certified Brownian-reference accuracy. At that
checkpoint D09 remained `SCIENTIFICALLY_SELECTED_PENDING_D37`; the D37
disposition below supersedes that status. Protocol completion is not validation
success.

Historical implementations and software availability are not authority. No
future-outcome tuning or optional stopping is permitted. Implementation gate:
**CLOSED**.

## D37 Level 1 disposition and remediation

Level 1 and Level 1.1 reject the Meeting 2B self-normalized method as primary
for the frozen T=36 experiment. The generator, statistic, scaling, and certified
asymptotic law were correct; an in-envelope positive-AR process nevertheless
produced severe finite-sample anti-conservatism.

No replacement is selected. The D37 remediation decision freezes a bounded
synthetic comparison of deterministic small-b Bartlett HAC and b=1 Bartlett
fixed-b HAC. D09 remains `REMEDIATION_IN_REVIEW` until that preregistered
bakeoff supplies outcome-independent evidence. D02, D10 and D14–D16 are
unchanged; Level 2 and the implementation gate remain blocked.
