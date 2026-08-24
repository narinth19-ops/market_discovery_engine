# Meeting 2B summary

Meeting 2B selects self-normalized time-series mean inference on the full
36-month calendar lattice. Supported months contribute their monthly outcome;
unsupported months contribute zero to the estimating equation while remaining
explicit gaps and are not imputed zero outcomes. At least 24 supported months
and a finite positive self-normalizer are required.

The statistic uses centered cumulative scores and the pivotal Brownian-motion
self-normalized reference law. Its one-sided p-value tests the least-favorable
boundary `theta_c=0`. D12/D13 are not applicable because no resampling or random
seed is used. HAC is retained only as a non-decision-bearing sensitivity; block
bootstrap is not primary.

D09 and D11 are `SCIENTIFICALLY_SELECTED_PENDING_D37`. D37 must validate every
Holm threshold down to `0.05/374`, including 24–36 month, skewed, heavy-tailed,
heteroskedastic, dependent and calendar-gap cases. Selection does not open the
implementation gate and is not a final freeze until that calibration succeeds.
