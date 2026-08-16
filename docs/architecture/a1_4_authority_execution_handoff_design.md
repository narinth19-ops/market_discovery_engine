# A1.4 Authority Execution Handoff Design Review

Status:
READY FOR DESIGN APPROVAL

Scope: Generation 2 Temporal Stability, A1 authority execution handoffs

This specification freezes ownership and validation responsibilities between the already-closed A1 contracts and their execution consumers. It defines no implementation, creates no RED contract, and changes no scientific semantics.

## 1. Authority Chain Closure

The closed authority progression is:

```text
Source Artifact
    -> Source Authority Evidence
    -> Validated Authority Result
    -> Validated Physical Dataset
    -> Logical View Consumption
    -> Runtime Observation
    -> Manifest Execution Authority (S21)
```

This is a trust progression, not a claim that every adjacent object is produced by the same operation. In particular, runtime observations bind the execution and frozen-input identities that lead to a package; they do not consume logical-view rows directly.

All identities described below are deterministic `sha256:<64 lowercase hexadecimal>` identities. Their preimages use UTF-8 canonical JSON with sorted keys, nonfinite values prohibited, and compact separators. Operational paths, timestamps, process metadata, object addresses, and `repr()` are forbidden identity inputs.

| Transition | Input identity | Output identity | Owning boundary | Trusted evidence | Validation responsibility | Forbidden bypass |
|---|---|---|---|---|---|---|
| Source Artifact -> Source Authority Evidence | SHA-256 of exact artifact bytes plus the bound `source_id` | Artifact-attestation identity | Artifact attestation authority | Exact bytes digest, source binding, issuer identity, authority and schema versions | Issuer creates evidence; independent verifier validates issuer, projection, identity, and source binding | Caller declaring its own expected digest |
| Source Authority Evidence -> Validated Authority Result | Verified artifact-attestation identity | Source-authority-result identity | `validate_source_authority()` | Verified attestation, descriptor-bound acquisition evidence, exact bytes, observed digest, registry contract | Acquire bytes from a nonsymlink regular file and prove equality with the attested digest | Direct construction or path-only validation |
| Validated Authority Result -> Validated Physical Dataset | Source-authority-result identity | Physical-dataset identity | `validate_physical_schema()` | Validated authority result, physical schema, source schema version, raw bytes | Validate representation and values; bind parsed rows and schema metadata to exact source bytes | Caller-created authority result or fabricated parsed rows |
| Validated Physical Dataset -> Logical View Consumption | Physical-dataset identity | Logical-view identity | Logical-view builder | Attested physical dataset identity, logical contract, ordered input identities | Validate relational semantics and compute deterministic output identity | Directly constructed physical dataset or identity reuse after mutation |
| Validated Cohort View -> Logical Join | Cohort-view identity | Joined logical-view identity | Logical join builder | Attested cohort identity, attested physical identity, join contract | Verify input identities and compute joined output identity | Caller-created cohort identity |
| Logical View Consumption -> Runtime Observation | Frozen input identities, scientific run identity, implementation identity | Runtime-authority evidence identity and runtime-observation identity | Runtime authority issuer/verifier, then runtime package builder | Issuer evidence and exact package-tree evidence | Bind authorized execution context to filesystem acquisition; do not infer authority from logical data | Treating arbitrary hashes as issuer evidence |
| Runtime Observation -> Manifest Execution Authority | Validated S21 package-observation identity and package contract identity | Manifest-execution-result identity | S21 manifest execution authority | Exact manifest bytes, package entries, manifest/package authorities, run identity | Execute canonical manifest and artifact-binding validation | Treating package-tree validity as manifest semantic validity |

No downstream boundary may manufacture an upstream identity or repair upstream evidence. A failed transition produces no partially validated output carrier.

## 2. Carrier Ownership Matrix

