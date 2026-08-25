# Generation-2C Production Invocation Authority Contract

Status: `FROZEN — EXECUTION NOT YET INVOKED`

## Authority boundary

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md
    docs/strategy-research/generation-2c/01-distribution-summary-contract.md
    docs/strategy-research/generation-2c/02-concentration-diagnostics-contract.md
    docs/strategy-research/generation-2c/03-contiguous-exposure-episode-contract.md
    docs/strategy-research/generation-2c/04-canonical-result-contract.md
    docs/strategy-research/generation-2c/05-execution-runner-contract.md
    docs/strategy-research/generation-2c/06-publication-artifact-contract.md

It freezes the authority required to invoke one production Generation-2C
portfolio-feasibility execution and publication.

This document does not itself perform execution.

No Generation-2C production artifact may be created before this authority
contract is committed.

## Authorized code authority

The authorized Generation-2C implementation checkpoint is exactly:

    git_commit =
        0fd3eb6ccfa90ca98037efac23d66821a61a19f6

The authorized implementation includes the frozen Generation-2C:

- evaluator;
- canonical result boundary;
- semantic identity;
- pure materializer;
- in-memory runner;
- publication boundary.

Execution from any alternate code authority is not authorized by this
contract.

If the repository HEAD differs from the authorized commit at invocation time,
execution must stop before scientific evaluation or filesystem publication.

## Frozen Generation-2B upstream authority

The only authorized Generation-2B semantic authority is:

    generation2b_semantic_identity =
        sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

The only authorized Generation-2B artifact byte authority is:

    generation2b_artifact_identity =
        sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

The corresponding frozen upstream artifact is:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

Its exact file SHA-256 digest must remain:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

No alternate Generation-2B artifact or semantic authority may be substituted.

## Frozen target risk authority

The authorized target risk fraction is exactly:

    target_risk_fraction = "0.001"

No alternate target risk fraction is authorized.

## Frozen strategy family

Production execution must preserve exactly this family and order:

    STRAT_G1_0001_V1
    STRAT_G1_0013_V1
    STRAT_G1_0002_V1
    STRAT_G1_0016_V1
    STRAT_G1_0019_V1
    STRAT_G1_0024_V1
    STRAT_G1_0027_V1
    STRAT_G1_0023_V1
    STRAT_G1_0022_V1

No strategy may be added, removed, reordered, filtered, ranked, or replaced.

## Authorized execution path

The production invocation must use the frozen logical path:

    frozen Generation-2C ExposureTrade inputs
        ->
    run_generation2c_portfolio_feasibility
        ->
    Generation2CPortfolioFeasibilityRunnerResult
        ->
    publish_generation2c_portfolio_feasibility_result
        ->
    canonical publication artifact

The invocation must not bypass:

- the frozen runner;
- the canonical result boundary;
- semantic result identity verification;
- the publication boundary.

No independently reconstructed result is authorized.

## Input authority requirement

Production invocation must consume the already frozen strategy execution
evidence underlying Generation-2C.

The invocation layer may perform only deterministic ingress or representation
translation required to construct the exact frozen `ExposureTrade` values.

It must not alter:

- strategy identity;
- signal timestamp;
- entry timestamp;
- exit timestamp;
- position multiplier;
- strategy membership;
- target risk.

It must not generate new trades.

It must not optimize or select trades.

If the exact authoritative production input cannot be established
deterministically, execution must stop rather than infer or repair input.

## Verify-before-evaluate rule

Before any Generation-2C scientific evaluator is called, invocation must
verify:

1. repository HEAD equals the authorized code authority;
2. working tree contains no unauthorized tracked or untracked production
   changes relevant to Generation-2C execution;
3. Generation-2B artifact bytes match the frozen SHA-256;
4. Generation-2B semantic identity matches frozen authority;
5. Generation-2B artifact identity matches frozen authority;
6. target risk fraction equals `"0.001"`;
7. strategy family and order are exact;
8. authoritative Generation-2C input is complete.

Failure of any verification terminates execution.

