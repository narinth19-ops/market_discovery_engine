# Generation-2C Contiguous Exposure Episode Contract

Status: `FROZEN — NOT EXECUTED`

## Authority boundary

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md
    docs/strategy-research/generation-2c/01-distribution-summary-contract.md
    docs/strategy-research/generation-2c/02-concentration-diagnostics-contract.md

It freezes the canonical primary episode semantics permitted by the
Generation-2C portfolio-feasibility design.

It does not modify any Generation-2B authority, result, strategy identity,
trade, position multiplier, or Generation-2C exposure-minute reconstruction.

Frozen Generation-2B result artifact byte identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

## Scope

The canonical Generation-2C episode diagnostic consists only of
threshold-free contiguous canonical exposure-minute runs.

No event-gap clustering threshold is introduced.

In particular, this primary contract does not adopt the Generation-2B
post-execution sensitivity gaps of 5 minutes, 30 minutes, 2 hours, or 24 hours.

Any non-contiguous gap-merging rule requires a separately frozen downstream
diagnostic contract.

## Population

The input population is the exact canonical Generation-2C exposure-minute
mapping.

Every input timestamp must correspond to a canonical exposure minute containing
at least one open frozen trade.

Zero-exposure minutes are absent.

No exposure minute may be inserted, deleted, duplicated, or shifted.

## Canonical ordering

Exposure timestamps are evaluated in ascending chronological order.

Input mapping insertion order must not affect the result.

## Contiguity rule

Two consecutive canonical exposure timestamps belong to the same episode if
and only if:

    next_timestamp - previous_timestamp == timedelta(minutes=1)

Any difference other than exactly one minute terminates the current episode.

Therefore:

- a one-minute chronological adjacency continues an episode;
- a gap of two or more minutes starts a new episode;
- no missing zero-exposure minute is synthesized;
- no larger gap tolerance is permitted.

This rule is frozen before inspection of Generation-2C episode results.

## Episode start and end

For each episode:

    start_timestamp =
        earliest canonical exposure minute in the episode

    end_timestamp =
        latest canonical exposure minute in the episode

Both timestamps are observed canonical exposure-minute timestamps.

They are not inferred beyond the observed run.

## Duration semantics

Canonical episode duration is the number of canonical exposure minutes in the
contiguous run:

    duration_minutes =
        count(canonical exposure minutes in episode)

Equivalently, because episode timestamps are exactly one minute apart:

    duration_minutes =
        integer_minutes(end_timestamp - start_timestamp) + 1

A single isolated exposure minute therefore has:

    duration_minutes = 1

The duration is not wall-clock elapsed minutes excluding the inclusive end.

## Peak active trade count

For an episode:

    peak_active_trade_count =
        max(active_trade_count)

over all canonical exposure minutes in the episode.

This is an exact positive integer.

## Peak active strategy count

For an episode:

    peak_active_strategy_count =
        max(active_strategy_count)

over all canonical exposure minutes in the episode.

This is an exact positive integer.

## Peak summed position multiplier

For an episode:

    peak_summed_position_multiplier =
        max(summed_position_multiplier)

over all canonical exposure minutes in the episode.

This is an exact observed `Decimal` value.

No averaging, smoothing, clipping, or interpolation is permitted.

## Peak simultaneous full-ATR risk fraction

For each canonical exposure minute:

    simultaneous_full_atr_risk_fraction =
        Decimal(active_trade_count)
        * Decimal("0.001")

For an episode:

    peak_simultaneous_full_atr_risk_fraction =
        max(simultaneous_full_atr_risk_fraction)

over all canonical exposure minutes in that episode.

This remains a descriptive arithmetic risk-budget stacking proxy.

It is not portfolio VaR, expected loss, broker margin, required cash capital,
or realized drawdown.

## Participating strategy identities

Episode participating strategy identities are the set union of all
`active_strategy_ids` observed across every canonical exposure minute in the
episode.

Canonical output representation is:

    tuple(sorted(unique_strategy_ids))

Each frozen strategy identity appears at most once.

Repeated trades from the same strategy and repeated activity across multiple
minutes do not duplicate the strategy identity.

## Required episode fields

Every canonical episode result must contain:

- start timestamp;
- end timestamp;
- duration minutes;
- peak active trade count;
- peak active strategy count;
- peak summed position multiplier;
- peak simultaneous full-ATR risk fraction;
- participating strategy identities.

No portfolio-return or capital-allocation field belongs to this result.

## Episode ordering

Canonical episode output ordering is ascending:

1. start timestamp;
2. end timestamp.

Because canonical episodes are non-overlapping chronological runs, start
timestamp is sufficient in ordinary valid inputs; end timestamp is retained as
an explicit deterministic tie-break contract.

## Empty input behavior

An empty exposure mapping produces an empty episode result tuple.

No synthetic empty episode is created.

## Input validity

Every exposure key must be `datetime`.

Every exposure value must be `ExposureMinuteResult`.

Canonical episode construction requires strategy participation identity to be
available from `active_strategy_ids`.

If an exposure minute reports a positive `active_strategy_count` but lacks the
corresponding canonical strategy identities required for episode participation,
episode construction must reject the input rather than invent identities.

## Determinism requirements

Given identical canonical exposure inputs, episode construction must be:

- deterministic;
- independent of mapping insertion order;
- chronological;
- free from binary floating-point arithmetic;
- free from result-dependent gap selection;
- free from strategy ranking or exclusion.

## Relationship to Generation-2B episode diagnostics

Generation-2B previously reported post-execution episode sensitivity under
multiple maximum inter-event gaps.

Those diagnostics established that gap-based single-linkage choices can merge
events into materially different episode structures.

Generation-2B explicitly did not establish a canonical episode-gap threshold.

Generation-2C therefore does not reuse those gap values as primary episode
authority.

The only canonical primary Generation-2C episode structure is exact
contiguous-minute adjacency.

## Prohibited adaptations

Generation-2C primary episode evaluation must not:

- choose a gap threshold after observing results;
- merge exposure runs separated by missing minutes;
- insert zero-exposure minutes;
- remove exposure minutes;
- change trade timestamps;
- change strategy identities;
- change position multipliers;
- cap or clip summed exposure;
- rank episodes to choose strategy exclusions;
- derive leverage caps;
- derive portfolio weights;
- apply diversification offsets;
- perform cross-strategy netting.

## Interpretation boundary

Canonical episodes may establish only observed historical contiguous exposure
runs and their descriptive concurrency peaks.

They cannot establish:

- optimal episode thresholds;
- future episode frequency;
- safe leverage;
- required broker capital;
- liquidation probability;
- optimal strategy inclusion;
- optimal portfolio allocation;
- diversification benefit.

Any larger-gap episode analysis is a separately frozen secondary diagnostic.

This contract freezes primary contiguous-minute episode semantics only.
