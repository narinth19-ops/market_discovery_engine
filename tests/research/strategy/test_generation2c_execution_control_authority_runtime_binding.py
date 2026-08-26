from __future__ import annotations

from pathlib import Path

import pytest

from src.research.strategy import (
    generation2c_authorized_execution_adapter as adapter,
)
from src.research.strategy import (
    generation2c_one_time_production_execution_authorization as auth,
)
from src.research.strategy import (
    generation2c_production_invocation as invocation,
)
from src.research.strategy import (
    generation2c_production_release_preflight_authority as preflight,
)


def _authorization():
    values = {
        "authorization_namespace": (
            auth.GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE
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
        "target_risk_fraction": invocation.GENERATION2C_TARGET_RISK_FRACTION,
        "strategy_hypothesis_ids": invocation.GENERATION2C_STRATEGY_IDS,
        "production_destination": invocation.GENERATION2C_PRODUCTION_OUTPUT_PATH,
        "maximum_execution_count": 1,
    }

    identity = (
        auth.compute_generation2c_one_time_execution_authorization_identity(
            **values
        )
    )

    return auth.Generation2COneTimeProductionExecutionAuthorization(
        **values,
        authorization_identity=identity,
    )


def test_adapter_imports_execution_control_authority_boundary() -> None:
    source = Path(adapter.__file__).read_text()

    assert "load_generation2c_execution_control_source_authority" in source
    assert "verify_generation2c_execution_control_source_authority" in source


def test_control_source_authority_verifies_before_preflight_claim_and_invocation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authorization()
    events: list[str] = []

    monkeypatch.setattr(
        adapter,
        "_verify_authorization_identity",
        lambda value: events.append("authorization"),
    )

    monkeypatch.setattr(
        adapter,
        "load_generation2c_execution_control_source_authority",
        lambda: events.append("control-load") or object(),
        raising=False,
    )

    monkeypatch.setattr(
        adapter,
        "verify_generation2c_execution_control_source_authority",
        lambda **kwargs: events.append("control-verify"),
        raising=False,
    )

    monkeypatch.setattr(
        adapter,
        "preflight_generation2c_production_release",
        lambda **kwargs: (
            events.append("preflight")
            or preflight.Generation2CProductionPreflightResult(
                authorized=True,
                production_destination=(
                    tmp_path / authority.production_destination
                ),
            )
        ),
    )

    monkeypatch.setattr(
        adapter,
        "_create_execution_claim",
        lambda **kwargs: events.append("claim"),
    )

    monkeypatch.setattr(
        adapter,
        "invoke_generation2c_production",
        lambda **kwargs: events.append("invoke") or object(),
    )

    adapter.execute_generation2c_authorized_production(
        authorization=authority,
        repository_root=tmp_path,
    )

    assert events == [
        "authorization",
        "control-load",
        "control-verify",
        "preflight",
        "claim",
        "invoke",
    ]


def test_control_authority_failure_blocks_preflight_claim_and_invocation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authorization()
    executed: list[str] = []

    monkeypatch.setattr(
        adapter,
        "load_generation2c_execution_control_source_authority",
        lambda: object(),
        raising=False,
    )

    def reject(**kwargs):
        raise ValueError("control source authority rejected")

    monkeypatch.setattr(
        adapter,
        "verify_generation2c_execution_control_source_authority",
        reject,
        raising=False,
    )

    monkeypatch.setattr(
        adapter,
        "preflight_generation2c_production_release",
        lambda **kwargs: executed.append("preflight"),
    )
    monkeypatch.setattr(
        adapter,
        "_create_execution_claim",
        lambda **kwargs: executed.append("claim"),
    )
    monkeypatch.setattr(
        adapter,
        "invoke_generation2c_production",
        lambda **kwargs: executed.append("invoke"),
    )

    with pytest.raises(
        ValueError,
        match="control source authority rejected",
    ):
        adapter.execute_generation2c_authorized_production(
            authorization=authority,
            repository_root=tmp_path,
        )

    assert executed == []


def test_red_runtime_binding_keeps_real_production_state_absent() -> None:
    root = Path(__file__).resolve().parents[3]

    assert not (
        root
        / "results/strategy_research/generation_2c/"
        "portfolio_feasibility_result.json"
    ).exists()

    assert not (
        root
        / "results/strategy_research/generation_2c/"
        "portfolio_feasibility_execution_claim.json"
    ).exists()
