# D37 outcome-independent validation requirements

D37 must validate any proposed method without confirmation outcomes, using
mathematically controlled and synthetic processes that cover:

- null-boundary and composite-null cases;
- skewed and asymmetric monthly distributions;
- heavy tails and finite/infinite higher-moment stress cases;
- serial dependence across a range consistent with the selected D10 envelope;
- cross-month heteroskedasticity;
- overlapping-outcome and clustered-support constructions;
- the smallest D15-supported month count and the full D14 horizon;
- degenerate, constant and near-degenerate monthly evidence;
- missing and partial months under D17/D18;
- deterministic rerun equivalence;
- numerical edge cases and failure closure; and
- marginal Type-I error at all Holm-relevant thresholds, not only `0.05`.

Validation must compare empirical rejection probability with the claimed null
bound and include adversarial misspecification cases. Passing simulation cannot
convert an assumption known to be false into authority; failing calibration
blocks the method or narrows its declared envelope before exposure.

Power analysis is separate and cannot justify excess Type-I error.