| Carrier | Producer | Consumer | Trusted evidence | Validation responsibility | Forbidden states and bypasses |
|---|---|---|---|---|---|
| `ValidatedAuthorityResult` | `validate_source_authority()` only | `validate_physical_schema()` | Exact raw bytes, observed SHA-256, descriptor-bound acquisition evidence, verified source contract and artifact-attestation bindings | Preserve exact acquired bytes and bind them to source, contract, schema, attestation, and result identities | Direct construction; caller-supplied digest without verified authority evidence; nonexistent or substituted path represented as validated |
| `ValidatedPhysicalDataset` | `validate_physical_schema()` only | Logical-view builders | Validated source authority, exact physical schema and version, retained immutable bytes, immutable parsed rows | Bind rows, field inventory, cardinality, schema version, digest, and source-authority identity into the physical-dataset identity | Fabricated rows; changed bytes with an old digest; schema or field-inventory mismatch; direct construction |
| `ValidatedCohortView` | `build_validated_cohort_view()` only | Logical join builders | Validated physical-dataset identity, cohort logical contract, ordered records and identity payload | Prove filtering, ordering, cardinality, and deterministic identity | Caller-created identity; changed records or inputs after identity creation |
| `ValidatedLogicalView` | Dedicated logical builders only | Downstream temporal-stability consumers | Ordered input identities, complete output payload, logical contract and version | Prove join/filter semantics, output ordering/cardinality, and output identity | Modified records, field inventory, contract version, or input identities after identity creation |
| `RuntimeObservationAuthority` | Runtime authority issuer followed by an independent verifier | Runtime authority and package validation | Verified issuer evidence, execution and scientific identities, implementation identity, package identity, frozen-input identities, runtime contract binding | Carry a verification result; it does not authenticate itself | Manual construction; `authenticated=True` without proof; syntactically valid but unissued hashes |
| `RuntimePackageObservation` | `build_runtime_package_observation()` only | Runtime comparison and S21 future-package validation | Verified runtime authority, two-pass filesystem evidence, exact inventory, exact entry bytes and hashes, mutation evidence | Bind acquired package-tree evidence to the authorized runtime invocation | Manual construction; fabricated entries; single-pass acquisition; changed authority or entries after construction |

Carrier immutability prevents mutation after construction but does not by itself prove authorized construction. Consumers must require the producer-owned attestation or result identity, not merely a frozen dataclass with the same shape.

## 3. Source Authority Boundary

### `expected_sha256` ownership

The current operation proves “artifact bytes equal the caller-supplied digest.” It does not prove “the caller-supplied digest is authoritative for this source.”

The frozen rule is that `expected_sha256` belongs exclusively to an artifact attestation authority. The caller may transport verified authority evidence but may not originate, replace, or override the digest.

The artifact attestation issuer owns:

- exact `source_id` and raw SHA-256 expected for the artifact;
- authority kind and issuer identity;
- A1 contract version and source schema version;
- deterministic attestation identity;
- evidence that the attestation is approved for execution consumption.

It does not parse physical content or produce physical rows.

Source validation consumes verified immutable evidence containing source identity, expected raw digest, authority/schema versions, issuer identity, attestation identity, and verification status. The digest is copied exactly. Normalization, coercion, filename inference, registry fallback, and caller override are prohibited.

Before filesystem access, verification establishes that the carrier and identity are exact, the issuer is authorized for the source, versions match the registry, the digest is canonical, and evidence is unchanged. Acquisition then owns descriptor-bound regular-file validation, byte acquisition, digest calculation, and comparison to the verified digest. Direct construction of a validated result is forbidden.

## 4. Physical Handoff Boundary

`validate_physical_schema()` owns the only authorized transition from a validated source result to a validated physical dataset.

| Fact | Owner | Frozen invariant |
|---|---|---|
| `raw_bytes` | Source acquisition, preserved by physical validation | Exact immutable bytes retained without reacquisition, replacement, or normalization |
| `sha256` | Source acquisition, revalidated at physical handoff | `sha256(raw_bytes) == sha256 field` |
| `byte_count` | Source acquisition, revalidated at physical handoff | `byte_count == len(raw_bytes)` with exact integer semantics |
| `source_schema_version` | `source_contract_registry.py` | Originates from resolved source contract and matches source attestation; caller cannot override it |
| Parsed rows | Physical parser | Originate only from validation of retained bytes under the resolved physical schema |

The physical-dataset identity binds source ID, source-authority-result identity, raw-byte digest and byte count, A1 contract and source schema versions, physical format, ordered field inventory, and immutable typed rows.

Artifact paths do not enter scientific or dataset identity. Acquisition evidence may preserve them for audit, but operational paths are non-authoritative.


## 5. Logical View Boundary Decision

### Frozen decision

Logical views trust validated upstream carriers. They do not reacquire raw bytes, reopen source paths, rerun physical parsing, or reconstruct upstream authority evidence.

Trust is conditional rather than structural. Before consuming an upstream carrier, a logical builder verifies:

