# Generation-2C Publication Artifact Contract

Status: `FROZEN — NOT PUBLISHED`

## Authority boundary

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md
    docs/strategy-research/generation-2c/01-distribution-summary-contract.md
    docs/strategy-research/generation-2c/02-concentration-diagnostics-contract.md
    docs/strategy-research/generation-2c/03-contiguous-exposure-episode-contract.md
    docs/strategy-research/generation-2c/04-canonical-result-contract.md
    docs/strategy-research/generation-2c/05-execution-runner-contract.md

It freezes only the Generation-2C filesystem publication artifact boundary.

It does not authorize publication implementation until RED tests exist.

It does not authorize:

- scientific recomputation;
- portfolio optimization;
- strategy filtering;
- leverage selection;
- broker modeling;
- capital allocation;
- alternate result generation.

## Frozen upstream result authority

Publication must consume exactly one completed
`Generation2CPortfolioFeasibilityRunnerResult`.

The publication boundary must preserve both:

    canonical_result

and:

    semantic_result_identity

The semantic identity must be recomputed from the canonical result before any
filesystem mutation.

Publication must fail before writing if the supplied semantic result identity
does not equal:

    compute_generation2c_portfolio_feasibility_result_identity(
        canonical_result
    )

## Frozen Generation-2B authority

The canonical result being published must remain bound exactly to:

    generation2b_semantic_identity =
        sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

    generation2b_artifact_identity =
        sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

and:

    target_risk_fraction = "0.001"

No alternate upstream result is permitted.

## Frozen strategy family

Published semantic content must preserve exactly:

    STRAT_G1_0001_V1
    STRAT_G1_0013_V1
    STRAT_G1_0002_V1
    STRAT_G1_0016_V1
    STRAT_G1_0019_V1
    STRAT_G1_0024_V1
    STRAT_G1_0027_V1
    STRAT_G1_0023_V1
    STRAT_G1_0022_V1

No strategy may be added, removed, reordered, filtered, or ranked during
publication.

## Publication artifact version

The publication artifact uses:

    publication_version = 1

No other publication version is valid under this contract.

## Canonical publication document

The serialized JSON document must contain exactly these top-level fields:

    publication_version
    semantic_result_identity
    result

`result` is the complete canonical Generation-2C semantic result.

No duplicate semantic representation is permitted outside `result`.

No volatile metadata is permitted.

In particular, the publication document must not contain:

- creation timestamp;
- wall-clock execution duration;
- hostname;
- username;
- process id;
- temporary path;
- repository working-directory path;
- Python object representation;
- random identifier.

## Canonical semantic result serialization

The `result` field must preserve every semantic field already frozen by the
Generation-2C canonical result contract.

Every evaluator-layer `Decimal` represented in the semantic artifact remains
a finite decimal string.

Datetime values remain exact canonical ISO-8601 strings.

Integer and boolean values remain JSON integers and booleans.

No scientific value may be rounded, quantized, reformatted, normalized,
truncated, or recomputed by the publication layer.

## Canonical JSON encoding

The complete publication document must be encoded exactly using:

    json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8") + b"\n"

The final newline is part of the canonical artifact bytes.

No pretty printing or indentation is permitted.

## Serialized artifact byte identity

The publication artifact byte identity is:

    "sha256:" + sha256(serialized_bytes).hexdigest()

This byte identity is distinct from:

    semantic_result_identity

The semantic identity identifies semantic Generation-2C content.

The artifact identity identifies the exact serialized publication bytes.

Neither identity may replace the other.

## Canonical output path

The only authorized publication destination is:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

No timestamped filename is permitted.

No alternate result filename is permitted.

No publication to a temporary or user-selected final destination is part of
the authority boundary.

Temporary files used solely for atomic promotion are not publication
destinations.

## Verify-before-write rule

All validation must complete before the first persistent filesystem mutation.

Before creating a directory or temporary result file, publication must verify:

