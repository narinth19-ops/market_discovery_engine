from __future__ import annotations

import importlib
import inspect
import json
from pathlib import Path

import pytest

from src.research.strategy import generation2c_production_invocation as invocation
from src.research.strategy import (
    generation2c_production_release_preflight_authority as preflight,
)
from src.research.strategy import (
    generation2c_one_time_production_execution_authorization as authorization,
)


MODULE_NAME = (
    "src.research.strategy.generation2c_authorized_execution_adapter"
)

EXPECTED_CLAIM_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim.json"
)

EXPECTED_CLAIM_NAMESPACE = (
    "MDE_GENERATION2C_AUTHORIZED_EXECUTION_CLAIM_V1"
)


def _module():
    return importlib.import_module(MODULE_NAME)



@pytest.fixture(autouse=True)
def _stub_execution_control_source_authority(
    monkeypatch: pytest.MonkeyPatch,
):
    """
    Adapter unit tests isolate claim/invocation behavior.

    Runtime execution-control source verification is covered separately by
    test_generation2c_execution_control_authority_runtime_binding.py.
    """
    module = _module()

    monkeypatch.setattr(
        module,
        "load_generation2c_execution_control_source_authority",
        lambda: object(),
    )
    monkeypatch.setattr(
        module,
        "verify_generation2c_execution_control_source_authority",
        lambda **kwargs: None,
    )


def _authorization():
    values = {
        "authorization_namespace": (
            authorization.
            GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE
        ),
        "repository_branch": preflight.GENERATION2C_PRODUCTION_BRANCH,
        "external_source_authority_identity": (
            preflight.GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY
        ),
        "generation2b_sizing_replay_authority_identity": (
            preflight.GENERATION2C_G2B_SIZING_REPLAY_AUTHORITY_IDENTITY
        ),
        "generation2b_semantic_identity": (
            invocation.GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        ),
        "generation2b_artifact_identity": (
            invocation.GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        ),
        "generation2b_artifact_sha256": (
            invocation.GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256
        ),
        "target_risk_fraction": (
            invocation.GENERATION2C_TARGET_RISK_FRACTION
        ),
        "strategy_hypothesis_ids": invocation.GENERATION2C_STRATEGY_IDS,
        "production_destination": (
            invocation.GENERATION2C_PRODUCTION_OUTPUT_PATH
        ),
        "maximum_execution_count": 1,
    }

    identity = (
        authorization.
        compute_generation2c_one_time_execution_authorization_identity(
            **values
        )
    )

    return (
        authorization.
        Generation2COneTimeProductionExecutionAuthorization(
            **values,
            authorization_identity=identity,
        )
    )


def test_public_surface_and_claim_contract_are_exact() -> None:
    module = _module()

    assert (
        module.GENERATION2C_EXECUTION_CLAIM_NAMESPACE
        == EXPECTED_CLAIM_NAMESPACE
    )
    assert module.GENERATION2C_EXECUTION_CLAIM_PATH == EXPECTED_CLAIM_PATH
    assert hasattr(module, "execute_generation2c_authorized_production")


def test_adapter_accepts_only_authorization_and_repository_root() -> None:
    module = _module()

    signature = inspect.signature(
        module.execute_generation2c_authorized_production
    )

    assert tuple(signature.parameters) == (
        "authorization",
        "repository_root",
    )


def test_wrong_authorization_type_fails_before_preflight_or_invocation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    events: list[str] = []

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        lambda **kwargs: events.append("preflight"),
    )
    monkeypatch.setattr(
        module,
        "invoke_generation2c_production",
        lambda **kwargs: events.append("invoke"),
    )

    with pytest.raises(TypeError):
        module.execute_generation2c_authorized_production(
            authorization=object(),
            repository_root=tmp_path,
        )

    assert events == []


def test_tampered_authorization_identity_fails_before_preflight(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    authority = _authorization()
    events: list[str] = []

    object.__setattr__(
        authority,
        "authorization_identity",
        "sha256:" + ("0" * 64),
    )

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        lambda **kwargs: events.append("preflight"),
    )

    with pytest.raises(ValueError, match="authorization identity"):
        module.execute_generation2c_authorized_production(
            authorization=authority,
            repository_root=tmp_path,
        )

    assert events == []


