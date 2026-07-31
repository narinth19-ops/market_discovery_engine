from __future__ import annotations

from types import MappingProxyType
from typing import Final, Mapping

from src.research.temporal_stability.source_contract_domain import (
    AuthorityBinding,
    LogicalViewContract,
    ManifestRole,
    SourceCategory,
    SourceContract,
)


_CONTRACT_VERSION: Final = 1


def _authority(
    producer: str,
    *,
    identity_bearing: bool,
) -> AuthorityBinding:
    return AuthorityBinding(
        authority_type="frozen_a1_contract",
        producer=producer,
        schema_version=_CONTRACT_VERSION,
        identity_bearing=identity_bearing,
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
        ),
        persisted=persisted,
        in_scientific_identity=in_scientific_identity,
        in_run_identity=in_run_identity,
        in_child_package_identity=in_child_package_identity,
    )


SOURCE_CONTRACTS: Final = (
    _contract("S01", "temporal_candidate_year_evidence.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal annual-evidence stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S02", "focused_validated_edge_candidate_pattern_lineage.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Generation 1 candidate-pattern lineage", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S03", "focused_candidate_discovery_walk_forward.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Generation 1 walk-forward publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S04", "focused_validated_edge_report.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Generation 1 statistical validation", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S05", "temporal_candidate_family_membership.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal family-projection stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S06", "candidate_mask_equivalence_members.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Candidate Mask Equivalence publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S07", "temporal_candidate_classification.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal classification stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S08", "baseline_package_snapshot", SourceCategory.RUNTIME_OBSERVATION, "baseline temporal execution", persisted=False, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S09", "independent_rerun_package_snapshot", SourceCategory.RUNTIME_OBSERVATION, "independent temporal rerun", persisted=False, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S10", "parent_evidence_lattice.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Parent Evidence publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S11", "exact_zero_mask_identity_summary.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Exact-Zero publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S12", "temporal_exact_zero_reconciliation.csv", SourceCategory.DERIVED_STUDY_OUTPUT, "temporal Exact-Zero reconciliation stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S13", "preregistration_contract.json", SourceCategory.CONTRACT_DOCUMENT, "Revision 3 preregistration package", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S14", "manifest.json", SourceCategory.DERIVED_STUDY_OUTPUT, "future temporal publication stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S15", "external_release_attestation", SourceCategory.EXTERNAL_EVIDENCE, "release-governance authority", persisted=False, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=False),
    _contract("S16", "candidate_mask_equivalence_representatives.csv", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Candidate Mask Equivalence publication", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
    _contract("S17", "input_inventory.json", SourceCategory.DERIVED_STUDY_OUTPUT, "future temporal publication stage", persisted=True, in_scientific_identity=False, in_run_identity=False, in_child_package_identity=True),
    _contract("S18", "markdown_templates.json", SourceCategory.PHYSICAL_IMMUTABLE_INPUT, "Revision 3 preregistration package", persisted=True, in_scientific_identity=True, in_run_identity=True, in_child_package_identity=False),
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