1. runner result type;
2. canonical result type;
3. semantic result identity format;
4. semantic identity recomputation;
5. frozen Generation-2B authority;
6. frozen target risk fraction;
7. frozen strategy family;
8. canonical serialization success.

Failure of any check must leave the filesystem unchanged.

## Atomic write semantics

Publication must never expose a partially written canonical result.

The authorized write sequence is:

1. verify all authority and semantic identity;
2. serialize canonical bytes completely in memory;
3. compute serialized artifact byte identity;
4. create the destination directory if required;
5. create a temporary file in the destination directory;
6. write the complete canonical bytes;
7. flush the temporary file;
8. fsync the temporary file;
9. atomically promote the temporary file to the canonical destination;
10. fsync the destination directory where supported by the existing project
   filesystem policy.

The canonical destination must never contain partially written bytes.

## Collision behavior

Publication must never silently overwrite different existing authority.

If the canonical destination already exists, the publisher must read its exact
bytes before mutation.

If existing bytes are exactly equal to the newly serialized bytes:

    publication is idempotent

and no replacement is required.

If existing bytes differ:

    publication must fail explicitly

The existing artifact must remain unchanged.

No backup, overwrite, merge, append, or in-place rewrite is permitted.

## Idempotency

Repeated publication of the exact same canonical semantic result must produce:

- the same semantic result identity;
- the same serialized bytes;
- the same artifact byte identity;
- the same canonical destination.

A repeated identical publication must not create additional artifacts.

## Artifact identity verification

After successful first publication, the exact bytes present at the canonical
destination must hash to the artifact byte identity computed before promotion.

The publisher must not report success if destination bytes differ.

## Publication result carrier

A future publication operation may return an immutable frozen result carrier.

At minimum it must contain:

    output_path
    semantic_result_identity
    artifact_identity
    published

`published` indicates whether new filesystem promotion occurred.

For an idempotent existing artifact:

    published = False

For a newly written artifact:

    published = True

The returned output path must equal the canonical authorized path.

No mutable publication state may be exposed.

## Filesystem scope

The publication implementation may mutate only the minimum required filesystem
surface beneath:

    results/strategy_research/generation_2c/

It must not modify:

- Generation-2A artifacts;
- Generation-2B artifacts;
- source data;
- research documentation;
- code;
- tests;
- unrelated result directories.

## Failure cleanup

Temporary files created by a failed publication attempt must be removed when
safe to do so.

A failure must not delete or alter an already valid canonical destination.

Cleanup failure must not conceal the original publication failure.

## No scientific recomputation

The publication layer must not call Generation-2C scientific evaluator
functions.

It must not reconstruct exposure.

It must not recompute:

- concurrency;
- yearly summaries;
- strategy exposure;
- pairwise overlap;
- tail concentration;
- contiguous episodes.

Its only computational responsibilities are:

- structural validation;
- semantic identity verification;
- canonical serialization;
- byte hashing;
- filesystem publication.

## Prohibited adaptations

Publication must not:

- change the frozen strategy family;
- change target risk;
- alter timestamps;
- alter position multipliers;
- filter results;
- reorder semantic collections contrary to their canonical contracts;
- truncate episodes;
- omit unfavorable diagnostics;
- add portfolio return;
- add Sharpe ratio;
- add portfolio weights;
- add leverage recommendations;
- add broker-capital estimates;
- add result-dependent metadata.

## Interpretation boundary

A successfully published Generation-2C artifact establishes only that the
already frozen Generation-2C semantic result was serialized and persisted
under the frozen publication contract.

Publication does not establish:

- portfolio optimality;
- broker feasibility;
- safe leverage;
- future concurrency;
- future concentration;
- realistic portfolio return;
- independent confirmation of market edges.

## Implementation gate

No Generation-2C publication implementation is authorized until:

1. this publication artifact contract is committed;
2. publication RED tests exist;
3. those RED tests fail only because the publication implementation is absent
   or incomplete;
4. the Generation-2B authority artifact remains unchanged.

The next implementation milestone after this contract is:

    Generation-2C publication RED phase
