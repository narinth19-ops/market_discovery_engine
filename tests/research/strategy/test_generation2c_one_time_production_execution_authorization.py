from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
import importlib
from pathlib import Path

import pytest


MODULE_NAME = (
    "src.research.strategy."
    "generation2c_one_time_production_execution_authorization"
)

PRODUCTION_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)

EXPECTED_NAMESPACE = (
    "MDE_GENERATION2C_ONE_TIME_PRODUCTION_EXECUTION_AUTHORIZATION_V1"
)


def _module():
    return importlib.import_module(MODULE_NAME)


def _preflight_module():
    return importlib.import_module(
        "src.research.strategy."
        "generation2c_production_release_preflight_authority"
    )


def _invocation_module():
    return importlib.import_module(
        "src.research.strategy.generation2c_production_invocation"
    )


def _release_authority():
    preflight = _preflight_module()
    invocation = _invocation_module()

    return preflight.Generation2CProductionReleaseAuthority(
        repository_branch=preflight.GENERATION2C_PRODUCTION_BRANCH,
        external_source_authority_identity=(
            preflight.GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY
        ),
        generation2b_sizing_replay_authority_identity=(
            preflight.GENERATION2C_G2B_SIZING_REPLAY_AUTHORITY_IDENTITY
        ),
        generation2b_semantic_identity=(
            invocation.GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        ),
        generation2b_artifact_identity=(
            invocation.GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        ),
        generation2b_artifact_sha256=(
            invocation.GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256
        ),
        target_risk_fraction=invocation.GENERATION2C_TARGET_RISK_FRACTION,
        strategy_hypothesis_ids=invocation.GENERATION2C_STRATEGY_IDS,
        production_destination=invocation.GENERATION2C_PRODUCTION_OUTPUT_PATH,
    )


def test_public_surface_and_namespace_are_exact() -> None:
    module = _module()

    assert (
        module.GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE
        == EXPECTED_NAMESPACE
    )
    assert hasattr(
        module,
        "Generation2COneTimeProductionExecutionAuthorization",
    )
    assert hasattr(
        module,
        "authorize_generation2c_one_time_production_execution",
    )
    assert hasattr(
        module,
        "compute_generation2c_one_time_execution_authorization_identity",
    )


def test_authorization_is_immutable_and_binds_exact_execution_preimage() -> None:
    module = _module()

    expected_fields = (
        "authorization_namespace",
        "repository_branch",
        "external_source_authority_identity",
        "generation2b_sizing_replay_authority_identity",
        "generation2b_semantic_identity",
        "generation2b_artifact_identity",
        "generation2b_artifact_sha256",
        "target_risk_fraction",
        "strategy_hypothesis_ids",
        "production_destination",
        "maximum_execution_count",
        "authorization_identity",
    )

    assert tuple(
        field.name
        for field in fields(
            module.Generation2COneTimeProductionExecutionAuthorization
        )
    ) == expected_fields


def test_authorization_allows_exactly_one_execution() -> None:
    module = _module()

    authority_type = (
        module.Generation2COneTimeProductionExecutionAuthorization
    )

    assert module.GENERATION2C_MAXIMUM_AUTHORIZED_EXECUTION_COUNT == 1

    assert "maximum_execution_count" in {
        field.name for field in fields(authority_type)
    }


def test_authorization_identity_is_deterministic_for_same_frozen_preimage(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    preflight = _preflight_module()

    release_authority = _release_authority()

    def fake_preflight(*, authority, repository_root):
        assert authority == release_authority
        assert repository_root == tmp_path
        return preflight.Generation2CProductionPreflightResult(
            authorized=True,
            production_destination=(
                tmp_path / release_authority.production_destination
            ),
        )

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        fake_preflight,
    )

    first = module.authorize_generation2c_one_time_production_execution(
        authority=release_authority,
        repository_root=tmp_path,
    )
    second = module.authorize_generation2c_one_time_production_execution(
        authority=release_authority,
        repository_root=tmp_path,
    )

    assert first == second
    assert first.authorization_identity == second.authorization_identity
    assert first.authorization_identity.startswith("sha256:")


