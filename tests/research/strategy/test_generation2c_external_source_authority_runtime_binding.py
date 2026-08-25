from __future__ import annotations

from pathlib import Path

import pytest


PRODUCTION_OUTPUT = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)


def _module():
    from src.research.strategy import generation2c_production_invocation

    return generation2c_production_invocation


def test_runtime_binding_imports_external_authority_boundary() -> None:
    module = _module()

    assert hasattr(
        module,
        "load_generation2c_external_production_source_authority",
    )
    assert hasattr(
        module,
        "verify_generation2c_external_production_source_authority",
    )


def test_runtime_binding_has_no_embedded_source_authority_inventory() -> None:
    source = Path(
        "src/research/strategy/generation2c_production_invocation.py"
    ).read_text(encoding="utf-8")

    assert "GENERATION2C_AUTHORIZED_SOURCE_SHA256" not in source
    assert "cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a" not in source


def test_external_authority_verification_occurs_before_generation2b_and_ingress(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    events: list[str] = []

    monkeypatch.setattr(
        module,
        "_verify_requested_authority",
        lambda **kwargs: events.append("requested"),
    )
    monkeypatch.setattr(
        module,
        "_verify_repository_authority",
        lambda repository_root: events.append("repository"),
    )

    authority = object()

    monkeypatch.setattr(
        module,
        "load_generation2c_external_production_source_authority",
        lambda: events.append("authority-load") or authority,
    )
    monkeypatch.setattr(
        module,
        "verify_generation2c_external_production_source_authority",
        lambda *, authority, repository_root: (
            events.append("authority-verify")
        ),
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: events.append("generation2b"),
    )

    def stop_at_ingress():
        events.append("ingress")
        raise RuntimeError("stop before evaluation")

    monkeypatch.setattr(
        module,
        "ingest_generation2c_sized_trade_replay",
        stop_at_ingress,
    )
    monkeypatch.setattr(
        module,
        "run_generation2c_portfolio_feasibility",
        lambda **kwargs: pytest.fail("runner must not execute"),
    )

    with pytest.raises(RuntimeError, match="stop before evaluation"):
        module.invoke_generation2c_production(
            generation2b_semantic_identity="unused",
            generation2b_artifact_identity="unused",
            target_risk_fraction="unused",
            strategy_hypothesis_ids=(),
        )

    assert events == [
        "requested",
        "repository",
        "authority-load",
        "authority-verify",
        "generation2b",
        "ingress",
    ]


def test_external_authority_failure_blocks_ingress_and_runner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    executed: list[str] = []

    monkeypatch.setattr(
        module,
        "_verify_requested_authority",
        lambda **kwargs: None,
    )
    monkeypatch.setattr(
        module,
        "_verify_repository_authority",
        lambda repository_root: None,
    )
    monkeypatch.setattr(
        module,
        "load_generation2c_external_production_source_authority",
        lambda: object(),
    )

    def reject_authority(*, authority, repository_root):
        raise ValueError("production source SHA-256 mismatch")

    monkeypatch.setattr(
        module,
        "verify_generation2c_external_production_source_authority",
        reject_authority,
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: executed.append("generation2b"),
    )
    monkeypatch.setattr(
        module,
        "ingest_generation2c_sized_trade_replay",
        lambda: executed.append("ingress"),
    )
    monkeypatch.setattr(
        module,
        "run_generation2c_portfolio_feasibility",
        lambda **kwargs: executed.append("runner"),
    )

    with pytest.raises(ValueError, match="source.*SHA-256 mismatch"):
        module.invoke_generation2c_production(
            generation2b_semantic_identity="unused",
            generation2b_artifact_identity="unused",
            target_risk_fraction="unused",
            strategy_hypothesis_ids=(),
        )

    assert executed == []


def test_runtime_binding_does_not_execute_or_publish_in_red_phase() -> None:
    assert not PRODUCTION_OUTPUT.exists()