- the exact producer-owned carrier type and producer attestation;
- the expected source ID and physical-dataset identity;
- the A1 contract version and source schema version;
- the complete ordered input-identity inventory;
- the logical contract identity and version;
- deterministic output ordering, cardinality, payload, and identity.

A frozen dataclass that merely has compatible fields is not trusted. A shape-compatible forged carrier, a directly constructed carrier, or a carrier whose payload no longer reproduces its identity is rejected before logical processing.

### Responsibility separation

The physical boundary owns byte correctness, physical serialization, parsing, physical field/type validation, and the physical-dataset identity. The logical boundary owns relational meaning: selection, filtering, joining, logical ordering, logical cardinality, and deterministic logical-view identity.

Logical builders may validate the integrity of the upstream carrier and its identity projection. They must not repeat source acquisition or assume authority over physical bytes. They also must not normalize, repair, reorder, or silently drop upstream records to make a logical contract pass.

## 6. Runtime Authority Boundary

### Metadata is not proof

`authenticated=True` is metadata and cannot establish runtime authority. Authentication exists only when independently verifiable issuer evidence binds the exact runtime facts consumed by the operation.

The frozen chain is:

```text
Runtime Authority Issuer
    -> Runtime Authority Evidence
    -> Independent Runtime Authority Verification
    -> RuntimeObservationAuthority
    -> RuntimePackageObservation
```

The issuer owns the approved association among:

- execution identity;
- scientific run identity;
- implementation identity;
- package identity;
- generation and runtime contract versions;
- ordered frozen-input identities;
- relevant contract, inventory, and source-role versions.

The issuer does not observe the filesystem or validate package contents. The verifier independently validates the exact evidence type, issuer identity, authority version, evidence identity, registry binding, field inventory, and deterministic identity projection. Only a successful verification can produce a `RuntimeObservationAuthority`.

The package observation boundary then validates the verified authority before any filesystem access and binds its observation to that authority. Missing evidence, a forged identity, an unknown issuer, changed metadata, an unsupported version, or a manually asserted Boolean authentication flag fails closed and produces no observation.

Runtime authority identity excludes timestamps, hostnames, process IDs, environment variables, filesystem paths, callable addresses, and other runtime-dependent facts.

## 7. S21 Manifest Execution Authority

### Boundary separation

`RuntimePackageObservation` proves package-tree observation integrity. It owns exact inventory acquisition, entry bytes and hashes, path/file-type rules, two-pass mutation detection, and binding to the verified runtime authority and package contract. It does not prove that a manifest is semantically valid.

S21 manifest execution authority is a separate transition:

```text
RuntimePackageObservation
    + exact manifest bytes
    + verified manifest/package authorities
    -> Validated Manifest Execution Result
```

Its input must include the exact validated package observation, the manifest bytes already present in that observation, the manifest contract identity and version, the package contract identity, and the scientific run identity. It must not reacquire the manifest from the filesystem.

S21 validates:

- strict UTF-8 and the frozen BOM policy;
- canonical JSON parsing with duplicate keys rejected;
- exact manifest schema version and top-level key inventory;
- ordered artifact inventory and deterministic ordering;
- manifest self-exclusion from its declared artifact inventory;
- exact artifact paths, byte counts, and SHA-256 values against observation entries;
- exact manifest-byte equality with the corresponding observed entry;
- scientific run, package, and contract identity bindings;
- deterministic manifest-execution-result identity.

The validated result owns only proof that the observed package satisfies the closed S21 manifest semantics. It does not publish, persist, repair, regenerate, or infer a manifest.

Forbidden shortcuts include accepting non-JSON manifests, missing or extra artifacts, reordered or duplicated inventory, digest declarations without observed bytes, caller-interpreted manifest objects, filesystem reacquisition, and treating a valid package observation as proof of manifest semantic success.

## 8. Forbidden States