## Verify-before-publication rule

After runner execution but before filesystem mutation, invocation must verify:

1. the runner returned the exact frozen runner-result type;
2. semantic result identity recomputes exactly;
3. canonical result remains bound to the frozen Generation-2B authority;
4. strategy family remains exact;
5. target risk remains exact;
6. canonical publication serialization succeeds completely in memory.

No destination directory or result file may be created before these checks
complete.

## Authorized production destination

The only authorized Generation-2C production artifact destination is:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

No alternate final filename or output directory is authorized.

No timestamped production artifact is authorized.

## Destination precondition

At first invocation, the canonical destination is expected not to exist.

If it does not exist, publication may proceed under the frozen publication
contract.

If it already exists:

- exact byte equality is idempotent and permitted;
- differing bytes are a collision and execution must fail without overwrite.

## Single production invocation semantics

This authority permits evaluation of exactly the frozen Generation-2C
portfolio-feasibility specification.

It does not permit result-dependent reruns with modified scientific inputs or
parameters.

A technical retry is permitted only when:

- no scientific authority changed;
- no input changed;
- no target risk changed;
- no strategy family changed;
- no result-dependent adaptation occurred;
- any previously created canonical artifact is either absent or byte-identical
  under the publication idempotency contract.

## Determinism requirement

Identical authorized inputs and code authority must produce:

- identical canonical result;
- identical semantic result identity;
- identical publication bytes;
- identical artifact byte identity;
- identical canonical output path.

No volatile runtime value may enter semantic or publication identity.

## No adaptation after inspection

After production execution begins, the following are prohibited:

- strategy removal;
- strategy replacement;
- trade removal;
- trade insertion;
- timestamp adjustment;
- position-multiplier adjustment;
- target-risk adjustment;
- quantile adjustment;
- pairwise filtering;
- episode filtering;
- result truncation;
- alternate result ordering;
- optimization based on observed Generation-2C output.

Observed results may not change the frozen execution contract.

## No portfolio optimization authority

This invocation does not authorize:

- portfolio weights;
- cross-strategy netting;
- leverage recommendations;
- capital allocation;
- broker margin modeling;
- portfolio PnL construction;
- Sharpe optimization;
- strategy ranking for deployment.

Generation-2C remains descriptive portfolio-feasibility analysis.

## Publication success record

After successful production publication, the execution record must preserve at
minimum:

- authorized code commit;
- Generation-2B semantic identity;
- Generation-2B artifact identity;
- Generation-2B file SHA-256;
- target risk fraction;
- frozen strategy family;
- Generation-2C semantic result identity;
- Generation-2C publication artifact identity;
- canonical output path.

The execution record must report observed identities.

It must not invent expected Generation-2C result identities before execution.

## Failure record

If production invocation fails after authority verification begins, the failure
must be recorded without modifying scientific authority.

A failure record must distinguish at minimum:

- authority verification failure;
- input materialization failure;
- scientific evaluation failure;
- canonical materialization failure;
- semantic identity failure;
- publication serialization failure;
- filesystem publication failure;
- collision failure.

A failure does not authorize changing the frozen scientific specification.

## Interpretation boundary

Successful production invocation establishes only that the frozen
Generation-2C portfolio-feasibility diagnostics were evaluated and published
under the authorized code and upstream authority.

It does not establish:

- portfolio optimality;
- safe leverage;
- broker executability;
- required capital;
- future concurrency;
- future concentration;
- realistic portfolio return;
- independent confirmation of underlying market edges.

## Execution gate

Production execution is authorized only after:

1. this invocation-authority contract is committed;
2. the repository HEAD used for execution is explicitly bound to the
   invocation implementation;
3. invocation RED tests exist;
4. invocation GREEN implementation preserves verify-before-evaluate and
   verify-before-publication semantics;
5. the Generation-2B authority artifact remains byte-identical;
6. the canonical Generation-2C production destination remains absent before
   first authorized publication.

The next milestone is:

    Generation-2C production invocation RED phase
