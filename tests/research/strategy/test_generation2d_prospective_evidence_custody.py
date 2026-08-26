from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest


UTC = timezone.utc
REPOSITORY_BOUNDARY = datetime(2026, 6, 26, 16, 58, tzinfo=UTC)
DECLARATION_TIME = datetime(2026, 8, 27, 3, 0, tzinfo=UTC)
ACTIVATION_TIME = datetime(2026, 8, 27, 3, 1, tzinfo=UTC)
SOURCE_IDENTITY = "sha256:" + "a" * 64
OWNER_DECLARATION_PATH = Path(
    "docs/strategy-research/generation-2d/52-owner-exposure-declaration.json"
)
SOURCE_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-2d/"
    "53-future-source-admission-authority.json"
)
ACTIVATION_CONTRACT_PATH = Path(
    "docs/strategy-research/generation-2d/54-custody-activation.json"
)
CLOCK_CHECKPOINT_PATH = Path(
    "docs/strategy-research/generation-2d/"
    "55-prospective-clock-start-checkpoint.json"
)


def _module():
    from src.research.strategy import generation2d_prospective_evidence_custody

    return generation2d_prospective_evidence_custody


def _declaration():
    module = _module()
    return module.materialize_researcher_exposure_declaration(
        last_manual_exposure_timestamp=REPOSITORY_BOUNDARY,
        post_declared_timestamp_exposure_status=module.NO_LATER_EXPOSURE,
        unrecorded_external_evidence_status=(
            module.NO_UNRECORDED_EXTERNAL_EVIDENCE
        ),
        declaration_owner="PROJECT_OWNER",
        declaration_timestamp_utc=DECLARATION_TIME,
    )


def _contract():
    return _module().materialize_custody_activation_contract(
        researcher_exposure_declaration=_declaration(),
        formal_custody_activation_timestamp_utc=ACTIVATION_TIME,
        governed_source_manifest_identity=SOURCE_IDENTITY,
    )


@pytest.mark.parametrize(
    ("anchor", "expected"),
    (
        (
            datetime(2026, 6, 26, 16, 58, tzinfo=UTC),
            datetime(2026, 7, 1, tzinfo=UTC),
        ),
        (
            datetime(2026, 7, 1, tzinfo=UTC),
            datetime(2026, 8, 1, tzinfo=UTC),
        ),
        (
            datetime(2026, 7, 31, 23, 59, 59, tzinfo=UTC),
            datetime(2026, 8, 1, tzinfo=UTC),
        ),
    ),
)
def test_cutoff_is_first_strictly_later_utc_month_boundary(anchor, expected) -> None:
    module = _module()
    assert module.derive_calibration_eligibility_cutoff(anchor, anchor) == expected


def test_cutoff_uses_later_exposure_timestamp() -> None:
    module = _module()
    exposure = datetime(2026, 9, 8, tzinfo=UTC)
    activation = datetime(2026, 8, 27, tzinfo=UTC)
    assert module.derive_calibration_eligibility_cutoff(exposure, activation) == (
        datetime(2026, 10, 1, tzinfo=UTC)
    )


def test_cutoff_uses_later_custody_activation_timestamp() -> None:
    module = _module()
    exposure = datetime(2026, 6, 26, tzinfo=UTC)
    activation = datetime(2026, 9, 8, tzinfo=UTC)
    assert module.derive_calibration_eligibility_cutoff(exposure, activation) == (
        datetime(2026, 10, 1, tzinfo=UTC)
    )


@pytest.mark.parametrize(
    "bad_timestamp",
    (
        datetime(2026, 8, 27),
        datetime(2026, 8, 27, tzinfo=timezone(timedelta(hours=7))),
    ),
)
def test_cutoff_rejects_non_utc_timestamps(bad_timestamp) -> None:
    with pytest.raises(ValueError, match="UTC"):
        _module().derive_calibration_eligibility_cutoff(
            bad_timestamp, ACTIVATION_TIME
        )


def test_declaration_identity_is_stable_and_mutation_is_rejected() -> None:
    module = _module()
    first = _declaration()
    second = _declaration()
    assert first == second
    assert first.declaration_identity.startswith("sha256:")
    module.verify_researcher_exposure_declaration(first)
    with pytest.raises(FrozenInstanceError):
        first.declaration_owner = "CHANGED"
    with pytest.raises(ValueError, match="identity"):
        module.verify_researcher_exposure_declaration(
            replace(first, declaration_owner="CHANGED")
        )