def test_adapter_repreflights_then_claims_before_invocation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    authority = _authorization()
    events: list[str] = []

    def fake_preflight(*, authority, repository_root):
        events.append("preflight")
        return preflight.Generation2CProductionPreflightResult(
            authorized=True,
            production_destination=(
                repository_root / authority.production_destination
            ),
        )

    def fake_invocation(**kwargs):
        claim = tmp_path / EXPECTED_CLAIM_PATH
        assert claim.exists()
        events.append("invoke")
        return object()

    monkeypatch.setattr(
        module,
        "preflight_generation2c_production_release",
        fake_preflight,
    )
    monkeypatch.setattr(
        module,
        "invoke_generation2c_production",
        fake_invocation,
    )

    module.execute_generation2c_authorized_production(
        authorization=authority,
        repository_root=tmp_path,
    )

    assert events == ["preflight", "invoke"]


def test_execution_claim_binds_exact_authorization_and_destination(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    authority = _authorization()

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
    monkeypatch.setattr(
        module,
        "invoke_generation2c_production",
        lambda **kwargs: object(),
    )

    module.execute_generation2c_authorized_production(
        authorization=authority,
        repository_root=tmp_path,
    )

    document = json.loads(
        (tmp_path / EXPECTED_CLAIM_PATH).read_text()
    )

    assert document == {
        "authorization_identity": authority.authorization_identity,
        "claim_namespace": EXPECTED_CLAIM_NAMESPACE,
        "execution_count": 1,
        "production_destination": (
            authority.production_destination.as_posix()
        ),
    }


def test_second_execution_is_blocked_before_second_invocation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    authority = _authorization()
    invocations: list[str] = []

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

    def fake_invocation(**kwargs):
        invocations.append("invoke")
        return object()

    monkeypatch.setattr(
        module,
        "invoke_generation2c_production",
        fake_invocation,
    )

    module.execute_generation2c_authorized_production(
        authorization=authority,
        repository_root=tmp_path,
    )

    with pytest.raises(FileExistsError):
        module.execute_generation2c_authorized_production(
            authorization=authority,
            repository_root=tmp_path,
        )

    assert invocations == ["invoke"]


def test_failed_execution_consumes_authorization_and_retry_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    authority = _authorization()
    invocations: list[str] = []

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

    def failing_invocation(**kwargs):
        invocations.append("invoke")
        raise RuntimeError("production attempt failed")

    monkeypatch.setattr(
        module,
        "invoke_generation2c_production",
        failing_invocation,
    )

    with pytest.raises(
        RuntimeError,
        match="production attempt failed",
    ):
        module.execute_generation2c_authorized_production(
            authorization=authority,
            repository_root=tmp_path,
        )

    assert (tmp_path / EXPECTED_CLAIM_PATH).exists()

    with pytest.raises(FileExistsError):
        module.execute_generation2c_authorized_production(
            authorization=authority,
            repository_root=tmp_path,
        )

    assert invocations == ["invoke"]


def test_invocation_receives_only_frozen_authorized_science(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    authority = _authorization()
    observed = {}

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

    def fake_invocation(**kwargs):
        observed.update(kwargs)
        return object()

    monkeypatch.setattr(
        module,
        "invoke_generation2c_production",
        fake_invocation,
    )

    module.execute_generation2c_authorized_production(
        authorization=authority,
        repository_root=tmp_path,
    )

    assert observed == {
        "generation2b_semantic_identity": (
            authority.generation2b_semantic_identity
        ),
        "generation2b_artifact_identity": (
            authority.generation2b_artifact_identity
        ),
        "target_risk_fraction": authority.target_risk_fraction,
        "strategy_hypothesis_ids": authority.strategy_hypothesis_ids,
        "repository_root": tmp_path,
    }


def test_adapter_does_not_bypass_canonical_production_invocation() -> None:
    module = _module()

    source = Path(module.__file__).read_text()

    assert "invoke_generation2c_production" in source

    forbidden = (
        "run_generation2c_portfolio_feasibility",
        "publish_generation2c_portfolio_feasibility_result",
        "evaluate_generation2c",
        "rev-parse HEAD",
        "authorized_code_commit",
        "scientific_code_commit",
    )

    for token in forbidden:
        assert token not in source


def test_red_contract_keeps_real_production_state_absent() -> None:
    repository_root = Path(__file__).resolve().parents[3]

    assert not (
        repository_root
        / invocation.GENERATION2C_PRODUCTION_OUTPUT_PATH
    ).exists()

    assert not (
        repository_root / EXPECTED_CLAIM_PATH
    ).exists()
