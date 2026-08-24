# D37 calibration gate

Status: **REQUIRED_PRE_FREEZE_VALIDATION**

The smallest Holm first-step threshold is

```text
u_min = 0.05 / 374 = 0.0001336898395721925...
```

Validation at `0.05` alone is insufficient: a small anti-conservative error in
the extreme marginal tail can invalidate family-wise error control even when
ordinary 5% calibration appears satisfactory.

## Tail grid

D37 must evaluate every Holm threshold

```text
U_Holm = {0.05/j : j=1,...,374}
```

and report results particularly at `0.05`, `0.01`, `0.005`, `0.001`, and
`0.05/374`.

## Synthetic null envelope

Outcome-independent generators must include independent Gaussian, skewed,
heavy-tailed finite-fourth-moment, positive and negative short-range dependent,
heteroskedastic, volatility-clustered and deterministic-seasonal cases;
supported-month counts 24 through 36; explicit calendar-gap patterns; and
constant or near-degenerate long-run variance cases. Misspecified structural
break and long-range-dependence cases must verify fail-closed diagnostics rather
than favorable inference.

## Acceptance criterion

For every in-envelope generator, supported-month count and threshold `u`, use
enough independent synthetic replications that the one-sided 99% exact binomial
upper confidence bound for rejection probability is no greater than `1.10*u`.
At least 10,000,000 replications per extreme-tail calibration design are
required unless a deterministic analytic bound provides tighter assurance.

Any violation is unacceptable anti-conservatism. The method must be blocked or
the pre-exposure contract narrowed and re-adjudicated; power cannot waive this
gate. D38 power work is secondary and may not select a replacement because it
confirms more candidates.
