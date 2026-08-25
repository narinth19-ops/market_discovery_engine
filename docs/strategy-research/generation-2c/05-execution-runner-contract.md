# Generation-2C Execution Runner Contract

Status: `FROZEN — NOT EXECUTED`

## Authority boundary

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md
    docs/strategy-research/generation-2c/01-distribution-summary-contract.md
    docs/strategy-research/generation-2c/02-concentration-diagnostics-contract.md
    docs/strategy-research/generation-2c/03-contiguous-exposure-episode-contract.md
    docs/strategy-research/generation-2c/04-canonical-result-contract.md

It authorizes only the pure in-memory Generation-2C execution runner boundary.

It does not authorize:

- filesystem result publication;
- artifact writing;
- result JSON persistence;
- broker execution;
- portfolio optimization;
- leverage selection;
- capital allocation;
- strategy exclusion.

## Frozen upstream authority

Every Generation-2C execution must verify exactly:

    generation2b_semantic_identity =
        sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

    generation2b_artifact_identity =
        sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

and:

    target_risk_fraction = "0.001"

The runner must reject execution before scientific evaluation if any authority
value differs.

## Frozen strategy family

The runner must consume exactly the frozen Generation-2C strategy family:

    STRAT_G1_0001_V1
    STRAT_G1_0013_V1
    STRAT_G1_0002_V1
    STRAT_G1_0016_V1
    STRAT_G1_0019_V1
    STRAT_G1_0024_V1
    STRAT_G1_0027_V1
    STRAT_G1_0023_V1
    STRAT_G1_0022_V1

Family membership and order are immutable.

No strategy may be added, removed, reordered, ranked, or filtered.

## Execution input

The runner consumes the exact frozen Generation-2C exposure trades required by
the evaluator layer.

The runner does not generate new trades.

It must not change:

- strategy identity;
- signal timestamp;
- entry timestamp;
- exit timestamp;
- position multiplier.

Input ordering must not change the semantic result.

## Required execution order

The runner must perform the following logical sequence:

1. verify frozen upstream authority;
2. reconstruct canonical concurrent exposure;
3. compute family concurrency summary;
4. compute yearly concurrency summaries;
5. compute strategy exposure summaries;
6. compute complete pairwise overlap diagnostics;
7. compute strategy tail concentration;
8. build contiguous exposure episodes;
9. invoke the pure canonical result materializer;
10. compute the canonical Generation-2C semantic result identity.

No result-dependent branch may alter this sequence.

## Concurrent exposure reconstruction

Concurrent exposure must use the existing frozen evaluator:

    aggregate_concurrent_exposure

Exposure semantics remain:

    entry_timestamp <= exposure minute <= exit_timestamp

Entry and exit minutes are inclusive.

Same-strategy overlapping trades remain distinct trade exposures.

## Family concurrency

The runner must derive exactly one family concurrency result using:

    summarize_generation2c_family_concurrency

No zero-exposure minutes may be inserted.

## Yearly concurrency

The runner must derive yearly concurrency from the exact canonical family
exposure mapping using:

    summarize_generation2c_yearly_concurrency

Canonical materialized ordering is ascending calendar year.

No empty or unobserved year may be synthesized.

## Strategy exposure aggregation

The runner must compute one strategy exposure result for every frozen strategy.

For each strategy, it must use exactly the subset of frozen trades belonging to
that strategy and the total canonical family exposure-minute count.

Canonical result ordering is the frozen strategy-family order.

No strategy may be skipped when observed exposure characteristics are weak or
unfavorable.

## Pairwise overlap

The runner must compute exactly one unordered pairwise result for every pair of
distinct frozen strategies.

For nine strategies, this is exactly:

    36 pairs

Pair construction follows frozen family index order:

    index(left) < index(right)

No self-pair or reversed duplicate is permitted.

Pairwise overlap remains descriptive only.

## Strategy tail concentration

The runner must compute exactly one family tail-concentration result from the
canonical concurrent-exposure mapping using the frozen p95 and p99 semantics.

The runner must not modify thresholds after result inspection.

## Contiguous exposure episodes

The runner must build threshold-free exact contiguous-minute episodes using the
frozen episode evaluator.

No larger gap threshold may be introduced.

No episode may be ranked or truncated before canonical result materialization.

## Materialization

The runner must invoke only:

    materialize_generation2c_portfolio_feasibility_result

for canonical semantic result construction.

The runner must not bypass the pure materializer by independently constructing
a semantically different result representation.

The materializer remains responsible only for representation translation and
authority validation.

## Semantic identity

After canonical result construction, the runner must compute:

    compute_generation2c_portfolio_feasibility_result_identity

The semantic identity must bind the complete canonical result.

The runner result must expose both:

- canonical Generation-2C result;
- semantic result identity.

The semantic identity is not a filesystem byte identity.

## Runner result carrier

The Generation-2C runner result must be an immutable frozen dataclass.

At minimum it must contain:

    canonical_result
    semantic_result_identity

No mutable container may be exposed as runner state.

## Determinism

Given identical frozen inputs and authority, runner execution must produce:

- equal canonical results;
- equal semantic identities.

Input trade tuple ordering must not affect either output.

No wall-clock timestamp, hostname, filesystem path, random value, process id,
or other volatile metadata may enter the semantic execution result.

## Verify-before-evaluate rule

Frozen upstream authority must be verified before any scientific evaluation.

If authority verification fails, the runner must not call:

- concurrent exposure aggregation;
- family summary evaluation;
- yearly summary evaluation;
- strategy summary evaluation;
- pairwise overlap evaluation;
- tail concentration evaluation;
- episode construction;
- canonical materialization.

Authority failure terminates the in-memory execution boundary.

## No filesystem side effects

The runner is pure with respect to persistent storage.

It must not:

- create directories;
- write files;
- modify files;
- rename files;
- replace files;
- delete files;
- serialize result JSON to disk;
- publish artifacts.

Filesystem publication requires a separate downstream contract.

## No scientific recomputation in materialization

The runner owns orchestration of the frozen evaluator functions.

The materializer must receive already evaluated semantic outputs.

The runner must not ask the materializer to recompute metrics.

The materializer must not re-run scientific evaluators.

## Prohibited adaptations

Generation-2C execution must not:

- alter the frozen nine-strategy family;
- inspect results and remove a strategy;
- change entry or exit timestamps;
- change signal timestamps;
- change position multipliers;
- change target risk fraction;
- cap or clip exposure;
- alter quantile semantics;
- select a different episode gap;
- alter pairwise coverage;
- truncate episodes;
- derive portfolio weights;
- derive leverage limits;
- derive broker capital;
- construct portfolio PnL;
- perform cross-strategy netting;
- infer diversification benefit.

## Failure semantics

Structural or authority violations must fail explicitly.

The runner must not silently repair invalid inputs.

It must not synthesize missing authority, strategies, timestamps, exposure
minutes, pairwise results, or episodes.

## Interpretation boundary

Successful runner execution establishes only that the frozen Generation-2C
portfolio-feasibility diagnostics were evaluated under the frozen authority
and assembled into the canonical semantic result.

Successful execution does not establish:

- portfolio optimality;
- broker executability;
- safe leverage;
- required capital;
- future concurrency;
- future concentration;
- realistic portfolio return;
- independent confirmation of market edges.

## Downstream boundary

This contract does not authorize filesystem publication.

A future publication/artifact contract must separately freeze:

- canonical JSON serialization;
- output path;
- serialized byte identity;
- atomic write semantics;
- collision behavior;
- idempotency;
- verify-before-write behavior.

No such publication implementation may precede that contract.
