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

## Numerical reconciliation authority

The blocked-attempt attribution established that the immutable Phase-2B
artifact carries binary64 numerical authority rather than exact Decimal
algebraic authority.

A complete read-only audit over all 584,914 frozen trade rows established:

- every serialized numeric field tested round-trips to the same CPython
  binary64 value;
- recomputing `(entry_price - exit_price) / entry_price` in binary64 exactly
  reproduces every stored `gross_price_return`;
- recomputing `(entry_price - exit_price) / ATR_at_signal` in binary64 exactly
  reproduces every stored `gross_barrier_return`;
- there are zero upstream formula-replay failures.

The frozen upstream artifact is therefore internally consistent under the
numerical representation in which it was produced.

The correction must not reinterpret independently materialized binary64
outputs as exact Decimal algebraic identities.

## Primary sized-return authority

The authoritative Generation-2B economic representation remains:

    gross_sized_return =
        gross_barrier_return
        * target_risk_fraction

with:

    target_risk_fraction = 0.001

The calculation is performed in Decimal after immutable ledger ingress.

This preserves Generation-2A normalized outcome semantics and provides the
canonical Generation-2B sized return.

The raw-price-derived route is a reconciliation diagnostic; it is not a second
competing authority for `gross_sized_return`.

## Binary64 reconciliation boundary

The diagnostic relationship between the independently materialized raw and
normalized return fields must be evaluated in the binary64 representation
inherited from Phase-2B.

The correction must not use:

- exact Decimal equality between the two independently materialized paths;
- an arbitrary absolute Decimal tolerance;
- a tolerance selected from strategy profitability;
- a tolerance selected from classification outcomes;
- a tolerance selected merely because it exceeds the largest observed
  blocked-attempt residual.

The blocked-attempt audit observed:

    maximum raw-identity ULP distance = 2
    maximum sized-path ULP distance   = 3

These observations diagnose the defect but do not themselves define the
acceptance threshold.

The executable numerical bound is derived from the frozen binary64
operation sequence and IEEE-754 round-to-nearest representation contract.

Let binary64 unit roundoff be:

    u = 2^-53

For the two sizing routes, write each rounded operation as multiplication by
`(1 + delta_i)`, where:

    |delta_i| <= u

The shared upstream subtraction:

    entry_price - exit_price

is common to the independently materialized raw-price and barrier-return
representations and cancels in the route ratio.

The target-risk input is also common to both routes and cancels algebraically.

The remaining independent rounding factors are:

- raw-return division;
- barrier-return division;
- ATR-fraction division;
- position-multiplier division;
- raw-sized multiplication;
- normalized-sized multiplication.

Therefore:

    raw_sized_return / normalized_sized_return
      =
    (1 + delta_2)
    (1 + delta_5)
    (1 + delta_6)
    /
    (
      (1 + delta_3)
      (1 + delta_4)
      (1 + delta_7)
    )

and the standard floating-point product bound gives:

    raw_sized_return / normalized_sized_return
      =
    1 + theta_6

with:

    |theta_6| <= gamma_6

where:

    gamma_6 =
      (6 * u) / (1 - 6 * u)

and:

    u = 2^-53

Thus the frozen Generation-2B binary64 numerical reconciliation bound is:

    GENERATION2B_BINARY64_RECONCILIATION_BOUND =
      gamma_6

Numerically:

    gamma_6 =
      6.6613381477509436798843818767392831799213648786505E-16

The acceptance rule is:

1. if both binary64 diagnostic sized-return paths are exactly zero,
   reconciliation passes;
2. if exactly one path is zero, reconciliation fails closed;
3. if both paths are non-zero, their signs must agree;
4. the multiplicative relative residual:

       abs(
           raw_sized_return
           / normalized_sized_return
           - 1
       )

   must not exceed `gamma_6`;
5. any violation fails closed.

The bound is global.

It must not vary by strategy, exit reason, year, classification, trade size,
position multiplier, or observed profitability.

A complete read-only verification over all 584,914 frozen Phase-2B trade rows
produced:

    zero/zero pairs                = 184
    gamma_6 violations             = 0
    maximum relative residual      =
      4.3368086899434639740010972851689992744668207502778E-16

The maximum observed residual is approximately:

    0.6510416666668833 * gamma_6

These observations verify compatibility of the frozen artifact with the
analytically derived bound.

They are not the source of the bound and must not be used to tighten or relax
it.

## Required correction behavior

A corrected implementation must:

1. retain the immutable Phase-2B ledger values;
2. preserve `Decimal` parsing for Generation-2B economic calculations;
3. calculate the canonical sized return from
   `gross_barrier_return * target_risk_fraction`;
4. calculate the raw-price-derived sized path only as a diagnostic
   reconciliation route;
5. verify that the diagnostic route satisfies the separately frozen
   binary64 numerical-reconciliation bound;
6. fail closed when that bound is violated;
7. expose the reconciliation residual or equivalent representation diagnostic;
8. preserve uncapped position-multiplier semantics;
9. preserve target risk fraction `0.001`;
10. preserve the complete nine-strategy family;
11. preserve Generation-2A temporal and concentration classification
    reconciliation.

Passing the numerical reconciliation boundary demonstrates numerical
consistency with the frozen upstream representation. It does not create new
market evidence.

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
