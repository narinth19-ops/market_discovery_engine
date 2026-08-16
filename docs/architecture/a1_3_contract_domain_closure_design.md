# A1.3 Contract Domain Closure Design

Status: DESIGN REVIEW

Scope: Generation 2 Temporal Stability, A1 Source Contract Registry / Physical Schema Validation

This note freezes the contract-domain closure required before A1.3 RED. It does not change source contracts, scientific identity, Generation 1 artifacts, or the ADR-0004 boundary.

## 1. Contract-domain ownership boundary

### `source_contract_domain.py`

Owns locally decidable contract validity:

- immutable carrier shape and exact carrier types;
- closed policy vocabularies defined in this note;
- exact scalar carrier rules, including rejection of `bool` where an exact integer is required;
- relationships among fields held by the same carrier;
- physical-schema field ordering and uniqueness;
- references from `DatasetContract.grain`, `key`, and `ordering` to fields in the enclosing `PhysicalSchemaContract`;
- compatibility among a field's physical type, scalar domain, finite policy, enum inventory, nullability, and range declaration where the rule can be decided without reading data or consulting a registry;
- logical-view operation shape and relationships among declarations carried by one logical-view object;
- frozen runtime contract structure that can be validated without observing a filesystem.

The domain module must reject an invalid object at construction. It must not repair, normalize, coerce, or resolve external authority.

### `physical_schema_validation.py`

Owns validation of supplied physical content against an already-valid contract:

- decoding exact bytes according to the serialization contract;
- BOM, newline, final-newline, header, row, and document-shape inspection;
- lexical parsing and value-domain validation;
- enum membership and range evaluation;
- duplicate, missing, extra, ordering, and cardinality evaluation over actual records;
- deterministic validation failures for observed data.

It does not define new contract vocabulary and must not make an invalid domain carrier valid.

### `logical_views.py`

Owns deterministic evaluation of an already-authorized logical-view contract over supplied, validated inputs:

- filter and join evaluation;
- typed equality;
- output ordering;
- duplicate/conflict evaluation;
- cardinality evaluation;
- logical-view identity construction from the frozen identity contract.

It does not discover source contracts, repair logical declarations, or infer field bindings.

### `source_contract_registry.py`

Owns global authority assembly and cross-contract consistency:

- canonical S01-S21 inventory and uniqueness;
- canonical physical-schema, runtime-observation, and logical-view inventories;
- source and schema version binding;
- resolution of logical input IDs to registered source contracts or logical views;
- validation that filter/join fields exist in their resolved input authorities;
- validation that logical grain, key, ordering, cardinality identity fields, and complete-row payload fields exist in the authorized output schema;
- S08/S09 symmetric runtime pairing;
- S21 future package and manifest authority binding;
- exact canonical registry instances and registry-wide identity relationships.

Registry validation must not inspect physical dataset contents. A locally invalid carrier must be rejected by the domain before registry assembly.

## 2. Closed vocabulary decisions

These inventories are closed to the values already present in the verified A1 registry. Adding a value is a contract-semantics change and requires a separate design review.

### Dataset policies

| Field | Authorized values |
|---|---|
| `duplicate_policy` | `REJECT_IDENTICAL_AND_CONFLICTING` |
| `missing_policy` | `REJECT` |
| `extra_policy` | `REJECT` |

The values are exact and case-sensitive. No aliases, trimming, case conversion, fallback, or normalization are permitted.

`expected_cardinality`, when present, must be an exact nonnegative `int`; `bool` is prohibited.

The enclosing `PhysicalSchemaContract` must require every grain, key, and ordering field name to occur exactly once in its physical field inventory. Dataset tuples remain ordered and duplicate-free. This rule is local to the enclosing schema and requires no registry lookup.

### Serialization policies

| Field | Authorized values |
|---|---|
| `encoding` | `UTF-8` |
| `bom_policy` | `PROHIBITED` |
| `newline_policy` | `LF` |
| `final_newline` | exact `True` |

These values apply to both currently authorized physical formats, `CSV` and `JSON`. Domain validation owns the declaration closure; physical validation owns inspection of actual bytes.

### Manifest package scopes

`ManifestRole.package_scope` is closed to:

- `current_preregistration_package`
- `future_temporal_result_package`

Values are exact and case-sensitive. `ManifestRole` continues to require `interchangeable is False`. The registry owns uniqueness and the canonical mapping from scope to filename; the carrier owns rejection of an undeclared scope.

### Field finite policy

`FieldContract.finite_policy` is closed to:

- `NOT_APPLICABLE`
- `FINITE_ONLY`
- `FINITE_OR_NULL`
- `DECLARED_STATE_COMPATIBLE`

The locally decidable compatibility rules are:

