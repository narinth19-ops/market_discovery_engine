# Generation-2C External Production Source Authority Contract

Status: `FROZEN — EXTERNAL AUTHORITY IMPLEMENTATION NOT YET AUTHORIZED`

## Decision

Generation-2C production code authority will be corrected by separating the
immutable production-source authority carrier from the production source files
whose bytes are being authorized.

The authority carrier must not be embedded in any production source file that
is itself part of the authorized source inventory.

This contract supersedes only the defective self-referential implementation
mechanism described by:

    docs/strategy-research/generation-2c/
        13-corrected-production-code-authority-contract.md

and the confirmed defect recorded by:

    docs/strategy-research/generation-2c/
        14-production-source-authority-self-reference-defect-record.md

All scientific Generation-2C authority remains unchanged.

No Generation-2C production execution or publication is authorized by this
contract alone.

## Why an external authority carrier is required

A production source file cannot safely contain the SHA-256 authority for its
own complete bytes.

Changing the embedded digest changes the file bytes and therefore changes the
digest being asserted.

The corrected authority must therefore satisfy:

    authority carrier bytes
        are outside
    authorized production source bytes

The authority carrier is evidence about the production source set.

It is not part of that source set.

## External authority carrier

The canonical authority carrier will be:

    docs/strategy-research/generation-2c/
        16-production-source-authority-manifest.json

This manifest does not yet exist under this contract.

Its creation requires a separate RED/GREEN authority-manifest milestone.

The manifest must be immutable after freeze except through a new explicitly
authorized authority revision.

## Exact authorized production source inventory

The production source inventory contains exactly six files.

No additional source file is implicitly authorized.

### 1. Production invocation

Path:

    src/research/strategy/
        generation2c_production_invocation.py

SHA-256:

    cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a

### 2. Sized-trade replay ingress

Path:

    src/research/strategy/
        generation2c_sized_trade_replay_ingress.py

SHA-256:

    85608ba0badb4c6bd68f50e219074b5fa2344ba8b0499eef4445458d6139b7ec

### 3. Portfolio-feasibility runner

Path:

    src/research/strategy/
        generation2c_portfolio_feasibility_runner.py

SHA-256:

    1b0eb74a7fc304d75bd9fb3c021803638d918580cf41e188a121945a432d4173

### 4. Portfolio-feasibility evaluator

Path:

    src/research/strategy/
        generation2c_portfolio_feasibility_evaluator.py

SHA-256:

    dd72297e0d58534ad898b688315a22be460cfc42ef454f56afdd647109817197

### 5. Canonical result boundary

Path:

    src/research/strategy/
        generation2c_portfolio_feasibility_result.py

SHA-256:

    a2d7edcfbdd7ad6aa4357cf2257b6b934fa06faaf7cb39af54bfce71de0c05ff

### 6. Publication boundary

Path:

    src/research/strategy/
        generation2c_portfolio_feasibility_publication.py

SHA-256:

    0fe119bbb7c8a33e995f63094639943a587db8907e48b519a2ca428c0899dd99

The six paths and six digests form one exact authority set.

No production source may be added, removed, substituted, or silently ignored.

## Authority-manifest semantics

The external authority manifest must preserve at minimum:

    contract_version
    authority_namespace
    authorized_sources
    authorized_source_count
    authority_identity

`authorized_sources` must preserve an exact deterministic ordered sequence of:

    path
    sha256

The source count must be exactly:

    6

Every SHA-256 must be the lowercase 64-hex digest of raw file bytes.

No text normalization is authorized.

No AST normalization is authorized.

No import normalization is authorized.

No line-ending normalization is authorized.

No whitespace normalization is authorized.

## Manifest semantic identity

The future manifest must define an identity over canonical authority content.

The identity must not depend on:

- current Git HEAD;
- filesystem modification time;
- creation time;
- hostname;
- username;
- absolute repository path;
- runtime process metadata.

