# Generation-2B Defect-1 Blocked Execution Preservation

Status: `BLOCKED AT TRADE-LEVEL NUMERICAL RECONCILIATION`

## Authorized execution authority

Generation-2B execution manifest identity:

    sha256:53706233ee522581cc689289c6e516bfdeb1e1b418e0fb58a017c5f443bf21a0

Authorized repository commit:

    6f0b7e61bca6031257cf275c9de02af70196f50e

Execution-authorizing manifest commit:

    716d87e8e3490747c335f09622ddb40a66345d6c

Upstream Generation-2A normalized result identity:

    sha256:6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9

Corrected Phase-2B batch result identity:

    sha256:c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0

Target risk fraction:

    0.001

## Authority verification before failure

The blocked execution verified successfully:

- clean working tree;
- Generation-2B execution-manifest semantic identity;
- execution status `AUTHORIZED_NOT_EXECUTED`;
- frozen nine-strategy family and order;
- target risk fraction;
- sizing-evaluator code identity;
- batch-evaluator code identity;
- reconciliation code identity;
- frozen Generation-2A typed result identity;
- Generation-2A Generation-2B research gate;
- corrected Phase-2B batch identity;
- all nine corrected Phase-2B ledger byte identities;
- production ledger ingress for all nine ledgers.

Loaded input inventory:

    strategies = 9
    trade_rows = 584914

## Blocking failure

Execution reached the production Generation-2B sizing batch and failed inside
`evaluate_generation2b_sizing_trade`.

The production boundary required exact Decimal equality between:

    raw_path =
        gross_price_return
        * (
            target_risk_fraction
            / (ATR_at_signal / entry_price)
        )

and:

    normalized_path =
        gross_barrier_return
        * target_risk_fraction

The evaluator raised:

    ValueError:
    raw and normalized sized-return paths do not reconcile

No Generation-2B result artifact was materialized.

No Generation-2B scientific result was claimed.

## Read-only failure attribution

A complete read-only diagnostic was performed over all 584,914 frozen
Phase-2B trade rows.

Observed exact Decimal mismatches:

    mismatch_rows = 584730
    total_rows = 584914
    mismatch_share =
        0.9996854238400858929688808953

Maximum absolute upstream raw-return identity delta:

    2.38915239495E-18

Maximum absolute sized-return path delta:

    7.95163347444E-18

Mismatch occurred across every exit-reason family:

- TAKE_PROFIT;
- STOP_LOSS;
- SAME_BAR_BOTH_HIT_STOP_FIRST;
- GAP_THROUGH_TAKE_PROFIT;
- GAP_THROUGH_STOP_LOSS;
- TIMEOUT.

The mismatch therefore is not attributable to one execution-path semantic.

## Root cause

The immutable upstream backtest computes:

    gross_price_return =
        (entry_price - exit_price) / entry_price

and independently computes:

    gross_barrier_return =
        (entry_price - exit_price) / ATR_at_signal

using binary floating-point values.

The two independently computed floating-point outputs are then serialized into
the immutable Phase-2B ledger.

Generation-2B later parses those serialized representations into Decimal.

Therefore the mathematical identity:

    gross_price_return
        =
    gross_barrier_return
        * (ATR_at_signal / entry_price)

is not represented as an exact Decimal algebraic identity in the frozen
upstream artifact.

The observed residuals are numerical-representation residuals inherited from
the immutable upstream float materialization.

## Scientific interpretation

This defect does not demonstrate disappearance of Generation-2A normalized
expectancy.

It does not demonstrate a gap, timeout, collision, or barrier semantic defect.

It does not authorize alteration of Generation-1, Generation-2A, or the
corrected Phase-2B ledgers.

It demonstrates that Generation-2B's exact trade-level Decimal equality
requirement is stronger than the numerical identity authority supplied by its
frozen upstream artifact.

## Preservation rule

The failed authorized attempt is immutable historical execution evidence.

The original Generation-2B execution manifest remains the authority for that
failed attempt and must not be silently rewritten.

Any corrected Generation-2B execution requires:

1. an explicit numerical-reconciliation correction contract;
2. focused RED tests;
3. a new corrected code identity;
4. a new execution-manifest identity;
5. a separately authorized rerun.

No result may be materialized from the blocked attempt.
