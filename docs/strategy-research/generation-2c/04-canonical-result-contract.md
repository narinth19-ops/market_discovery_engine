# Generation-2C Canonical Result Contract

Status: `FROZEN — NOT EXECUTED`

## Authority boundary

This contract is subordinate to:

    docs/strategy-research/generation-2c/00-portfolio-feasibility-design.md
    docs/strategy-research/generation-2c/01-distribution-summary-contract.md
    docs/strategy-research/generation-2c/02-concentration-diagnostics-contract.md
    docs/strategy-research/generation-2c/03-contiguous-exposure-episode-contract.md

It freezes the canonical immutable semantic-result representation for
Generation-2C.

It does not authorize execution, filesystem publication, portfolio
optimization, broker modeling, leverage selection, or capital allocation.

## Frozen upstream authority

Every canonical Generation-2C result must bind exactly to:

    generation2b_semantic_identity =
        sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

    generation2b_artifact_identity =
        sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

and:

    target_risk_fraction = "0.001"

These values are immutable Generation-2C upstream authorities.

No alternate Generation-2B result may be substituted.

## Frozen strategy family

The canonical strategy family is exactly:

    STRAT_G1_0001_V1
    STRAT_G1_0013_V1
    STRAT_G1_0002_V1
    STRAT_G1_0016_V1
    STRAT_G1_0019_V1
    STRAT_G1_0024_V1
    STRAT_G1_0027_V1
    STRAT_G1_0023_V1
    STRAT_G1_0022_V1

Canonical family ordering is exactly the order above.

Every strategy-level result collection that represents the complete family
must preserve this exact family and order unless a subordinate contract
explicitly freezes another deterministic ordering for that diagnostic.

The existing tail-concentration diagnostic retains its separately frozen
ascending-strategy-identity ordering inside that diagnostic only.

## Result version

The canonical Generation-2C result uses:

    result_version = 1

No other result version is valid under this contract.

## Numeric serialization

The evaluator layer may use `Decimal`.

The canonical semantic result artifact must represent every Decimal-valued
field as a finite decimal string using:

    str(decimal_value)

No binary floating-point value is permitted in the canonical result.

No post-evaluation rounding, quantization, normalization, formatting rewrite,
or percentage conversion is permitted unless already required by an upstream
frozen numerical contract.

Integer counts remain JSON integers.

Boolean values remain JSON booleans.

Timestamps are serialized as canonical ISO-8601 strings using the exact
timestamp value represented by the evaluator result.

No timezone inference, shifting, truncation, or rounding is permitted during
result materialization.

## Canonical result hierarchy

The semantic Generation-2C artifact contains exactly the following major
sections:

1. result authority;
2. family concurrency summary;
3. yearly concurrency summaries;
4. strategy exposure summaries;
5. pairwise overlap diagnostics;
6. strategy tail concentration result;
7. contiguous exposure episodes.

The result artifact does not contain portfolio PnL, portfolio weights,
portfolio Sharpe, broker margin, leverage recommendations, or capital
allocation.

## Top-level canonical result

The canonical top-level result must contain:

    result_version

    generation2b_semantic_identity
    generation2b_artifact_identity

    target_risk_fraction

    strategy_hypothesis_ids

    family_concurrency

    yearly_concurrency

    strategy_exposure

    pairwise_overlap

    strategy_tail_concentration

    contiguous_exposure_episodes

## Family concurrency result

The canonical family-concurrency section must preserve every field frozen by
the evaluator's `Generation2CFamilyConcurrencyResult`.

Each distribution summary must preserve:

- minimum;
- median;
- mean;
- p75;
- p90;
- p95;
- p99;
- p999;
- maximum.

The family result must also preserve all required threshold counts and shares.

No field may be silently omitted from the canonical artifact.

## Yearly concurrency result

Every observed calendar year must appear exactly once.

Canonical yearly ordering is ascending numeric calendar year.

Each yearly result preserves every field frozen by
`Generation2CYearlyConcurrencySummary`.

No unobserved calendar year may be inserted.

## Strategy exposure result

The canonical strategy-exposure result contains exactly one result for every
frozen strategy.

Canonical ordering is the exact frozen Generation-2C strategy-family order.

Each result preserves every field frozen by
`Generation2CStrategyExposureSummary`.

No strategy may be omitted because of observed feasibility characteristics.

## Pairwise overlap result

The canonical pairwise-overlap collection contains exactly one unordered pair
for every distinct pair of frozen strategies.

For nine strategies, the complete canonical pair count is:

    9 * 8 / 2 = 36

Each pair is represented canonically as:

    left_strategy_id
    right_strategy_id

where the pair follows frozen family order:

    index(left_strategy_id) < index(right_strategy_id)

Canonical pair ordering is lexicographic by the two family indices, not by
result magnitude.

Each pair preserves:

- signal Jaccard;
- entry Jaccard;
- inclusive exposure-minute Jaccard;
- exposure intersection divided by smaller exposure set.