The manifest identity must represent only frozen authority semantics.

## Repository authority

Production execution must still verify repository execution state.

Repository authority must include at minimum:

- repository root is valid;
- authorized branch is exact;
- working tree is clean;
- no unauthorized tracked source modification exists;
- no unauthorized untracked production-source shadow exists.

Repository HEAD remains provenance only.

Repository HEAD must not be required to equal a literal digest embedded in
production code.

Later documentation, test, authority, release, or execution-record commits may
exist after the frozen production implementation without invalidating the
six-source byte authority.

## Runtime verification design

The production invocation must not contain the authoritative SHA-256 of its own
complete source bytes.

Instead, runtime verification must:

1. load the external authority manifest;
2. verify the manifest schema exactly;
3. verify its semantic identity;
4. verify the exact six-source inventory;
5. read each authorized source as raw bytes;
6. compute SHA-256 directly over those bytes;
7. compare every digest against the external manifest;
8. fail before ingress or scientific evaluation on any mismatch.

No partial source verification is authorized.

## Verify-before-evaluate order

The corrected production path must preserve this logical ordering:

    requested scientific authority verification
        ->
    repository execution-state verification
        ->
    external authority manifest verification
        ->
    six production source-byte verification
        ->
    historical Generation-2B verification
        ->
    sized-trade replay ingress
        ->
    Generation-2C runner
        ->
    canonical result
        ->
    publication

No Generation-2C evaluator may execute before source authority succeeds.

## Frozen replay authority

The only authorized sized-trade replay remains:

    results/strategy_research/generation_2b/
        trade_level_sizing_replay.json

SHA-256:

    863ebbe8cf601bcca232075cd278f8888dfe38c748529fe7382ba959ca68f523

Semantic identity:

    sha256:8850434c5a2d6aa21f91e53b60181c02527566cdd1b75b49ccf69b052171a182

Replay authority identity:

    sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f

Trade count:

    584914

## Frozen historical Generation-2B authority

The canonical historical Generation-2B artifact remains:

    results/strategy_research/generation_2b/
        corrected_execution_result.json

SHA-256:

    2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Semantic identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

## Frozen Generation-2C scientific authority

Target risk remains exactly:

    "0.001"

The frozen nine-strategy family and order remain unchanged.

No strategy, trade, timestamp, multiplier, target risk, quantile, ordering,
metric, diagnostic definition, or scientific parameter is changed by this
authority correction.

## Canonical production destination

The only authorized Generation-2C production destination remains:

    results/strategy_research/generation_2c/
        portfolio_feasibility_result.json

This contract must not create that artifact.

## Prohibited authority designs

The next implementation must not:

- embed the invocation file's own complete-byte SHA-256 in that file;
- require `HEAD == embedded_commit`;
- accept arbitrary current source bytes;
- trust only Git cleanliness without source verification;
- inspect fewer than all six source files;
- derive authority from modification timestamps;
- normalize source before hashing;
- weaken verify-before-evaluate;
- change Generation-2C scientific inputs;
- execute production while authority remains RED.

## Supersession boundary

Contract 13 remains historical evidence of the attempted correction and its
frozen source inventory.

Contract 14 records why its direct in-source implementation is unsatisfiable.

This contract supersedes only the authority-carrier shape.

It does not erase or rewrite either historical record.

## Required development sequence

The next work must preserve:

    design
        ->
    RED test
        ->
    GREEN implementation
        ->
    focused tests
        ->
    full G2C regression
        ->
    authority verification
        ->
    commit
        ->
    release preflight
        ->
    production execution

Production execution remains prohibited before completion of that sequence.

## Next milestone

The next authorized milestone is:

    Generation-2C External Production Source Authority Manifest RED Phase

That RED phase must freeze the exact manifest schema, six-source inventory,
canonical identity semantics, raw-byte verification behavior, and
verify-before-evaluate binding.

It must stop before GREEN.
