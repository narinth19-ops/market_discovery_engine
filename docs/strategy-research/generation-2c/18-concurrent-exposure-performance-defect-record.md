# Generation-2C Concurrent-Exposure Performance Defect Record

Status: `CONFIRMED — ORIGINAL PRODUCTION ATTEMPT TERMINATED`

## Decision

The original Generation-2C production attempt is closed as an unsuccessful
attempt caused by an algorithmic performance defect in:

    aggregate_concurrent_exposure

The consumed execution claim remains immutable evidence. The canonical
Generation-2C production result remains absent. No production retry is
authorized by this record.

## Frozen attempt evidence

Repository checkpoint at execution:

    0085b1644e398c2afd17867b5a57d6b0b11dfade

Execution-claim SHA-256:

    872cba67ac604587e295883a76d26fc86c4fcf5cf73bd5777078ef884b2c68a2

Observed workload:

    trade count:                    584914
    unique exposure minutes:        1044860
    family trade checks:            611153242040
    approximate datetime compares:  1222306484080

The process was terminated with `SIGTERM` after 2 hours 36 minutes of
continuous CPU execution. At termination, the claim was present and the
production result was absent.

## Root cause

The superseded implementation first materialized every exposed minute and
then scanned every trade for every minute:

    O(unique exposure minutes * trade count)

For the frozen replay this requires approximately 611 billion trade checks.
This is a production-blocking implementation defect, not a deadlock or an I/O
failure.

## Scientific semantics preserved

The defect correction must preserve all frozen concurrent-exposure semantics:

- entry and exit minutes are inclusive;
- same-strategy overlapping trades remain distinct;
- active strategy count is unique by strategy identifier;
- summed and maximum position multipliers retain exact `Decimal` results;
- active strategy identifiers retain canonical sorted order;
- zero-exposure minutes are not synthesized.

No replay trade, strategy, timestamp, position multiplier, target risk,
summary definition, canonical result schema, or publication behavior may
change.

## Production state

The consumed claim must not be removed, replaced, or treated as reusable:

    results/strategy_research/generation_2c/
        portfolio_feasibility_execution_claim.json

The canonical result must remain absent:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

A later production attempt requires a separate explicit corrective execution
authority. Source correction, testing, and source-authority revision do not
constitute that authority.