def test_materialized_owner_declaration_binds_exact_owner_authority() -> None:
    module = _module()
    declaration = module.load_researcher_exposure_declaration(
        OWNER_DECLARATION_PATH
    )
    module.verify_researcher_exposure_declaration(declaration)
    assert declaration.last_manual_exposure_timestamp == REPOSITORY_BOUNDARY
    assert declaration.post_declared_timestamp_exposure_status == (
        module.NO_LATER_EXPOSURE
    )
    assert declaration.unrecorded_external_evidence_status == (
        module.NO_UNRECORDED_EXTERNAL_EVIDENCE
    )
    assert declaration.declaration_authority == "PROJECT_OWNER"
    assert declaration.project_context == "PERSONAL_SINGLE_OWNER_RESEARCH"
    assert declaration.declaration_timestamp_utc > REPOSITORY_BOUNDARY


def test_declaration_timestamp_does_not_redefine_exposure_boundary() -> None:
    module = _module()
    declaration = module.load_researcher_exposure_declaration(
        OWNER_DECLARATION_PATH
    )
    later_declaration = module.materialize_researcher_exposure_declaration(
        last_manual_exposure_timestamp=REPOSITORY_BOUNDARY,
        post_declared_timestamp_exposure_status=module.NO_LATER_EXPOSURE,
        unrecorded_external_evidence_status=(
            module.NO_UNRECORDED_EXTERNAL_EVIDENCE
        ),
        declaration_owner="PROJECT_OWNER",
        declaration_timestamp_utc=declaration.declaration_timestamp_utc
        + timedelta(seconds=1),
    )
    assert later_declaration.last_manual_exposure_timestamp == REPOSITORY_BOUNDARY
    assert later_declaration.declaration_identity != declaration.declaration_identity


def test_declaration_rejects_unresolved_or_positive_later_exposure() -> None:
    module = _module()
    with pytest.raises(ValueError, match="later exposure"):
        module.materialize_researcher_exposure_declaration(
            last_manual_exposure_timestamp=REPOSITORY_BOUNDARY,
            post_declared_timestamp_exposure_status="LATER_EXPOSURE_EXISTS",
            unrecorded_external_evidence_status=(
                module.NO_UNRECORDED_EXTERNAL_EVIDENCE
            ),
            declaration_owner="PROJECT_OWNER",
            declaration_timestamp_utc=DECLARATION_TIME,
        )


def test_declaration_cannot_predate_repository_provable_exposure() -> None:
    module = _module()
    with pytest.raises(ValueError, match="repository-provable"):
        module.materialize_researcher_exposure_declaration(
            last_manual_exposure_timestamp=datetime(2026, 6, 1, tzinfo=UTC),
            post_declared_timestamp_exposure_status=module.NO_LATER_EXPOSURE,
            unrecorded_external_evidence_status=(
                module.NO_UNRECORDED_EXTERNAL_EVIDENCE
            ),
            declaration_owner="PROJECT_OWNER",
            declaration_timestamp_utc=DECLARATION_TIME,
        )


def test_future_source_authority_starts_empty_and_identity_bound() -> None:
    module = _module()
    authority = module.load_future_source_admission_authority(
        SOURCE_AUTHORITY_PATH
    )
    module.verify_future_source_admission_authority(authority)
    assert authority.scientific_namespace == (
        "MDE_GENERATION_2D_FUTURE_XAUUSD_SOURCE_ADMISSION_V1"
    )
    assert authority.admitted_package_identities == ()
    assert authority.package_state == "NO_FUTURE_PACKAGES_ADMITTED_AT_ACTIVATION"
    assert authority.pre_cutoff_evidence_rule == "REJECT"
    assert authority.partial_month_rule == "REJECT"


def test_future_source_authority_rejects_substitution_and_namespace_reuse() -> None:
    module = _module()
    authority = module.load_future_source_admission_authority(
        SOURCE_AUTHORITY_PATH
    )
    with pytest.raises(ValueError, match="provider"):
        module.verify_future_source_admission_authority(
            replace(authority, provider="SUBSTITUTED_PROVIDER")
        )
    with pytest.raises(ValueError, match="distinct"):
        module.verify_future_source_admission_authority(
            replace(
                authority,
                evaluation_evidence_namespace=(
                    authority.calibration_evidence_namespace
                ),
            )
        )


def test_future_source_authority_mutation_requires_new_identity() -> None:
    module = _module()
    authority = module.load_future_source_admission_authority(
        SOURCE_AUTHORITY_PATH
    )
    with pytest.raises(ValueError, match="package"):
        module.verify_future_source_admission_authority(
            replace(authority, admitted_package_identities=("sha256:" + "f" * 64,))
        )


def test_custody_contract_identity_is_stable_and_verifies() -> None:
    module = _module()
    first = _contract()
    second = _contract()
    assert first == second
    assert first.custody_identity.startswith("sha256:")
    module.verify_custody_activation_contract(
        first, researcher_exposure_declaration=_declaration()
    )


