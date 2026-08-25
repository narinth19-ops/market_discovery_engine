# Generation-2C Concentration Diagnostics Contract

Status: `FROZEN — NOT EXECUTED`

## Authority boundary

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md
    docs/strategy-research/generation-2c/01-distribution-summary-contract.md

It freezes the minimum concentration semantics required by the
Generation-2C primary design.

It does not modify any Generation-2B authority, result, strategy identity,
trade, position multiplier, or Generation-2C exposure reconstruction rule.

Frozen Generation-2B result artifact byte identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

## Scope

The canonical concentration diagnostic reports each frozen strategy's
participation in family exposure minutes at or above the family p95 and p99
summed-position-multiplier thresholds.

This diagnostic is descriptive only.

It does not authorize:

- strategy exclusion;
- portfolio weighting;
- leverage optimization;
- exposure caps;
- diversification assumptions;
- capital allocation.

## Population

The population is the exact canonical Generation-2C family exposure-minute
mapping.

Only canonical exposure minutes containing at least one frozen open trade are
included.

No zero-exposure minutes may be inserted.

No exposure minute may be removed.

Every exposure minute is evaluated exactly once.

## Family tail thresholds

Let:

    M = (
        summed_position_multiplier
        for every canonical family exposure minute
    )

The canonical thresholds are:

    p95_threshold =
        compute_generation2c_quantile(
            M,
            Decimal("0.95"),
        )

    p99_threshold =
        compute_generation2c_quantile(
            M,
            Decimal("0.99"),
        )

The quantile implementation and Decimal semantics are exactly those frozen in:

    01-distribution-summary-contract.md

No alternate quantile convention is permitted.

## Tail membership

An exposure minute belongs to the p95 tail when:

    summed_position_multiplier >= p95_threshold

An exposure minute belongs to the p99 tail when:

    summed_position_multiplier >= p99_threshold

Threshold equality is included.

This rule is frozen before inspection of Generation-2C results.

## Strategy participation

A strategy participates in a tail exposure minute when at least one canonical
open trade belonging to that strategy is active during that minute.

Participation is binary per strategy per exposure minute.

If two or more trades from the same strategy are simultaneously active during
one exposure minute, that strategy contributes exactly one participating
strategy-minute to that minute.

Trade multiplicity therefore does not multiply strategy participation.

## Strategy tail contribution count

For strategy `s` and tail `T`:

    contribution_count(s, T) =
        number of exposure minutes in T
        in which strategy s participates

The count is an exact integer.

## Strategy tail contribution share

For strategy `s` and tail `T`:

    contribution_share(s, T) =
        Decimal(contribution_count(s, T))
        / Decimal(number_of_exposure_minutes_in_T)

The denominator is the number of family exposure minutes belonging to the
specified tail.

The share therefore answers:

    "In what fraction of family tail exposure minutes was this strategy active?"

It does not represent a decomposition of total position multiplier.

Because multiple strategies may participate in the same exposure minute,
strategy contribution shares are not required to sum to one.

## Required strategy fields

For every frozen Generation-2C strategy report:

- strategy identity;
- p95 contribution count;
- p95 contribution share;
- p99 contribution count;
- p99 contribution share.

All nine frozen strategies must appear even when a contribution count is zero.

No strategy may be omitted based on observed concentration.

## Ordering

Canonical output ordering is ascending strategy identity.

Input trade ordering and mapping insertion order must not affect the result.

## Empty-tail behavior

For a non-empty canonical family exposure distribution, p95 and p99 thresholds
are observed/interpolated within the distribution range.

Because tail membership uses `>=`, each canonical tail must contain at least
one exposure minute.

A zero-sized canonical p95 or p99 tail is therefore invalid.

## Numeric representation

Counts are integers.

Thresholds and shares are `Decimal`.

No binary floating-point conversion is permitted.

No percentage rounding is part of the canonical result.

## Relationship to strategy exposure aggregation

This concentration diagnostic is distinct from total strategy exposure
aggregation.

Total strategy exposure answers how often a strategy participates across the
entire family exposure population.

Tail contribution answers how often a strategy participates specifically
within high summed-position-multiplier family exposure minutes.

Neither quantity authorizes weighting or exclusion.

## Relationship to pairwise overlap

Pairwise overlap remains a separate descriptive diagnostic.

Pairwise overlap must not be used to modify concentration counts or shares.

No diversification adjustment, overlap discount, or netting is permitted.

## Other concentration dimensions

The Generation-2C primary design also requires characterization of
concentration in:

- calendar years;
- shared signal timestamps;
- shared exposure minutes;
- low-ATR episodes.

Existing family, yearly, strategy, and pairwise summaries may provide part of
that characterization.

This contract freezes only the minimum explicitly required strategy
contribution diagnostic at family p95 and p99 summed-position-multiplier
thresholds.

It does not invent additional low-ATR classification semantics.

Any new low-ATR episode classification beyond already frozen upstream
semantics requires separate authority before implementation.

## Determinism requirements

Given identical frozen inputs, concentration evaluation must be:

- deterministic;
- independent of input trade ordering;
- independent of mapping insertion order;
- based only on canonical exposure minutes;
- based on exact frozen strategy identities;
- free from binary floating-point arithmetic;
- free from result-dependent threshold selection.

## Prohibited adaptations

Generation-2C concentration evaluation must not:

- change the nine-strategy family;
- exclude a strategy;
- alter trades;
- alter exposure intervals;
- alter position multipliers;
- alter p95 or p99 after observing results;
- rank strategies for removal;
- assign portfolio weights;
- derive leverage caps;
- interpret contribution shares as diversification weights;
- normalize strategy contribution shares to sum to one;
- apply overlap discounts;
- perform cross-strategy netting.

## Interpretation boundary

A high contribution share means only that a strategy was active during a large
fraction of observed high-concurrency exposure minutes.

A low contribution share means only that it was active during a smaller
fraction of those observed minutes.

Neither result establishes:

- causal responsibility for family exposure;
- optimal strategy inclusion;
- optimal portfolio weight;
- diversification benefit;
- safe leverage;
- future concentration.

This contract freezes descriptive concentration semantics only.