| Finite policy | Required field declaration |
|---|---|
| `NOT_APPLICABLE` | `physical_type` is not `FLOAT` and the scalar domain is neither `FiniteBinary64` nor `Binary64` |
| `FINITE_ONLY` | `physical_type == "FLOAT"` and `scalar_domain == "FiniteBinary64"` |
| `FINITE_OR_NULL` | `physical_type == "FLOAT"`, `scalar_domain == "FiniteBinary64"`, and `nullable is True` |
| `DECLARED_STATE_COMPATIBLE` | `physical_type == "FLOAT"`, `scalar_domain == "Binary64"`, and `nullable is True` |

`FINITE_ONLY` may be nullable because the current registry contains an explicitly nullable finite value whose non-null members must remain finite. Actual null and nonfinite value handling remains in physical validation.

### Field enum semantics

Enum closure is exact:

- `scalar_domain == "Enum"` requires a nonempty, ordered, duplicate-free `enum_values` tuple;
- a scalar domain other than `Enum` requires `enum_values == ()`;
- an enum field requires `lexical_grammar == "exact enum token"`;
- the currently authorized enum physical representations are `TEXT` and `JSON_STRING`;
- tokens are exact UTF-8 strings; domain validation must not trim, fold case, coerce, or infer aliases;
- `nullable` and enum token inventory remain distinct declarations: nullability does not implicitly add or remove an enum token;
- physical validation owns membership checks for actual supplied values.

### Exact integer declarations

All integer metadata in the domain must use exact integers. In particular, `FieldContract.ordinal`, dataset cardinality, and contract/schema versions must reject Boolean values even though `bool` is an `int` subclass in Python.

## 3. Forbidden states

The following states are currently constructible but are invalid under this design and must become fail-closed after RED approval:

1. `FieldContract(ordinal=True, ...)`.
2. An `Enum` scalar domain with an empty `enum_values` inventory.
3. A non-enum scalar domain with a nonempty `enum_values` inventory.
4. An unknown or incompatible `finite_policy`.
5. An unknown `duplicate_policy`, `missing_policy`, or `extra_policy`.
6. `DatasetContract(expected_cardinality=False, ...)`.
7. A serialization declaration using an encoding, BOM policy, newline policy, or final-newline state outside the frozen inventory.
8. A dataset grain, key, or ordering field absent from its enclosing physical schema.
9. A logical filter or join field absent from the resolved input authority.
10. A logical grain, key, ordering, identity, or complete-row field absent from its authorized output schema.
11. A manifest package scope outside the two frozen scopes.

Items 1-8 and 11 are locally decidable domain failures. Items 9-10 require registry-owned cross-authority resolution and must be rejected during registry assembly, before logical-view evaluation.

## 4. Explicit non-goals

The following responsibilities must not move into domain validation:

- runtime registry lookup or lookup of a source ID in `SOURCE_CONTRACTS`;
- inspection, decoding, parsing, or validation of physical data bytes;
- filesystem access or runtime observation;
- dynamic source binding or discovery of logical-view inputs;
- evaluation of filters, joins, ordering, duplicates, or cardinality over rows;
- generation of logical-view or scientific identities;
- mutation, normalization, repair, or coercion of declarations or data;
- schema additions or changes to existing scientific meaning;
- changes to Generation 1 frozen artifacts or ADR-0004 boundaries.

## 5. RED test plan

After design approval, add RED coverage only. Production changes remain prohibited until the RED failures are reviewed.

Proposed test file:

`tests/research/temporal_stability/test_source_contract_domain_closure.py`

Tests to add:

1. Reject Boolean and non-exact integer ordinals.
2. Reject Boolean and non-exact dataset cardinalities.
3. Accept only the frozen dataset policy inventory; reject case variants and surrounding whitespace.
4. Accept only `UTF-8`, `PROHIBITED`, `LF`, and exact `True` serialization declarations.
5. Reject each unsupported manifest package scope while preserving the two canonical scopes.
6. Accept each frozen finite policy with every currently authorized compatible declaration.
7. Reject unknown finite policies and each incompatible physical-type/scalar-domain/nullability combination.
8. Require a nonempty enum inventory for `Enum` fields.
9. Reject enum inventories on non-enum fields.
10. Reject enum lexical grammars other than `exact enum token` and reject unsupported enum physical representations.
11. Reject physical schemas whose grain, key, or ordering references an absent field.
12. Preserve valid registered physical schemas unchanged.
13. Through registry validation, reject logical filter and join fields absent from their resolved input authorities.
14. Through registry validation, reject logical grain, key, ordering, identity, and complete-row fields absent from the authorized output schema.
15. Prove no test relies on normalization, registry lookup inside domain carriers, physical-data inspection, or dynamic source binding.

No RED test may alter the canonical registry inventory or assert new schema semantics.

## Design decision

A1.3 contract-domain closure may proceed to RED only after this ownership split and the frozen vocabularies above are approved.