def test_custody_rejects_declaration_and_custody_identity_mismatch() -> None:
    module = _module()
    contract = _contract()
    with pytest.raises(ValueError, match="declaration identity"):
        module.verify_custody_activation_contract(
            contract,
            researcher_exposure_declaration=replace(
                _declaration(), declaration_identity="sha256:" + "b" * 64
            ),
        )
    with pytest.raises(ValueError, match="custody identity"):
        module.verify_custody_activation_contract(
            replace(contract, governed_source_manifest_identity="sha256:" + "c" * 64),
            researcher_exposure_declaration=_declaration(),
        )


def test_custody_rejects_backdated_activation() -> None:
    module = _module()
    with pytest.raises(ValueError, match="activation.*declaration"):
        module.materialize_custody_activation_contract(
            researcher_exposure_declaration=_declaration(),
            formal_custody_activation_timestamp_utc=DECLARATION_TIME
            - timedelta(seconds=1),
            governed_source_manifest_identity=SOURCE_IDENTITY,
        )


def test_custody_rejects_namespace_collision_and_policy_mutation() -> None:
    module = _module()
    contract = _contract()
    collision = replace(
        contract,
        evaluation_evidence_namespace=contract.calibration_evidence_namespace,
    )
    with pytest.raises(ValueError, match="distinct"):
        module.verify_custody_activation_contract(
            collision, researcher_exposure_declaration=_declaration()
        )
    mutated = replace(contract, revision_policy="ALLOW_SOURCE_REPLACEMENT")
    with pytest.raises(ValueError, match="revision_policy"):
        module.verify_custody_activation_contract(
            mutated, researcher_exposure_declaration=_declaration()
        )


def test_evidence_window_rejects_pre_cutoff_and_partial_months() -> None:
    module = _module()
    contract = _contract()
    cutoff = module.derive_contract_calibration_eligibility_cutoff(contract)
    with pytest.raises(module.Generation2DCustodyInvalidated, match="pre-cutoff"):
        module.verify_governed_evidence_window(
            contract,
            window_start_utc=cutoff - timedelta(days=1),
            window_end_exclusive_utc=cutoff,
            evidence_namespace=contract.calibration_evidence_namespace,
            governed_source_manifest_identity=SOURCE_IDENTITY,
        )
    with pytest.raises(
        module.Generation2DCustodyInvalidated,
        match="complete UTC month",
    ):
        module.verify_governed_evidence_window(
            contract,
            window_start_utc=cutoff,
            window_end_exclusive_utc=cutoff + timedelta(days=15),
            evidence_namespace=contract.calibration_evidence_namespace,
            governed_source_manifest_identity=SOURCE_IDENTITY,
        )


def test_evidence_window_rejects_unlogged_access_source_replacement_and_reuse() -> None:
    module = _module()
    contract = _contract()
    cutoff = module.derive_contract_calibration_eligibility_cutoff(contract)
    next_month = datetime(cutoff.year, cutoff.month + 1, 1, tzinfo=UTC)
    common = dict(
        contract=contract,
        window_start_utc=cutoff,
        window_end_exclusive_utc=next_month,
        evidence_namespace=contract.calibration_evidence_namespace,
        governed_source_manifest_identity=SOURCE_IDENTITY,
    )
    with pytest.raises(module.Generation2DCustodyInvalidated, match="logged"):
        module.verify_governed_evidence_window(**common, access_logged=False)
    with pytest.raises(module.Generation2DCustodyInvalidated, match="source"):
        module.verify_governed_evidence_window(
            **{**common, "governed_source_manifest_identity": "sha256:" + "d" * 64}
        )
    with pytest.raises(module.Generation2DCustodyInvalidated, match="reuse"):
        module.verify_governed_evidence_window(
            **{
                **common,
                "evidence_namespace": contract.evaluation_evidence_namespace,
            },
            previously_used_evidence_namespaces=(
                contract.calibration_evidence_namespace,
            ),
        )


def test_accidental_exposure_requires_new_later_cutoff() -> None:
    module = _module()
    contract = _contract()
    cutoff = module.derive_contract_calibration_eligibility_cutoff(contract)
    next_month = datetime(cutoff.year, cutoff.month + 1, 1, tzinfo=UTC)
    with pytest.raises(
        module.Generation2DCustodyInvalidated,
        match="new later cutoff",
    ):
        module.verify_governed_evidence_window(
            contract,
            window_start_utc=cutoff,
            window_end_exclusive_utc=next_month,
            evidence_namespace=contract.calibration_evidence_namespace,
            governed_source_manifest_identity=SOURCE_IDENTITY,
            accidental_exposure_occurred=True,
        )


