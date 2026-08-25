# Generation-2B Defect-1 Numerical Reconciliation Correction Design

Status: `CORRECTION DESIGN — NOT IMPLEMENTED`

## Defect

Generation-2B originally required exact Decimal equality between the
raw-price sizing path and the normalized sizing path.

That requirement is not satisfiable by the immutable Phase-2B artifact because
the upstream raw and normalized returns were independently computed using
binary floating-point arithmetic before serialization.

The maximum observed sized-return residual across 584,914 frozen trades was:

    7.95163347444E-18

## Corrected authority principle

Generation-2B must distinguish two different invariants.

### Authoritative primary economic representation

The authoritative Generation-2B primary sized return is:

    gross_sized_return =
        gross_barrier_return
        * target_risk_fraction

This expression is authoritative because Generation-2B is explicitly
authorized by Generation-2A normalized-return evidence and because the sizing
experiment is defined as a positive scalar translation of that normalized
representation.

### Diagnostic raw-price reconstruction

The raw-price sizing path remains a reconciliation diagnostic:

    diagnostic_raw_sized_return =
        gross_price_return
        * (
            target_risk_fraction
            / (ATR_at_signal / entry_price)
        )

It must not silently replace the authoritative normalized path.

## Numerical reconciliation rule

The two independently materialized upstream return representations must be
compared using an explicitly frozen numerical residual rule rather than exact
Decimal equality.

The correction must not choose a tolerance from profitability, classification,
strategy outcome, or any downstream economic result.

The tolerance must be justified solely from upstream numerical representation
and the observed blocked-attempt residual scale.

A corrected implementation must:

1. calculate both paths;
2. calculate the absolute reconciliation residual;
3. fail closed if the residual exceeds the frozen numerical tolerance;
4. retain `gross_barrier_return * target_risk_fraction` as the authoritative
   sized return;
5. expose the residual diagnostically;
6. preserve uncapped position-multiplier semantics;
7. preserve target risk fraction `0.001`;
8. preserve all nine strategies;
9. preserve Generation-2A classification reconciliation.

## Prohibited correction

The defect correction must not:

- regenerate Phase-2B ledgers;
- round or rewrite upstream ledger values;
- change target risk fraction;
- introduce multiplier caps or floors;
- change strategy membership;
- change execution geometry;
- change Generation-2A results;
- choose tolerance separately by strategy;
- choose tolerance to make a desired classification pass;
- suppress reconciliation residual reporting.

## Rerun authority

The original execution-manifest identity:

    sha256:53706233ee522581cc689289c6e516bfdeb1e1b418e0fb58a017c5f443bf21a0

authorizes only the preserved blocked attempt.

Any numerical-reconciliation implementation change invalidates its bound sizing
evaluator code identity.

A corrected rerun therefore requires a new execution manifest and a new
execution-manifest identity before execution.