| Forbidden state | Detection boundary | Required outcome |
|---|---|---|
| Caller supplies an expected digest without verified artifact attestation | Source authority | Reject before filesystem access |
| Source evidence has a valid shape but an unknown issuer or altered identity | Source authority verifier | Reject; no `ValidatedAuthorityResult` |
| Validated carrier is directly constructed or replaced by a compatible subclass | Every carrier consumer | Exact-type/attestation rejection |
| Acquired bytes change while the old digest or byte count is retained | Source and physical handoff | Identity/invariant failure |
| Parsed rows are caller-fabricated or do not originate from retained bytes | Physical validation | Reject; no physical dataset |
| Source schema version or field inventory differs from registry authority | Physical validation | Reject mismatch |
| Logical input payload changes after its identity was created | Logical builder | Reject identity mismatch |
| Logical identity is caller-created, copied, or reused for different records | Logical builder | Reject forged identity |
| Logical builder reacquires files or reparses source bytes | Logical boundary | Prohibited implementation state |
| Runtime carrier sets `authenticated=True` without issuer evidence and independent verification | Runtime verifier | Reject fake authority |
| Runtime evidence uses unknown issuer, changed frozen inputs, or forged package identity | Runtime verifier | Reject before package observation |
| Package observation is manually constructed or based on a single acquisition pass | Runtime package observation | Reject or prohibit construction |
| Manifest digest is supplied without exact observed manifest bytes | S21 execution | Reject |
| Manifest JSON has duplicate keys, invalid encoding, unknown schema, or noncanonical structure | S21 execution | Reject |
| Manifest inventory is missing, extra, duplicated, reordered, self-inclusive, or disagrees with observed entries | S21 execution | Reject |
| Any boundary normalizes, repairs, infers, or silently substitutes evidence | Owning boundary | Fail closed; no partial carrier |
| Identity depends on path, time, process, environment, object address, or `repr()` | Identity owner | Reject unsupported identity input |

## 9. RED Test Plan

RED is not authorized by this document. After explicit design approval, add exactly the following 27 adversarial contract tests without production changes.

### Source authority — 5 tests

1. Reject a caller-owned `expected_sha256` without verified artifact attestation.
2. Reject artifact evidence with a forged or unknown issuer identity.
3. Reject validly shaped evidence whose attestation identity does not reproduce.
4. Reject substituted bytes that retain the previously attested digest metadata.
5. Prove failure occurs before filesystem acquisition when authority evidence is invalid.

### Physical handoff — 5 tests

6. Reject when `sha256(raw_bytes)` differs from the carried SHA-256.
7. Reject when `byte_count` differs from `len(raw_bytes)`.
8. Reject a source schema version not supplied by the registry authority.
9. Reject fabricated parsed rows that cannot be attributed to validated parser output.
10. Reject a physical dataset whose field inventory or schema binding differs from the contract.

### Logical views — 4 tests

11. Reject a directly constructed or shape-compatible forged physical carrier.
12. Reject caller-created cohort or logical-view identities.
13. Reject changed logical records or input identities after identity creation.
14. Prove logical construction consumes validated carriers without filesystem reacquisition.

### Runtime authority — 5 tests

15. Reject `authenticated=True` without issuer evidence.
16. Reject runtime evidence from an unknown issuer.
17. Reject a runtime evidence identity that does not reproduce.
18. Reject changed package, implementation, or frozen-input bindings.
19. Prove invalid authority fails before package filesystem observation.

### S21 manifest execution — 8 tests

20. Reject manifest bytes that are invalid under strict UTF-8/BOM policy.
21. Reject duplicate JSON keys or an unsupported manifest schema version.
22. Reject missing, extra, duplicated, or reordered artifact inventory.
23. Reject a manifest that includes itself in the artifact inventory.
24. Reject artifact digest or byte-count declarations that disagree with package observation.
25. Reject caller-parsed manifest data without exact observed manifest bytes.
26. Reject scientific run, package contract, or manifest contract identity mismatch.
27. Prove package-tree observation success alone cannot create a validated manifest execution result.

## 10. Non-goals

This design does not:

- modify or reinterpret ADR-0004;
- change the Generation 1 claim boundary or any frozen Generation 1 artifact;
- redesign publication architecture or add publication behavior;
- change temporal-stability scientific contracts, statistics, reconciliation semantics, or market claims;
- add or modify source schemas, logical-view semantics, primitive contracts, primitive handlers, dispatch, execution, scheduling, replay, persistence, or reporting;
- move registry lookup into immutable domain carriers;
- move physical data inspection into contract-domain validation;
- introduce dynamic source binding or caller-selected authority;
- merge source, physical, logical, runtime, and manifest authority into one carrier;
- use operational paths, timestamps, environment, process state, or runtime object identity in deterministic identities;
- normalize, repair, infer, default, coerce, or silently reinterpret evidence;
- redesign the closed A7 execution-evidence architecture.

## Design Decision

This document is ready for architecture approval. It authorizes no RED tests, production implementation, artifact materialization, or commit. RED may begin only after the ownership and invariant freeze above is explicitly approved.
