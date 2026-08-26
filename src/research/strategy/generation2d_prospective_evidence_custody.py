"""Verify-only Generation-2D prospective evidence custody primitives."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Mapping


CUSTODY_CONTRACT_VERSION = 1
CUSTODY_SCIENTIFIC_NAMESPACE = (
    "MDE_GENERATION_2D_PROSPECTIVE_EVIDENCE_CUSTODY_V1"
)
REPOSITORY_PROVABLE_EXPOSURE_BOUNDARY = datetime(
    2026, 6, 26, 16, 58, tzinfo=timezone.utc
)

NO_LATER_EXPOSURE = "NO_LATER_EXPOSURE"
NO_UNRECORDED_EXTERNAL_EVIDENCE = "NO_UNRECORDED_EXTERNAL_EVIDENCE"
DECLARATION_AUTHORITY = "PROJECT_OWNER"
PROJECT_CONTEXT = "PERSONAL_SINGLE_OWNER_RESEARCH"
PRE_CUTOFF_REJECTION_RULE = "REJECT"
COMPLETE_UTC_MONTH_ELIGIBILITY_RULE = "COMPLETE_UTC_MONTHS_ONLY"
PARTIAL_MONTH_REJECTION_RULE = "REJECT"
PROVENANCE_POLICY = "REQUIRE_CANONICAL_SOURCE_AND_RETRIEVAL_PROVENANCE"
SOURCE_IDENTITY_POLICY = "REQUIRE_IMMUTABLE_SHA256_SOURCE_MANIFEST"
REVISION_POLICY = "REQUIRE_NEW_SOURCE_AND_CUSTODY_IDENTITY"
ACCESS_EXPOSURE_LEDGER_POLICY = "REQUIRE_APPEND_ONLY_IDENTITY_BOUND_LEDGER"
ACCIDENTAL_EXPOSURE_INVALIDATION_RULE = (
    "INVALIDATED_REQUIRES_NEW_LATER_CUTOFF"
)
CALIBRATION_EVIDENCE_NAMESPACE = "GENERATION_2D_P3_CALIBRATION_EVIDENCE_V1"
EVALUATION_EVIDENCE_NAMESPACE = "GENERATION_2D_EVALUATION_EVIDENCE_V1"
CALIBRATION_EVALUATION_SEPARATION_RULE = "EVIDENCE_REUSE_PROHIBITED"
RESULT_SEALING_POLICY = "SEAL_IDENTITY_BEFORE_RESEARCHER_INSPECTION"
GOVERNED_SOURCE_FAMILY = "FUTURE_XAUUSD_ONE_MINUTE_MARKET_EVIDENCE"
GOVERNED_POPULATION_DEFINITION = (
    "CANONICAL_ELIGIBLE_EXPOSURE_MINUTES_IN_SUPPORTED_COMPLETE_UTC_MONTHS_"
    "AT_OR_AFTER_DERIVED_CUTOFF"
)
FUTURE_SOURCE_AUTHORITY_NAMESPACE = (
    "MDE_GENERATION_2D_FUTURE_XAUUSD_SOURCE_ADMISSION_V1"
)
FUTURE_SOURCE_PROVIDER = "HISTDATA"
FUTURE_SOURCE_INSTRUMENT = "XAUUSD"
FUTURE_SOURCE_TIMEFRAME = "ONE_MINUTE"
FUTURE_SOURCE_PATH_NAMESPACE = (
    "generation_2d/future_xauusd/complete_utc_month/package_manifest.json"
)
FUTURE_SOURCE_PACKAGE_STATE = "NO_FUTURE_PACKAGES_ADMITTED_AT_ACTIVATION"
FUTURE_SOURCE_MANIFEST_POLICY = "REQUIRE_CANONICAL_SHA256_PACKAGE_MANIFEST"
PROSPECTIVE_CLOCK_STATUS = "STARTED"
P3_CALIBRATION_EXECUTION_STATUS = "NOT_AUTHORIZED"
GENERATION_2D_EVALUATION_STATUS = "NOT_AUTHORIZED"
GENERATION_2D_CONFIRMATION_CLAIM = "NONE"
GENERATION_2D_MAIN_DEVELOPMENT_STATUS = (
    "PAUSED_FOR_PROSPECTIVE_EVIDENCE_ACCUMULATION"
)
NEXT_PRIMARY_PROJECT_MILESTONE = "STRATEGY_RESEARCH"
CUTOFF_DERIVATION_RULE = (
    "FIRST_UTC_MONTH_BOUNDARY_STRICTLY_AFTER_MAX_EXPOSURE_AND_ACTIVATION"
)

_SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


class Generation2DCustodyInvalidated(ValueError):
    """Fail-closed custody or evidence-eligibility violation."""


@dataclass(frozen=True)
class Generation2DResearcherExposureDeclaration:
    schema_version: int
    last_manual_exposure_timestamp: datetime
    post_declared_timestamp_exposure_status: str
    unrecorded_external_evidence_status: str
    declaration_owner: str
    declaration_authority: str
    project_context: str
    declaration_timestamp_utc: datetime
    declaration_identity: str


@dataclass(frozen=True)
class Generation2DCustodyActivationContract:
    contract_version: int
    scientific_namespace: str
    researcher_exposure_declaration_identity: str
    repository_provable_exposure_boundary: datetime
    last_researcher_exposed_timestamp: datetime
    formal_custody_activation_timestamp_utc: datetime
    governed_source_family: str
    governed_source_manifest_identity: str
    governed_population_definition: str
    pre_cutoff_rejection_rule: str
    complete_utc_month_eligibility_rule: str
    partial_month_rejection_rule: str
    provenance_policy: str
    source_identity_policy: str
    revision_policy: str
    access_exposure_ledger_policy: str
    accidental_exposure_invalidation_rule: str
    calibration_evidence_namespace: str
    evaluation_evidence_namespace: str
    calibration_evaluation_separation_rule: str
    result_sealing_policy: str
    custody_identity: str


@dataclass(frozen=True)
class Generation2DFutureSourceAdmissionAuthority:
    schema_version: int
    scientific_namespace: str
    provider: str
    instrument: str
    timeframe: str
    path_namespace: str
    package_manifest_policy: str
    source_identity_policy: str
    revision_policy: str
    pre_cutoff_evidence_rule: str
    complete_utc_month_rule: str
    partial_month_rule: str
    calibration_evidence_namespace: str
    evaluation_evidence_namespace: str
    package_state: str
    admitted_package_identities: tuple[str, ...]
    authority_identity: str


@dataclass(frozen=True)
class Generation2DProspectiveClockCheckpoint:
    schema_version: int
    prospective_clock_status: str
    owner_exposure_declaration_identity: str
    custody_activation_identity: str
    governed_source_authority_identity: str
    governed_source_authority_namespace: str
    last_manual_exposure_timestamp: datetime
    custody_activation_timestamp_utc: datetime
    calibration_eligibility_cutoff: datetime
    cutoff_derivation_rule: str
    calibration_evidence_namespace: str
    evaluation_evidence_namespace: str
    admitted_evidence_identities: tuple[str, ...]
    future_observations_inspected_at_activation: bool
    p3_calibration_execution: str
    p3_calibration_executed: bool
    generation_2d_evaluation: str
    generation_2d_evaluation_executed: bool
    generation_2d_confirmation_claim: str
    primary_d1_required_supported_complete_utc_months: int
    generation_2d_main_development: str
    next_primary_project_milestone: str
    checkpoint_identity: str


def _require_exact_utc(value: datetime, name: str) -> datetime:
    if type(value) is not datetime:
        raise TypeError(f"{name} must be datetime")
    if value.tzinfo is not timezone.utc:
        raise ValueError(f"{name} must use explicit UTC timezone")
    return value


def _require_sha256(value: str, name: str) -> str:
    if type(value) is not str or _SHA256_IDENTITY.fullmatch(value) is None:
        raise ValueError(f"{name} must be lowercase sha256 identity")
    return value


def _canonical_value(value: object) -> object:
    if type(value) is datetime:
        _require_exact_utc(value, "identity timestamp")
        return value.isoformat(timespec="microseconds").replace("+00:00", "Z")
    if isinstance(value, Mapping):
        return {str(key): _canonical_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_canonical_value(item) for item in value]
    return value


def _identity(preimage: Mapping[str, object]) -> str:
    payload = json.dumps(
        _canonical_value(dict(preimage)),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + sha256(payload).hexdigest()


def _preimage(value: object, identity_field: str) -> dict[str, object]:
    preimage = asdict(value)
    preimage.pop(identity_field)
    return preimage


def derive_calibration_eligibility_cutoff(
    last_researcher_exposed_timestamp: datetime,
    custody_activation_timestamp: datetime,
) -> datetime:
    """Return the first UTC month boundary strictly greater than both inputs."""
    exposure = _require_exact_utc(
        last_researcher_exposed_timestamp,
        "last_researcher_exposed_timestamp",
    )
    activation = _require_exact_utc(
        custody_activation_timestamp,
        "custody_activation_timestamp",
    )
    anchor = max(exposure, activation)
    if anchor.month == 12:
        return datetime(anchor.year + 1, 1, 1, tzinfo=timezone.utc)
    return datetime(anchor.year, anchor.month + 1, 1, tzinfo=timezone.utc)


def materialize_researcher_exposure_declaration(
    *,
    last_manual_exposure_timestamp: datetime,
    post_declared_timestamp_exposure_status: str,
    unrecorded_external_evidence_status: str,
    declaration_owner: str,
    declaration_timestamp_utc: datetime,
) -> Generation2DResearcherExposureDeclaration:
    values: dict[str, object] = {
        "schema_version": 1,
        "last_manual_exposure_timestamp": last_manual_exposure_timestamp,
        "post_declared_timestamp_exposure_status": (
            post_declared_timestamp_exposure_status
        ),
        "unrecorded_external_evidence_status": unrecorded_external_evidence_status,
        "declaration_owner": declaration_owner,
        "declaration_authority": DECLARATION_AUTHORITY,
        "project_context": PROJECT_CONTEXT,
        "declaration_timestamp_utc": declaration_timestamp_utc,
    }
    declaration = Generation2DResearcherExposureDeclaration(
        **values,
        declaration_identity=_identity(values),
    )
    verify_researcher_exposure_declaration(declaration)
    return declaration


def verify_researcher_exposure_declaration(
    declaration: Generation2DResearcherExposureDeclaration,
) -> None:
    if type(declaration) is not Generation2DResearcherExposureDeclaration:
        raise TypeError("researcher exposure declaration has wrong type")
    if declaration.schema_version != 1:
        raise ValueError("declaration schema_version mismatch")
    latest = _require_exact_utc(
        declaration.last_manual_exposure_timestamp,
        "last_manual_exposure_timestamp",
    )
    declared_at = _require_exact_utc(
        declaration.declaration_timestamp_utc,
        "declaration_timestamp_utc",
    )
    if latest < REPOSITORY_PROVABLE_EXPOSURE_BOUNDARY:
        raise ValueError("declaration predates repository-provable exposure boundary")
    if declared_at < latest:
        raise ValueError("declaration timestamp precedes declared exposure")
    if declaration.post_declared_timestamp_exposure_status != NO_LATER_EXPOSURE:
        raise ValueError("later exposure status must fail closed")
    if declaration.unrecorded_external_evidence_status != (
        NO_UNRECORDED_EXTERNAL_EVIDENCE
    ):
        raise ValueError("unrecorded external evidence status must fail closed")
    if type(declaration.declaration_owner) is not str or not (
        declaration.declaration_owner.strip()
    ):
        raise ValueError("declaration_owner must be non-empty")
    if declaration.declaration_authority != DECLARATION_AUTHORITY:
        raise ValueError("declaration_authority mismatch")
    if declaration.project_context != PROJECT_CONTEXT:
        raise ValueError("project_context mismatch")
    _require_sha256(declaration.declaration_identity, "declaration_identity")
    if declaration.declaration_identity != _identity(
        _preimage(declaration, "declaration_identity")
    ):
        raise ValueError("declaration identity mismatch")


def _parse_utc_timestamp(value: object, name: str) -> datetime:
    if type(value) is not str or not value.endswith("Z"):
        raise ValueError(f"{name} must be canonical UTC timestamp")
    try:
        parsed = datetime.fromisoformat(value.removesuffix("Z") + "+00:00")
    except ValueError as exc:
        raise ValueError(f"{name} must be canonical UTC timestamp") from exc
    return _require_exact_utc(parsed, name)


def load_researcher_exposure_declaration(
    path: Path,
) -> Generation2DResearcherExposureDeclaration:
    if not isinstance(path, Path):
        raise TypeError("declaration path must be Path")
    document = json.loads(path.read_text(encoding="utf-8"))
    expected_keys = (
        "schema_version",
        "last_manual_exposure_timestamp",
        "post_declared_timestamp_exposure_status",
        "unrecorded_external_evidence_status",
        "declaration_owner",
        "declaration_authority",
        "project_context",
        "declaration_timestamp_utc",
        "declaration_identity",
    )
    if type(document) is not dict or tuple(document) != expected_keys:
        raise ValueError("researcher exposure declaration shape mismatch")
    declaration = Generation2DResearcherExposureDeclaration(
        schema_version=document["schema_version"],
        last_manual_exposure_timestamp=_parse_utc_timestamp(
            document["last_manual_exposure_timestamp"],
            "last_manual_exposure_timestamp",
        ),
        post_declared_timestamp_exposure_status=document[
            "post_declared_timestamp_exposure_status"
        ],
        unrecorded_external_evidence_status=document[
            "unrecorded_external_evidence_status"
        ],
        declaration_owner=document["declaration_owner"],
        declaration_authority=document["declaration_authority"],
        project_context=document["project_context"],
        declaration_timestamp_utc=_parse_utc_timestamp(
            document["declaration_timestamp_utc"],
            "declaration_timestamp_utc",
        ),
        declaration_identity=document["declaration_identity"],
    )
    verify_researcher_exposure_declaration(declaration)
    return declaration


def materialize_future_source_admission_authority(
) -> Generation2DFutureSourceAdmissionAuthority:
    values: dict[str, object] = {
        "schema_version": 1,
        "scientific_namespace": FUTURE_SOURCE_AUTHORITY_NAMESPACE,
        "provider": FUTURE_SOURCE_PROVIDER,
        "instrument": FUTURE_SOURCE_INSTRUMENT,
        "timeframe": FUTURE_SOURCE_TIMEFRAME,
        "path_namespace": FUTURE_SOURCE_PATH_NAMESPACE,
        "package_manifest_policy": FUTURE_SOURCE_MANIFEST_POLICY,
        "source_identity_policy": SOURCE_IDENTITY_POLICY,
        "revision_policy": REVISION_POLICY,
        "pre_cutoff_evidence_rule": PRE_CUTOFF_REJECTION_RULE,
        "complete_utc_month_rule": COMPLETE_UTC_MONTH_ELIGIBILITY_RULE,
        "partial_month_rule": PARTIAL_MONTH_REJECTION_RULE,
        "calibration_evidence_namespace": CALIBRATION_EVIDENCE_NAMESPACE,
        "evaluation_evidence_namespace": EVALUATION_EVIDENCE_NAMESPACE,
        "package_state": FUTURE_SOURCE_PACKAGE_STATE,
        "admitted_package_identities": (),
    }
    authority = Generation2DFutureSourceAdmissionAuthority(
        **values,
        authority_identity=_identity(values),
    )
    verify_future_source_admission_authority(authority)
    return authority


def verify_future_source_admission_authority(
    authority: Generation2DFutureSourceAdmissionAuthority,
) -> None:
    if type(authority) is not Generation2DFutureSourceAdmissionAuthority:
        raise TypeError("future source admission authority has wrong type")
    expected = {
        "schema_version": 1,
        "scientific_namespace": FUTURE_SOURCE_AUTHORITY_NAMESPACE,
        "provider": FUTURE_SOURCE_PROVIDER,
        "instrument": FUTURE_SOURCE_INSTRUMENT,
        "timeframe": FUTURE_SOURCE_TIMEFRAME,
        "path_namespace": FUTURE_SOURCE_PATH_NAMESPACE,
        "package_manifest_policy": FUTURE_SOURCE_MANIFEST_POLICY,
        "source_identity_policy": SOURCE_IDENTITY_POLICY,
        "revision_policy": REVISION_POLICY,
        "pre_cutoff_evidence_rule": PRE_CUTOFF_REJECTION_RULE,
        "complete_utc_month_rule": COMPLETE_UTC_MONTH_ELIGIBILITY_RULE,
        "partial_month_rule": PARTIAL_MONTH_REJECTION_RULE,
        "package_state": FUTURE_SOURCE_PACKAGE_STATE,
        "admitted_package_identities": (),
    }
    for field_name, expected_value in expected.items():
        if getattr(authority, field_name) != expected_value:
            raise ValueError(f"future source {field_name} mismatch")
    if authority.calibration_evidence_namespace == (
        authority.evaluation_evidence_namespace
    ):
        raise ValueError("future source evidence namespaces must be distinct")
    if authority.calibration_evidence_namespace != CALIBRATION_EVIDENCE_NAMESPACE:
        raise ValueError("future source calibration namespace mismatch")
    if authority.evaluation_evidence_namespace != EVALUATION_EVIDENCE_NAMESPACE:
        raise ValueError("future source evaluation namespace mismatch")
    _require_sha256(authority.authority_identity, "authority_identity")
    if authority.authority_identity != _identity(
        _preimage(authority, "authority_identity")
    ):
        raise ValueError("future source authority identity mismatch")


def load_future_source_admission_authority(
    path: Path,
) -> Generation2DFutureSourceAdmissionAuthority:
    if not isinstance(path, Path):
        raise TypeError("future source authority path must be Path")
    document = json.loads(path.read_text(encoding="utf-8"))
    expected_keys = (
        "schema_version",
        "scientific_namespace",
        "provider",
        "instrument",
        "timeframe",
        "path_namespace",
        "package_manifest_policy",
        "source_identity_policy",
        "revision_policy",
        "pre_cutoff_evidence_rule",
        "complete_utc_month_rule",
        "partial_month_rule",
        "calibration_evidence_namespace",
        "evaluation_evidence_namespace",
        "package_state",
        "admitted_package_identities",
        "authority_identity",
    )
    if type(document) is not dict or tuple(document) != expected_keys:
        raise ValueError("future source admission authority shape mismatch")
    package_identities = document["admitted_package_identities"]
    if type(package_identities) is not list:
        raise ValueError("admitted_package_identities must be list")
    authority = Generation2DFutureSourceAdmissionAuthority(
        schema_version=document["schema_version"],
        scientific_namespace=document["scientific_namespace"],
        provider=document["provider"],
        instrument=document["instrument"],
        timeframe=document["timeframe"],
        path_namespace=document["path_namespace"],
        package_manifest_policy=document["package_manifest_policy"],
        source_identity_policy=document["source_identity_policy"],
        revision_policy=document["revision_policy"],
        pre_cutoff_evidence_rule=document["pre_cutoff_evidence_rule"],
        complete_utc_month_rule=document["complete_utc_month_rule"],
        partial_month_rule=document["partial_month_rule"],
        calibration_evidence_namespace=document["calibration_evidence_namespace"],
        evaluation_evidence_namespace=document["evaluation_evidence_namespace"],
        package_state=document["package_state"],
        admitted_package_identities=tuple(package_identities),
        authority_identity=document["authority_identity"],
    )
    verify_future_source_admission_authority(authority)
    return authority


def materialize_custody_activation_contract(
    *,
    researcher_exposure_declaration: Generation2DResearcherExposureDeclaration,
    formal_custody_activation_timestamp_utc: datetime,
    governed_source_manifest_identity: str,
) -> Generation2DCustodyActivationContract:
    verify_researcher_exposure_declaration(researcher_exposure_declaration)
    activation = _require_exact_utc(
        formal_custody_activation_timestamp_utc,
        "formal_custody_activation_timestamp_utc",
    )
    if activation < researcher_exposure_declaration.declaration_timestamp_utc:
        raise ValueError("custody activation cannot precede declaration")
    _require_sha256(
        governed_source_manifest_identity,
        "governed_source_manifest_identity",
    )
    values: dict[str, object] = {
        "contract_version": CUSTODY_CONTRACT_VERSION,
        "scientific_namespace": CUSTODY_SCIENTIFIC_NAMESPACE,
        "researcher_exposure_declaration_identity": (
            researcher_exposure_declaration.declaration_identity
        ),
        "repository_provable_exposure_boundary": (
            REPOSITORY_PROVABLE_EXPOSURE_BOUNDARY
        ),
        "last_researcher_exposed_timestamp": (
            researcher_exposure_declaration.last_manual_exposure_timestamp
        ),
        "formal_custody_activation_timestamp_utc": activation,
        "governed_source_family": GOVERNED_SOURCE_FAMILY,
        "governed_source_manifest_identity": governed_source_manifest_identity,
        "governed_population_definition": GOVERNED_POPULATION_DEFINITION,
        "pre_cutoff_rejection_rule": PRE_CUTOFF_REJECTION_RULE,
        "complete_utc_month_eligibility_rule": (
            COMPLETE_UTC_MONTH_ELIGIBILITY_RULE
        ),
        "partial_month_rejection_rule": PARTIAL_MONTH_REJECTION_RULE,
        "provenance_policy": PROVENANCE_POLICY,
        "source_identity_policy": SOURCE_IDENTITY_POLICY,
        "revision_policy": REVISION_POLICY,
        "access_exposure_ledger_policy": ACCESS_EXPOSURE_LEDGER_POLICY,
        "accidental_exposure_invalidation_rule": (
            ACCIDENTAL_EXPOSURE_INVALIDATION_RULE
        ),
        "calibration_evidence_namespace": CALIBRATION_EVIDENCE_NAMESPACE,
        "evaluation_evidence_namespace": EVALUATION_EVIDENCE_NAMESPACE,
        "calibration_evaluation_separation_rule": (
            CALIBRATION_EVALUATION_SEPARATION_RULE
        ),
        "result_sealing_policy": RESULT_SEALING_POLICY,
    }
    contract = Generation2DCustodyActivationContract(
        **values,
        custody_identity=_identity(values),
    )
    verify_custody_activation_contract(
        contract,
        researcher_exposure_declaration=researcher_exposure_declaration,
    )
    return contract


def _verify_custody_shape_and_identity(
    contract: Generation2DCustodyActivationContract,
) -> None:
    if type(contract) is not Generation2DCustodyActivationContract:
        raise TypeError("custody activation contract has wrong type")
    expected = {
        "contract_version": CUSTODY_CONTRACT_VERSION,
        "scientific_namespace": CUSTODY_SCIENTIFIC_NAMESPACE,
        "repository_provable_exposure_boundary": (
            REPOSITORY_PROVABLE_EXPOSURE_BOUNDARY
        ),
        "governed_source_family": GOVERNED_SOURCE_FAMILY,
        "governed_population_definition": GOVERNED_POPULATION_DEFINITION,
        "pre_cutoff_rejection_rule": PRE_CUTOFF_REJECTION_RULE,
        "complete_utc_month_eligibility_rule": (
            COMPLETE_UTC_MONTH_ELIGIBILITY_RULE
        ),
        "partial_month_rejection_rule": PARTIAL_MONTH_REJECTION_RULE,
        "provenance_policy": PROVENANCE_POLICY,
        "source_identity_policy": SOURCE_IDENTITY_POLICY,
        "revision_policy": REVISION_POLICY,
        "access_exposure_ledger_policy": ACCESS_EXPOSURE_LEDGER_POLICY,
        "accidental_exposure_invalidation_rule": (
            ACCIDENTAL_EXPOSURE_INVALIDATION_RULE
        ),
        "calibration_evaluation_separation_rule": (
            CALIBRATION_EVALUATION_SEPARATION_RULE
        ),
        "result_sealing_policy": RESULT_SEALING_POLICY,
    }
    for field_name, expected_value in expected.items():
        if getattr(contract, field_name) != expected_value:
            raise ValueError(f"{field_name} mismatch")
    _require_exact_utc(
        contract.last_researcher_exposed_timestamp,
        "last_researcher_exposed_timestamp",
    )
    _require_exact_utc(
        contract.formal_custody_activation_timestamp_utc,
        "formal_custody_activation_timestamp_utc",
    )
    _require_sha256(
        contract.researcher_exposure_declaration_identity,
        "researcher_exposure_declaration_identity",
    )
    _require_sha256(
        contract.governed_source_manifest_identity,
        "governed_source_manifest_identity",
    )
    if contract.calibration_evidence_namespace == (
        contract.evaluation_evidence_namespace
    ):
        raise ValueError("calibration and evaluation namespaces must be distinct")
    if contract.calibration_evidence_namespace != CALIBRATION_EVIDENCE_NAMESPACE:
        raise ValueError("calibration_evidence_namespace mismatch")
    if contract.evaluation_evidence_namespace != EVALUATION_EVIDENCE_NAMESPACE:
        raise ValueError("evaluation_evidence_namespace mismatch")
    _require_sha256(contract.custody_identity, "custody_identity")
    if contract.custody_identity != _identity(_preimage(contract, "custody_identity")):
        raise ValueError("custody identity mismatch")


def verify_custody_activation_contract(
    contract: Generation2DCustodyActivationContract,
    *,
    researcher_exposure_declaration: Generation2DResearcherExposureDeclaration,
) -> None:
    _verify_custody_shape_and_identity(contract)
    verify_researcher_exposure_declaration(researcher_exposure_declaration)
    if contract.researcher_exposure_declaration_identity != (
        researcher_exposure_declaration.declaration_identity
    ):
        raise ValueError("researcher exposure declaration identity mismatch")
    if contract.last_researcher_exposed_timestamp != (
        researcher_exposure_declaration.last_manual_exposure_timestamp
    ):
        raise ValueError("last researcher exposure timestamp mismatch")
    if contract.formal_custody_activation_timestamp_utc < (
        researcher_exposure_declaration.declaration_timestamp_utc
    ):
        raise ValueError("custody activation cannot precede declaration")


def load_custody_activation_contract(
    path: Path,
    *,
    researcher_exposure_declaration: Generation2DResearcherExposureDeclaration,
) -> Generation2DCustodyActivationContract:
    if not isinstance(path, Path):
        raise TypeError("custody activation path must be Path")
    document = json.loads(path.read_text(encoding="utf-8"))
    expected_keys = tuple(Generation2DCustodyActivationContract.__dataclass_fields__)
    if type(document) is not dict or tuple(document) != expected_keys:
        raise ValueError("custody activation contract shape mismatch")
    timestamp_fields = (
        "repository_provable_exposure_boundary",
        "last_researcher_exposed_timestamp",
        "formal_custody_activation_timestamp_utc",
    )
    for field_name in timestamp_fields:
        document[field_name] = _parse_utc_timestamp(
            document[field_name], field_name
        )
    contract = Generation2DCustodyActivationContract(**document)
    verify_custody_activation_contract(
        contract,
        researcher_exposure_declaration=researcher_exposure_declaration,
    )
    return contract


def materialize_prospective_clock_checkpoint(
    *,
    researcher_exposure_declaration: Generation2DResearcherExposureDeclaration,
    future_source_authority: Generation2DFutureSourceAdmissionAuthority,
    custody_activation_contract: Generation2DCustodyActivationContract,
) -> Generation2DProspectiveClockCheckpoint:
    verify_researcher_exposure_declaration(researcher_exposure_declaration)
    verify_future_source_admission_authority(future_source_authority)
    verify_custody_activation_contract(
        custody_activation_contract,
        researcher_exposure_declaration=researcher_exposure_declaration,
    )
    if custody_activation_contract.governed_source_manifest_identity != (
        future_source_authority.authority_identity
    ):
        raise ValueError("custody governed source authority identity mismatch")
    cutoff = derive_contract_calibration_eligibility_cutoff(
        custody_activation_contract
    )
    values: dict[str, object] = {
        "schema_version": 1,
        "prospective_clock_status": PROSPECTIVE_CLOCK_STATUS,
        "owner_exposure_declaration_identity": (
            researcher_exposure_declaration.declaration_identity
        ),
        "custody_activation_identity": custody_activation_contract.custody_identity,
        "governed_source_authority_identity": (
            future_source_authority.authority_identity
        ),
        "governed_source_authority_namespace": (
            future_source_authority.scientific_namespace
        ),
        "last_manual_exposure_timestamp": (
            researcher_exposure_declaration.last_manual_exposure_timestamp
        ),
        "custody_activation_timestamp_utc": (
            custody_activation_contract.formal_custody_activation_timestamp_utc
        ),
        "calibration_eligibility_cutoff": cutoff,
        "cutoff_derivation_rule": CUTOFF_DERIVATION_RULE,
        "calibration_evidence_namespace": CALIBRATION_EVIDENCE_NAMESPACE,
        "evaluation_evidence_namespace": EVALUATION_EVIDENCE_NAMESPACE,
        "admitted_evidence_identities": (),
        "future_observations_inspected_at_activation": False,
        "p3_calibration_execution": P3_CALIBRATION_EXECUTION_STATUS,
        "p3_calibration_executed": False,
        "generation_2d_evaluation": GENERATION_2D_EVALUATION_STATUS,
        "generation_2d_evaluation_executed": False,
        "generation_2d_confirmation_claim": GENERATION_2D_CONFIRMATION_CLAIM,
        "primary_d1_required_supported_complete_utc_months": 36,
        "generation_2d_main_development": (
            GENERATION_2D_MAIN_DEVELOPMENT_STATUS
        ),
        "next_primary_project_milestone": NEXT_PRIMARY_PROJECT_MILESTONE,
    }
    checkpoint = Generation2DProspectiveClockCheckpoint(
        **values,
        checkpoint_identity=_identity(values),
    )
    verify_prospective_clock_checkpoint(
        checkpoint,
        researcher_exposure_declaration=researcher_exposure_declaration,
        future_source_authority=future_source_authority,
        custody_activation_contract=custody_activation_contract,
    )
    return checkpoint


def verify_prospective_clock_checkpoint(
    checkpoint: Generation2DProspectiveClockCheckpoint,
    *,
    researcher_exposure_declaration: Generation2DResearcherExposureDeclaration,
    future_source_authority: Generation2DFutureSourceAdmissionAuthority,
    custody_activation_contract: Generation2DCustodyActivationContract,
) -> None:
    if type(checkpoint) is not Generation2DProspectiveClockCheckpoint:
        raise TypeError("prospective clock checkpoint has wrong type")
    verify_researcher_exposure_declaration(researcher_exposure_declaration)
    verify_future_source_admission_authority(future_source_authority)
    verify_custody_activation_contract(
        custody_activation_contract,
        researcher_exposure_declaration=researcher_exposure_declaration,
    )
    expected = {
        "schema_version": 1,
        "prospective_clock_status": PROSPECTIVE_CLOCK_STATUS,
        "owner_exposure_declaration_identity": (
            researcher_exposure_declaration.declaration_identity
        ),
        "custody_activation_identity": custody_activation_contract.custody_identity,
        "governed_source_authority_identity": (
            future_source_authority.authority_identity
        ),
        "governed_source_authority_namespace": (
            future_source_authority.scientific_namespace
        ),
        "last_manual_exposure_timestamp": (
            researcher_exposure_declaration.last_manual_exposure_timestamp
        ),
        "custody_activation_timestamp_utc": (
            custody_activation_contract.formal_custody_activation_timestamp_utc
        ),
        "calibration_eligibility_cutoff": (
            derive_contract_calibration_eligibility_cutoff(
                custody_activation_contract
            )
        ),
        "cutoff_derivation_rule": CUTOFF_DERIVATION_RULE,
        "calibration_evidence_namespace": CALIBRATION_EVIDENCE_NAMESPACE,
        "evaluation_evidence_namespace": EVALUATION_EVIDENCE_NAMESPACE,
        "admitted_evidence_identities": (),
        "future_observations_inspected_at_activation": False,
        "p3_calibration_execution": P3_CALIBRATION_EXECUTION_STATUS,
        "p3_calibration_executed": False,
        "generation_2d_evaluation": GENERATION_2D_EVALUATION_STATUS,
        "generation_2d_evaluation_executed": False,
        "generation_2d_confirmation_claim": GENERATION_2D_CONFIRMATION_CLAIM,
        "primary_d1_required_supported_complete_utc_months": 36,
        "generation_2d_main_development": (
            GENERATION_2D_MAIN_DEVELOPMENT_STATUS
        ),
        "next_primary_project_milestone": NEXT_PRIMARY_PROJECT_MILESTONE,
    }
    if checkpoint.calibration_evidence_namespace == (
        checkpoint.evaluation_evidence_namespace
    ):
        raise ValueError("clock evidence namespaces must be distinct")
    for field_name, expected_value in expected.items():
        if getattr(checkpoint, field_name) != expected_value:
            raise ValueError(f"prospective clock {field_name} mismatch")
    cutoff = _require_exact_utc(
        checkpoint.calibration_eligibility_cutoff,
        "calibration_eligibility_cutoff",
    )
    if cutoff <= checkpoint.last_manual_exposure_timestamp:
        raise ValueError("cutoff must be after last manual exposure")
    if cutoff <= checkpoint.custody_activation_timestamp_utc:
        raise ValueError("cutoff must be after custody activation")
    if (
        cutoff.day != 1
        or cutoff.hour != 0
        or cutoff.minute != 0
        or cutoff.second != 0
        or cutoff.microsecond != 0
    ):
        raise ValueError("cutoff must be UTC calendar-month boundary")
    _require_sha256(checkpoint.checkpoint_identity, "checkpoint_identity")
    if checkpoint.checkpoint_identity != _identity(
        _preimage(checkpoint, "checkpoint_identity")
    ):
        raise ValueError("prospective clock checkpoint identity mismatch")


def load_prospective_clock_checkpoint(
    path: Path,
) -> Generation2DProspectiveClockCheckpoint:
    if not isinstance(path, Path):
        raise TypeError("prospective clock checkpoint path must be Path")
    document = json.loads(path.read_text(encoding="utf-8"))
    expected_keys = tuple(Generation2DProspectiveClockCheckpoint.__dataclass_fields__)
    if type(document) is not dict or tuple(document) != expected_keys:
        raise ValueError("prospective clock checkpoint shape mismatch")
    timestamp_fields = (
        "last_manual_exposure_timestamp",
        "custody_activation_timestamp_utc",
        "calibration_eligibility_cutoff",
    )
    for field_name in timestamp_fields:
        document[field_name] = _parse_utc_timestamp(
            document[field_name], field_name
        )
    evidence_identities = document["admitted_evidence_identities"]
    if type(evidence_identities) is not list:
        raise ValueError("admitted_evidence_identities must be list")
    document["admitted_evidence_identities"] = tuple(evidence_identities)
    return Generation2DProspectiveClockCheckpoint(**document)


def derive_contract_calibration_eligibility_cutoff(
    contract: Generation2DCustodyActivationContract,
) -> datetime:
    _verify_custody_shape_and_identity(contract)
    return derive_calibration_eligibility_cutoff(
        contract.last_researcher_exposed_timestamp,
        contract.formal_custody_activation_timestamp_utc,
    )


def _next_month_boundary(value: datetime) -> datetime:
    if value.month == 12:
        return datetime(value.year + 1, 1, 1, tzinfo=timezone.utc)
    return datetime(value.year, value.month + 1, 1, tzinfo=timezone.utc)


def verify_governed_evidence_window(
    contract: Generation2DCustodyActivationContract,
    *,
    window_start_utc: datetime,
    window_end_exclusive_utc: datetime,
    evidence_namespace: str,
    governed_source_manifest_identity: str,
    access_logged: bool = True,
    accidental_exposure_occurred: bool = False,
    previously_used_evidence_namespaces: tuple[str, ...] = (),
) -> None:
    """Verify metadata for one complete governed month without reading evidence."""
    _verify_custody_shape_and_identity(contract)
    start = _require_exact_utc(window_start_utc, "window_start_utc")
    end = _require_exact_utc(
        window_end_exclusive_utc,
        "window_end_exclusive_utc",
    )
    if accidental_exposure_occurred:
        raise Generation2DCustodyInvalidated(
            "accidental exposure invalidated custody; requires new later cutoff"
        )
    if type(access_logged) is not bool or not access_logged:
        raise Generation2DCustodyInvalidated("governed evidence access must be logged")
    if governed_source_manifest_identity != contract.governed_source_manifest_identity:
        raise Generation2DCustodyInvalidated("governed source replacement rejected")
    if evidence_namespace not in (
        contract.calibration_evidence_namespace,
        contract.evaluation_evidence_namespace,
    ):
        raise Generation2DCustodyInvalidated("unauthorized evidence namespace")
    if previously_used_evidence_namespaces:
        if any(
            namespace
            not in (
                contract.calibration_evidence_namespace,
                contract.evaluation_evidence_namespace,
            )
            for namespace in previously_used_evidence_namespaces
        ):
            raise Generation2DCustodyInvalidated(
                "unauthorized prior evidence namespace"
            )
        raise Generation2DCustodyInvalidated(
            "calibration/evaluation evidence reuse rejected"
        )
    cutoff = derive_contract_calibration_eligibility_cutoff(contract)
    if start < cutoff:
        raise Generation2DCustodyInvalidated("pre-cutoff evidence rejected")
    if (
        start.day != 1
        or start.hour != 0
        or start.minute != 0
        or start.second != 0
        or start.microsecond != 0
        or end != _next_month_boundary(start)
    ):
        raise Generation2DCustodyInvalidated(
            "evidence window must be exactly one complete UTC month"
        )