def test_valid_complete_month_is_verify_only() -> None:
    module = _module()
    contract = _contract()
    cutoff = module.derive_contract_calibration_eligibility_cutoff(contract)
    next_month = datetime(cutoff.year, cutoff.month + 1, 1, tzinfo=UTC)
    assert (
        module.verify_governed_evidence_window(
            contract,
            window_start_utc=cutoff,
            window_end_exclusive_utc=next_month,
            evidence_namespace=contract.calibration_evidence_namespace,
            governed_source_manifest_identity=SOURCE_IDENTITY,
        )
        is None
    )


def test_materialized_activation_and_clock_checkpoint_verify() -> None:
    module = _module()
    declaration = module.load_researcher_exposure_declaration(
        OWNER_DECLARATION_PATH
    )
    source = module.load_future_source_admission_authority(SOURCE_AUTHORITY_PATH)
    contract = module.load_custody_activation_contract(
        ACTIVATION_CONTRACT_PATH,
        researcher_exposure_declaration=declaration,
    )
    checkpoint = module.load_prospective_clock_checkpoint(CLOCK_CHECKPOINT_PATH)
    module.verify_prospective_clock_checkpoint(
        checkpoint,
        researcher_exposure_declaration=declaration,
        future_source_authority=source,
        custody_activation_contract=contract,
    )
    assert checkpoint.prospective_clock_status == "STARTED"
    assert checkpoint.calibration_eligibility_cutoff == datetime(
        2026, 9, 1, tzinfo=UTC
    )
    assert checkpoint.admitted_evidence_identities == ()


@pytest.mark.parametrize(
    "replacement",
    (
        {"calibration_eligibility_cutoff": ACTIVATION_TIME},
        {"calibration_eligibility_cutoff": datetime(2026, 9, 2, tzinfo=UTC)},
        {"p3_calibration_execution": "AUTHORIZED"},
        {"generation_2d_evaluation": "AUTHORIZED"},
        {"admitted_evidence_identities": ("sha256:" + "e" * 64,)},
    ),
)
def test_clock_checkpoint_rejects_cutoff_execution_and_evidence_mutation(
    replacement,
) -> None:
    module = _module()
    declaration = module.load_researcher_exposure_declaration(
        OWNER_DECLARATION_PATH
    )
    source = module.load_future_source_admission_authority(SOURCE_AUTHORITY_PATH)
    contract = module.load_custody_activation_contract(
        ACTIVATION_CONTRACT_PATH,
        researcher_exposure_declaration=declaration,
    )
    checkpoint = module.load_prospective_clock_checkpoint(CLOCK_CHECKPOINT_PATH)
    with pytest.raises(ValueError):
        module.verify_prospective_clock_checkpoint(
            replace(checkpoint, **replacement),
            researcher_exposure_declaration=declaration,
            future_source_authority=source,
            custody_activation_contract=contract,
        )


def test_clock_checkpoint_rejects_source_mutation_and_namespace_reuse() -> None:
    module = _module()
    declaration = module.load_researcher_exposure_declaration(
        OWNER_DECLARATION_PATH
    )
    source = module.load_future_source_admission_authority(SOURCE_AUTHORITY_PATH)
    contract = module.load_custody_activation_contract(
        ACTIVATION_CONTRACT_PATH,
        researcher_exposure_declaration=declaration,
    )
    checkpoint = module.load_prospective_clock_checkpoint(CLOCK_CHECKPOINT_PATH)
    with pytest.raises(ValueError):
        module.verify_prospective_clock_checkpoint(
            replace(
                checkpoint,
                governed_source_authority_identity="sha256:" + "d" * 64,
            ),
            researcher_exposure_declaration=declaration,
            future_source_authority=source,
            custody_activation_contract=contract,
        )
    with pytest.raises(ValueError, match="distinct"):
        module.verify_prospective_clock_checkpoint(
            replace(
                checkpoint,
                evaluation_evidence_namespace=(
                    checkpoint.calibration_evidence_namespace
                ),
            ),
            researcher_exposure_declaration=declaration,
            future_source_authority=source,
            custody_activation_contract=contract,
        )


def test_authority_remains_unactivated_and_source_is_verify_only() -> None:
    from pathlib import Path

    authority = Path(
        "docs/strategy-research/generation-2d/"
        "51-prospective-evidence-custody-activation-contract.md"
    ).read_text()
    source = Path(
        "src/research/strategy/generation2d_prospective_evidence_custody.py"
    ).read_text()
    assert "CALIBRATION_ELIGIBILITY_CUTOFF = UNRESOLVED" in authority
    assert "P3_CALIBRATION_EXECUTION = NOT_AUTHORIZED" in authority
    assert "GENERATION_2D_EVALUATION = NOT_AUTHORIZED" in authority
    assert "run_generation2d" not in source
    assert "publish" not in source
    assert "results/" not in source
