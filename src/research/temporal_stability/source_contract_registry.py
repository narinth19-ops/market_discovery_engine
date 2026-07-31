from __future__ import annotations

from types import MappingProxyType
from typing import Final, Mapping

from src.research.temporal_stability.source_contract_domain import (
    AuthorityBinding,
    DatasetContract,
    FieldContract,
    LogicalViewContract,
    ManifestRole,
    PhysicalSchemaContract,
    SerializationContract,
    SourceCategory,
    SourceContract,
)


_CONTRACT_VERSION: Final = 1


def _authority(
    producer: str,
    *,
    identity_bearing: bool,
    source_schema_version: int | None,
) -> AuthorityBinding:
    return AuthorityBinding(
        authority_type="frozen_a1_contract",
        producer=producer,
        a1_contract_version=_CONTRACT_VERSION,
        source_schema_version=source_schema_version,
        identity_bearing=identity_bearing,
    )


def _field(
    ordinal: int,
    name: str,
    scalar_domain: str = "UTF8Text",
    *,
    physical_type: str = "TEXT",
    lexical_grammar: str = "strict UTF-8 text",
    nullable: bool = False,
    finite_policy: str = "NOT_APPLICABLE",
    enum_values: tuple[str, ...] = (),
    range_constraint: str | None = None,
) -> FieldContract:
    return FieldContract(
        ordinal=ordinal,
        name=name,
        physical_type=physical_type,
        scalar_domain=scalar_domain,
        lexical_grammar=lexical_grammar,
        nullable=nullable,
        finite_policy=finite_policy,
        enum_values=enum_values,
        range_constraint=range_constraint,
    )


_CSV_SERIALIZATION = SerializationContract(
    encoding="UTF-8",
    bom_policy="PROHIBITED",
    newline_policy="LF",
    final_newline=True,
)
_JSON_SERIALIZATION = SerializationContract(
    encoding="UTF-8",
    bom_policy="PROHIBITED",
    newline_policy="LF",
    final_newline=True,
)


def _physical_schema(
    format: str,
    fields: tuple[FieldContract, ...],
    *,
    grain: tuple[str, ...],
    key: tuple[str, ...],
    ordering: tuple[str, ...],
    expected_cardinality: int,
) -> PhysicalSchemaContract:
    return PhysicalSchemaContract(
        format=format,
        fields=fields,
        dataset=DatasetContract(
            grain=grain,
            key=key,
            ordering=ordering,
            expected_cardinality=expected_cardinality,
            duplicate_policy="REJECT_IDENTICAL_AND_CONFLICTING",
            missing_policy="REJECT",
            extra_policy="REJECT",
        ),
        serialization=(
            _CSV_SERIALIZATION if format == "CSV" else _JSON_SERIALIZATION
        ),
    )


def _contract(
    contract_id: str,
    canonical_name: str,
    category: SourceCategory,
    producer: str,
    *,
    persisted: bool,
    in_scientific_identity: bool,
    in_run_identity: bool,
    in_child_package_identity: bool,
    physical_schema: PhysicalSchemaContract | None = None,
    source_schema_version: int | None = None,
) -> SourceContract:
    return SourceContract(
        contract_id=contract_id,
        canonical_name=canonical_name,
        category=category,
        authority=_authority(
            producer,
            identity_bearing=(
                in_scientific_identity
                or in_run_identity
                or in_child_package_identity
            ),
            source_schema_version=source_schema_version,
        ),
        persisted=persisted,
        in_scientific_identity=in_scientific_identity,
        in_run_identity=in_run_identity,
        in_child_package_identity=in_child_package_identity,
        physical_schema=physical_schema,
    )