No self-pair is permitted.

No reversed duplicate pair is permitted.

## Strategy tail concentration result

The canonical tail-concentration section preserves:

- p95 threshold;
- p99 threshold;
- p95 exposure-minute count;
- p99 exposure-minute count;
- all strategy contribution records.

The strategy-contribution ordering remains the ordering already frozen by the
concentration contract:

    ascending strategy identity

Each contribution preserves:

- strategy identity;
- p95 contribution count;
- p95 contribution share;
- p99 contribution count;
- p99 contribution share.

All nine frozen strategies must be present.

## Contiguous exposure episode result

The canonical episode collection preserves every episode produced by the
frozen contiguous-minute episode evaluator.

Canonical ordering is ascending:

1. start timestamp;
2. end timestamp.

Each episode preserves:

- start timestamp;
- end timestamp;
- duration minutes;
- peak active trade count;
- peak active strategy count;
- peak summed position multiplier;
- peak simultaneous full-ATR risk fraction;
- participating strategy identities.

Participating strategy identities retain their existing canonical sorted unique
representation.

No episode ranking, truncation, top-N filtering, or result-dependent exclusion
is part of the canonical semantic artifact.

## Immutability

All canonical result carriers must be immutable frozen dataclasses.

Nested collections that are part of semantic identity must use immutable
representations such as tuples.

Mutable lists and mutable dictionaries must not be exposed as canonical result
state.

Mappings required for evaluation must be converted to deterministic immutable
ordered representations before entering the canonical result.

## Validation

Canonical result construction must reject:

- result versions other than 1;
- malformed SHA-256 identities;
- incorrect frozen Generation-2B semantic identity;
- incorrect frozen Generation-2B artifact identity;
- target risk fraction other than "0.001";
- missing strategies;
- extra strategies;
- wrong complete-family strategy order;
- missing or duplicate yearly results;
- non-ascending yearly ordering;
- incomplete pairwise family coverage;
- self-pairs;
- reversed duplicate pairs;
- malformed decimal strings;
- non-finite decimal strings;
- malformed nested result types;
- mutable substitutes for required immutable semantic collections.

Validation must be structural and authority-preserving.

It must not reinterpret scientific results.

## Semantic identity preimage

Generation-2C semantic identity binds the complete canonical result.

The preimage contains every top-level and nested semantic field defined by this
contract.

No generated identity field is included inside its own preimage.

No filesystem path, creation timestamp, wall-clock execution time, hostname,
temporary directory, Python object representation, or other volatile metadata
belongs to the semantic preimage.

## Canonical JSON encoding

The semantic preimage is encoded as JSON using exactly:

    json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

The semantic identity is:

    "sha256:" + sha256(payload).hexdigest()

Equivalent semantic results must therefore produce identical semantic
identities regardless of object allocation or mapping insertion history.

Any semantic-field change must change the identity unless the two values have
the exact same canonical representation.

## Separation from artifact byte identity

Generation-2C semantic identity and future serialized-file byte identity are
distinct concepts.

This contract freezes only semantic result identity.

A future filesystem writer may compute a byte-level SHA-256 over serialized
artifact bytes, but that byte identity must not replace the semantic identity.

Filesystem serialization and publication require a separate downstream
contract.

## Materializer boundary

A future pure Generation-2C materializer may translate evaluator-layer
`Decimal` values and immutable evaluator results into the canonical result
carriers defined by this contract.

That materializer must:

- perform no filesystem writes;
- perform no scientific recomputation beyond representation translation and
  authority validation;
- preserve evaluator outputs exactly;
- preserve deterministic ordering;
- convert `Decimal` only via `str(value)`;
- reject invalid upstream authority;
- produce deterministic canonical semantic results.

Materializer implementation is not authorized until the canonical result RED
contract exists.

## Runner boundary

No Generation-2C runner, launcher, filesystem writer, or publication step is
authorized by this document.

Runner authority must be introduced only after:

1. canonical result RED tests exist;
2. canonical result implementation is GREEN;
3. semantic identity is verified;
4. pure materialization is separately covered.

## Prohibited adaptations

Canonical result construction must not:

- change the frozen strategy family;
- remove strategies;
- remove exposure minutes;
- remove years;
- filter pairwise relationships;
- truncate episodes;
- change target risk fraction;
- cap position multipliers;
- round Decimal results;
- normalize contribution shares;
- derive portfolio weights;
- derive leverage limits;
- derive broker-capital requirements;
- create portfolio PnL;
- introduce result-dependent ordering.

## Interpretation boundary

The canonical Generation-2C result is an immutable descriptive evidence
artifact.

Its existence does not establish:

- portfolio optimality;
- broker feasibility;
- safe leverage;
- future concurrency;
- realistic portfolio return;
- independent confirmation of underlying market edges.

This contract freezes semantic representation and identity only.
