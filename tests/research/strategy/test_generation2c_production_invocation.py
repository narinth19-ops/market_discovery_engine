from __future__ import annotations

from pathlib import Path

import pytest


AUTHORIZED_CODE_COMMIT = (
    "f3644379521680b44f4da55623a7a7b7f74a67ff"
)

G2B_SEMANTIC_IDENTITY = (
    "sha256:"
    "4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)

G2B_ARTIFACT_IDENTITY = (
    "sha256:"
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)

G2B_ARTIFACT_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)

STRATEGY_IDS = (
    "STRAT_G1_0001_V1",
    "STRAT_G1_0013_V1",
    "STRAT_G1_0002_V1",
    "STRAT_G1_0016_V1",
    "STRAT_G1_0019_V1",
    "STRAT_G1_0024_V1",
    "STRAT_G1_0027_V1",
    "STRAT_G1_0023_V1",
    "STRAT_G1_0022_V1",
)


def _module():
    from src.research.strategy import (
        generation2c_production_invocation,
    )

    return generation2c_production_invocation


def test_production_invocation_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2CProductionInvocationResult",
    )
    assert hasattr(
        module,
        "invoke_generation2c_production",
    )


def test_legacy_literal_code_commit_authority_is_superseded() -> None:
    module = _module()

    assert not hasattr(
        module,
        "GENERATION2C_AUTHORIZED_CODE_COMMIT",
    )

    source = Path(
        "src/research/strategy/generation2c_production_invocation.py"
    ).read_text(encoding="utf-8")

    assert '"rev-parse", "HEAD"' not in source


def test_frozen_generation2b_authority_is_exact() -> None:
    module = _module()

    assert (
        module.GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        == G2B_SEMANTIC_IDENTITY
    )
    assert (
        module.GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        == G2B_ARTIFACT_IDENTITY
    )
    assert (
        module.GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256
        == G2B_ARTIFACT_SHA256
    )


def test_target_risk_and_strategy_family_are_frozen() -> None:
    module = _module()

    assert module.GENERATION2C_TARGET_RISK_FRACTION == "0.001"
    assert module.GENERATION2C_STRATEGY_IDS == STRATEGY_IDS


@pytest.mark.parametrize(
    "field,value",
    [
        (
            "generation2b_semantic_identity",
            "sha256:" + "a" * 64,
        ),
        (
            "generation2b_artifact_identity",
            "sha256:" + "b" * 64,
        ),
        (
            "target_risk_fraction",
            "0.002",
        ),
    ],
)
def test_wrong_scientific_authority_rejected_before_execution(
    field: str,
    value: str,
    monkeypatch,
) -> None:
    module = _module()

    called = False

    def forbidden_runner(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError(
            "runner must not execute before authority verification"
        )

    monkeypatch.setattr(
        module,
        "run_generation2c_portfolio_feasibility",
        forbidden_runner,
    )

    values = {
        "generation2b_semantic_identity": G2B_SEMANTIC_IDENTITY,
        "generation2b_artifact_identity": G2B_ARTIFACT_IDENTITY,
        "target_risk_fraction": "0.001",
        "strategy_hypothesis_ids": STRATEGY_IDS,
    }
    values[field] = value

    with pytest.raises(ValueError):
        module.invoke_generation2c_production(
            **values,
        )

    assert called is False


def test_wrong_strategy_family_rejected_before_execution(
    monkeypatch,
) -> None:
    module = _module()

    called = False

    def forbidden_runner(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError(
            "runner must not execute before family verification"
        )

    monkeypatch.setattr(
        module,
        "run_generation2c_portfolio_feasibility",
        forbidden_runner,
    )

    with pytest.raises(ValueError):
        module.invoke_generation2c_production(
            generation2b_semantic_identity=(
                G2B_SEMANTIC_IDENTITY
            ),
            generation2b_artifact_identity=(
                G2B_ARTIFACT_IDENTITY
            ),
            target_risk_fraction="0.001",
            strategy_hypothesis_ids=STRATEGY_IDS[:-1],
        )

    assert called is False


def test_production_destination_is_canonical() -> None:
    module = _module()

    assert (
        module.GENERATION2C_PRODUCTION_OUTPUT_PATH
        == Path(
            "results/strategy_research/"
            "generation_2c/"
            "portfolio_feasibility_result.json"
        )
    )


def test_invocation_does_not_bypass_runner_or_publication() -> None:
    module = _module()

    assert hasattr(
        module,
        "run_generation2c_portfolio_feasibility",
    )
    assert hasattr(
        module,
        "publish_generation2c_portfolio_feasibility_result",
    )


def test_invocation_result_is_immutable_surface() -> None:
    module = _module()

    assert hasattr(
        module.Generation2CProductionInvocationResult,
        "__dataclass_fields__",
    )


def test_production_artifact_not_created_by_red_contract() -> None:
    path = Path(
        "results/strategy_research/"
        "generation_2c/"
        "portfolio_feasibility_result.json"
    )

    assert not path.exists()