_S02_SCHEMA = _physical_schema(
    "CSV",
    (
        _field(1, "lineage_id"),
        _field(2, "candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(3, "candidate_selected", "Boolean", lexical_grammar="True or False"),
        _field(4, "membership_status", "Enum", lexical_grammar="exact enum token", enum_values=("matched",)),
        _field(5, "relationship"),
        _field(6, "canonical_pattern", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(7, "canonical_rank", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
        _field(8, "canonical_selection_reason"),
        _field(9, "cluster_id", nullable=True),
        _field(10, "cluster_representative", "CandidateID", lexical_grammar="canonical candidate grammar", nullable=True),
        _field(11, "similarity_to_representative", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", nullable=True, finite_policy="FINITE_ONLY", range_constraint="0<=value<=1"),
    ),
    grain=("lineage_id",),
    key=("lineage_id",),
    ordering=("lineage_id ascending",),
    expected_cardinality=6130,
)

_S03_SCHEMA = _physical_schema(
    "CSV",
    (
        _field(1, "count", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="finite exact-integer decimal", range_constraint=">=0"),
        _field(2, "mean_r", "Binary64", physical_type="FLOAT", lexical_grammar="binary64 decimal or declared nonfinite token", nullable=True, finite_policy="DECLARED_STATE_COMPATIBLE"),
        _field(3, "median_r", "Binary64", physical_type="FLOAT", lexical_grammar="binary64 decimal or declared nonfinite token", nullable=True, finite_policy="DECLARED_STATE_COMPATIBLE"),
        _field(4, "win_rate", "Binary64", physical_type="FLOAT", lexical_grammar="binary64 decimal or declared nonfinite token", nullable=True, finite_policy="DECLARED_STATE_COMPATIBLE"),
        _field(5, "gross_profit", "Binary64", physical_type="FLOAT", lexical_grammar="binary64 decimal or declared nonfinite token", nullable=True, finite_policy="DECLARED_STATE_COMPATIBLE"),
        _field(6, "gross_loss", "Binary64", physical_type="FLOAT", lexical_grammar="binary64 decimal or declared nonfinite token", nullable=True, finite_policy="DECLARED_STATE_COMPATIBLE"),
        _field(7, "profit_factor", "Binary64", physical_type="FLOAT", lexical_grammar="binary64 decimal or declared nonfinite token", nullable=True, finite_policy="DECLARED_STATE_COMPATIBLE"),
        _field(8, "train_start_year", "Integer", physical_type="INTEGER", lexical_grammar="canonical base-10 integer"),
        _field(9, "train_end_year", "Integer", physical_type="INTEGER", lexical_grammar="canonical base-10 integer"),
        _field(10, "test_year", "Year", physical_type="INTEGER", lexical_grammar="canonical base-10 year", range_constraint="2016<=value<=2026"),
        _field(11, "q1_atr", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(12, "q2_atr", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(13, "q1_range_compression", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(14, "q2_range_compression", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(15, "q1_parkinson_volatility", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(16, "q2_parkinson_volatility", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(17, "candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
    ),
    grain=("candidate", "test_year"),
    key=("candidate", "test_year"),
    ordering=("source row order; non-scientific",),
    expected_cardinality=12375,
)

_S04_SCHEMA = _physical_schema(
    "CSV",
    (
        _field(1, "candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(2, "years_tested", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
        _field(3, "total_trades", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(4, "mean_profit_factor", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(5, "median_profit_factor", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(6, "mean_r", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(7, "profitable_years", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(8, "consistency", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY", range_constraint="0<=value<=1"),
        _field(9, "robustness_score", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(10, "sample_size", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(11, "mean_return", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(12, "effect_size", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY"),
        _field(13, "statistical_power", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY", range_constraint="0<=value<=1"),
        _field(14, "p_value", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY", range_constraint="0<=value<=1"),
        _field(15, "fdr_rank", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
        _field(16, "fdr_threshold", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY", range_constraint="0<=value<=1"),
        _field(17, "adjusted_p_value", "FiniteBinary64", physical_type="FLOAT", lexical_grammar="finite binary64 decimal", finite_policy="FINITE_ONLY", range_constraint="0<=value<=1"),
        _field(18, "is_significant", "Boolean", lexical_grammar="True or False"),
    ),
    grain=("candidate",),
    key=("candidate",),
    ordering=("candidate ascending",),
    expected_cardinality=1125,
)

_S06_SCHEMA = _physical_schema(
    "CSV",
    (
        _field(1, "group_identity_sha256", "SHA256", lexical_grammar="sha256: plus 64 lowercase hex"),
        _field(2, "candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(3, "member_ordinal", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
    ),
    grain=("group_identity_sha256", "candidate"),
    key=("group_identity_sha256", "candidate"),
    ordering=("group identity ascending", "member ordinal ascending"),
    expected_cardinality=1953,
)

_S10_SCHEMA = _physical_schema(
    "CSV",
    (
        _field(1, "child_candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(2, "child_depth", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
        _field(3, "removed_property_name"),
        _field(4, "removed_property_value"),
        _field(5, "parent_candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(6, "parent_depth", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(7, "child_source_run_id", "SHA256", lexical_grammar="sha256: plus 64 lowercase hex"),
        _field(8, "lattice_run_id", "SHA256", lexical_grammar="sha256: plus 64 lowercase hex"),
        _field(9, "contract_version", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
        _field(10, "canonicalization_version", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
    ),
    grain=("child_candidate", "removed_property_name"),
    key=("child_candidate", "removed_property_name"),
    ordering=("child candidate ascending", "removed property ascending"),
    expected_cardinality=4500,
)

_S11_SCHEMA = _physical_schema(
    "CSV",
    (
        _field(1, "edge_identity_hash", "SHA256", lexical_grammar="sha256: plus 64 lowercase hex"),
        _field(2, "child_candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(3, "child_depth", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
        _field(4, "parent_candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(5, "parent_depth", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(6, "removed_property"),
        _field(7, "removed_property_value"),
        _field(8, "scheduled_year_count", "PositiveInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=1"),
        _field(9, "completed_comparison_count", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(10, "identical_year_count", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(11, "unequal_year_count", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(12, "all_years_identical", "Boolean", lexical_grammar="True or False"),
        _field(13, "total_differing_positions", "NonNegativeInteger", physical_type="INTEGER", lexical_grammar="canonical base-10 integer", range_constraint=">=0"),
        _field(14, "first_unequal_year", "Year", physical_type="INTEGER", lexical_grammar="canonical base-10 year", nullable=True, range_constraint="2016<=value<=2026"),
        _field(15, "evidence_status", "Enum", lexical_grammar="exact enum token", enum_values=("Completed",)),
    ),
    grain=("edge_identity_hash",),
    key=("edge_identity_hash",),
    ordering=("edge identity ascending",),
    expected_cardinality=203,
)

_S13_KEYS = (
    "annual_validity_contract", "candidate_lineage_contract", "candidate_year_contract", "classification_contract", "contract_version", "deterministic_markdown_contract", "embedded_json_schemas", "exact_zero_integrity_contract", "external_manifest_hash_contract", "family_ordinal_mapping", "floating_point_contract", "future_input_scientific_identity_contract", "future_json_schemas", "future_manifest_contract", "future_publication_contract", "future_run_identity_contract", "identity_contract", "inputs", "lineage_cardinality_contract", "metric_formulas", "normalized_record_equality_contract", "numeric_lexical_grammar", "output_schemas", "parent_edge_identity_contract", "quantile_contract", "raw_source_to_cohort_contract", "reconciliation_schema", "reference_direction_contract", "revision_lineage", "schema_version", "scientific_policy", "second_review_closures", "serialization_contract", "source_population_contract", "study_name", "temporal_execution", "updated_reconciliation_ledger",
)
_S13_SCHEMA = _physical_schema(
    "JSON",
    tuple(
        _field(ordinal, name, "JSONValue", physical_type="JSON", lexical_grammar="canonical JSON value")
        for ordinal, name in enumerate(_S13_KEYS, start=1)
    ),
    grain=("document",),
    key=("document",),
    ordering=("RFC 8785 object-key order",),
    expected_cardinality=1,
)

_S16_SCHEMA = _physical_schema(
    "CSV",
    (
        _field(1, "assignment_identity_sha256", "SHA256", lexical_grammar="sha256: plus 64 lowercase hex"),
        _field(2, "group_identity_sha256", "SHA256", lexical_grammar="sha256: plus 64 lowercase hex"),
        _field(3, "representative_identity_sha256", "SHA256", lexical_grammar="sha256: plus 64 lowercase hex"),
        _field(4, "representative_candidate", "CandidateID", lexical_grammar="canonical candidate grammar"),
        _field(5, "member_candidates", "CanonicalJSONText", lexical_grammar="RFC 8785 JSON array"),
        _field(6, "selection_rule", "Enum", lexical_grammar="exact enum token", enum_values=("fewest_predicates_then_lexicographic",)),
        _field(7, "tie_break_reason"),
    ),
    grain=("group_identity_sha256",),
    key=("group_identity_sha256",),
    ordering=("group identity ascending",),
    expected_cardinality=1750,
)

_S18_SCHEMA = _physical_schema(
    "JSON",
    (
        _field(1, "final_newline", "Boolean", physical_type="JSON_BOOLEAN", lexical_grammar="true or false"),
        _field(2, "newline", "Enum", physical_type="JSON_STRING", lexical_grammar="exact enum token", enum_values=("LF",)),
        _field(3, "template_version", "UTF8Text", physical_type="JSON_STRING"),
        _field(4, "templates", "JSONObject", physical_type="JSON_OBJECT", lexical_grammar="closed template mapping"),
    ),
    grain=("document",),
    key=("document",),
    ordering=("RFC 8785 object-key order",),
    expected_cardinality=1,
)


SOURCE_CONTRACTS: Final = (
    _contract("S01", "temporal_candidate_year_evidence.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal annual-evidence stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S02", "focused_validated_edge_candidate_pattern_lineage.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Generation 1 candidate-pattern lineage", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S02_SCHEMA, source_schema_version=1),
    _contract("S03", "focused_candidate_discovery_walk_forward.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Generation 1 walk-forward publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S03_SCHEMA, source_schema_version=1),
    _contract("S04", "focused_validated_edge_report.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Generation 1 statistical validation", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S04_SCHEMA, source_schema_version=1),
    _contract("S05", "temporal_candidate_family_membership.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal family-projection stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S06", "candidate_mask_equivalence_members.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Candidate Mask Equivalence publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S06_SCHEMA, source_schema_version=1),
    _contract("S07", "temporal_candidate_classification.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal classification stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S08", "baseline_package_snapshot", SourceCategory.RUNTIME_OBSERVATION, "baseline temporal execution", persisted=False, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S09", "independent_rerun_package_snapshot", SourceCategory.RUNTIME_OBSERVATION, "independent temporal rerun", persisted=False, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S10", "parent_evidence_lattice.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Parent Evidence publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S10_SCHEMA, source_schema_version=1),
    _contract("S11", "exact_zero_mask_identity_summary.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Exact-Zero publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S11_SCHEMA, source_schema_version=1),
    _contract("S12", "temporal_exact_zero_reconciliation.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal Exact-Zero reconciliation stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S13", "preregistration_contract.json", SourceCategory.CONTRACT_DOCUMENT, "Revision 3 preregistration package", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S13_SCHEMA, source_schema_version=3),
    _contract("S14", "manifest.json", SourceCategory.DERIVED_STUDY_OUTPUT, "future temporal publication stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S15", "external_release_attestation", SourceCategory.EXTERNAL_EVIDENCE, "release-governance authority", persisted=False, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S16", "candidate_mask_equivalence_representatives.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Candidate Mask Equivalence publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S16_SCHEMA, source_schema_version=1),
    _contract("S17", "input_inventory.json", SourceCategory.DERIVED_STUDY_OUTPUT, "future temporal publication stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S18", "markdown_templates.json", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Revision 3 preregistration package", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False, physical_schema=_S18_SCHEMA, source_schema_version=1),
    _contract("S19", "methodology.md", SourceCategory.RAW_BYTE_OUTPUT, "deterministic Markdown renderer", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S20", "executive_summary.md", SourceCategory.RAW_BYTE_OUTPUT, "deterministic Markdown renderer", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S21", "future_temporal_package_tree_observation", SourceCategory.RUNTIME_OBSERVATION, "future temporal package observer", persisted=False, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
)


LOGICAL_VIEW_CONTRACTS: Final = (
    LogicalViewContract(
        view_id="VALIDATED_COHORT_VIEW",
        canonical_name="validated_cohort_view",
        input_contract_ids=("S04",),
    ),
    LogicalViewContract(
        view_id="TEMPORAL_COHORT_LINEAGE_VIEW",
        canonical_name="temporal_cohort_lineage_view",
        input_contract_ids=("S02", "S04"),
    ),
    LogicalViewContract(
        view_id="TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        canonical_name="temporal_cohort_parent_edge_view",
        input_contract_ids=("S10", "S04"),
    ),
)


MANIFEST_ROLES: Final[Mapping[str, ManifestRole]] = MappingProxyType(
    {
        "current_preregistration_package": ManifestRole(
            filename="research_manifest.json",
            package_scope="current_preregistration_package",
        ),
        "future_temporal_result_package": ManifestRole(
            filename="manifest.json",
            package_scope="future_temporal_result_package",
        ),
    }
)


def _validate_registry() -> None:
    expected_contract_ids = tuple(f"S{ordinal:02d}" for ordinal in range(1, 22))
    observed_contract_ids = tuple(
        contract.contract_id for contract in SOURCE_CONTRACTS
    )
    if observed_contract_ids != expected_contract_ids:
        raise RuntimeError("A1 source-contract inventory is invalid")
    if len({contract.canonical_name for contract in SOURCE_CONTRACTS}) != 21:
        raise RuntimeError("A1 source-contract names must be unique")
    expected_physical_ids = {
        "S02",
        "S03",
        "S04",
        "S06",
        "S10",
        "S11",
        "S13",
        "S16",
        "S18",
    }
    observed_physical_ids = {
        contract.contract_id
        for contract in SOURCE_CONTRACTS
        if contract.physical_schema is not None
    }
    if observed_physical_ids != expected_physical_ids:
        raise RuntimeError("A1 physical-schema inventory is invalid")
    for contract in SOURCE_CONTRACTS:
        has_schema = contract.physical_schema is not None
        has_schema_version = contract.authority.source_schema_version is not None
        if has_schema != has_schema_version:
            raise RuntimeError(
                "A1 physical schema and source schema version must coexist"
            )

    expected_view_ids = (
        "VALIDATED_COHORT_VIEW",
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
    )
    observed_view_ids = tuple(
        view.view_id for view in LOGICAL_VIEW_CONTRACTS
    )
    if observed_view_ids != expected_view_ids:
        raise RuntimeError("A1 logical-view inventory is invalid")
    known_contract_ids = set(observed_contract_ids)
    for view in LOGICAL_VIEW_CONTRACTS:
        if not set(view.input_contract_ids).issubset(known_contract_ids):
            raise RuntimeError("A1 logical view references an unknown contract")


_validate_registry()

_CONTRACTS_BY_ID: Final[Mapping[str, SourceContract]] = MappingProxyType(
    {contract.contract_id: contract for contract in SOURCE_CONTRACTS}
)


def get_source_contracts() -> tuple[SourceContract, ...]:
    return SOURCE_CONTRACTS


def get_source_contract(source_id: str) -> SourceContract:
    try:
        return _CONTRACTS_BY_ID[source_id]
    except KeyError as error:
        raise KeyError(f"unknown A1 source contract: {source_id}") from error


def get_logical_views() -> tuple[LogicalViewContract, ...]:
    return LOGICAL_VIEW_CONTRACTS


def get_contract_version() -> int:
    return _CONTRACT_VERSION