def test_authorization_runs_preflight_before_issuing_authority(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    preflight = _preflight_module()

    release_authority = _release_authority()
    events: list[str] = []

    def fake_preflight(*, authority, repository_root):
        events.append("preflight")
        return preflight.Generation2CProductionPreflightResult(
            authorized=True,
            production_destination=(
                repository_root / authority.production_destination
            ),
        )

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        fake_preflight,
    )

    result = module.authorize_generation2c_one_time_production_execution(
        authority=release_authority,
        repository_root=tmp_path,
    )

    events.append("authorization-returned")

    assert events == ["preflight", "authorization-returned"]
    assert result.maximum_execution_count == 1


def test_preflight_failure_prevents_authorization(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()

    release_authority = _release_authority()

    def failing_preflight(*, authority, repository_root):
        raise ValueError("preflight rejected")

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        failing_preflight,
    )

    with pytest.raises(ValueError, match="preflight rejected"):
        module.authorize_generation2c_one_time_production_execution(
            authority=release_authority,
            repository_root=tmp_path,
        )


def test_wrong_release_authority_type_rejected_before_preflight(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()

    called: list[str] = []

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        lambda **kwargs: called.append("preflight"),
    )

    with pytest.raises(TypeError):
        module.authorize_generation2c_one_time_production_execution(
            authority=object(),
            repository_root=tmp_path,
        )

    assert called == []


def test_authorization_binds_canonical_destination(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    preflight = _preflight_module()

    release_authority = _release_authority()

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        lambda *, authority, repository_root: (
            preflight.Generation2CProductionPreflightResult(
                authorized=True,
                production_destination=(
                    repository_root / authority.production_destination
                ),
            )
        ),
    )

    result = module.authorize_generation2c_one_time_production_execution(
        authority=release_authority,
        repository_root=tmp_path,
    )

    assert result.production_destination == PRODUCTION_PATH


def test_authorization_does_not_import_or_call_production_execution_surface() -> None:
    module = _module()

    source = Path(module.__file__).read_text()

    forbidden = (
        "invoke_generation2c_production",
        "run_generation2c_portfolio_feasibility",
        "evaluate_generation2c",
        "publish_generation2c_portfolio_feasibility_result",
    )

    for symbol in forbidden:
        assert symbol not in source


def test_authorization_has_no_literal_git_head_scientific_authority() -> None:
    module = _module()

    source = Path(module.__file__).read_text()

    assert "rev-parse HEAD" not in source
    assert "git rev-parse" not in source
    assert "authorized_code_commit" not in source
    assert "scientific_code_commit" not in source


def test_authorization_does_not_create_consumption_marker_or_mutate_results() -> None:
    module = _module()

    source = Path(module.__file__).read_text()

    forbidden = (
        "write_text(",
        "write_bytes(",
        "mkdir(",
        "unlink(",
        "replace(",
        "rename(",
        "consumed.marker",
        "execution_count.json",
    )

    for token in forbidden:
        assert token not in source


def test_authorization_instance_is_frozen(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    preflight = _preflight_module()

    release_authority = _release_authority()

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        lambda *, authority, repository_root: (
            preflight.Generation2CProductionPreflightResult(
                authorized=True,
                production_destination=(
                    repository_root / authority.production_destination
                ),
            )
        ),
    )

    result = module.authorize_generation2c_one_time_production_execution(
        authority=release_authority,
        repository_root=tmp_path,
    )

    with pytest.raises(FrozenInstanceError):
        result.maximum_execution_count = 2


def test_red_contract_keeps_production_artifact_absent() -> None:
    repository_root = Path(__file__).resolve().parents[3]

    assert not (repository_root / PRODUCTION_PATH).exists()
