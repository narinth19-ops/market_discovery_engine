from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
from pathlib import Path

import pytest

from src.research.strategy import (
    generation2b_trade_level_sizing_replay as replay_module,
)
from src.research.strategy import (
    generation2b_trade_level_sizing_replay_execution_release as release_module,
)


INVOCATION_AUTHORITY_IDENTITY = (
    "sha256:42e5d8c82e6c76fffee38dfb632fef903caac05d6cd1005206cd33e6f1e3fada"
)
SCIENTIFIC_REPLAY_COMMIT = "f07f15abfe4c3fdd16134bbaeba893fca18cf5db"
EXECUTION_RELEASE_COMMIT = "4ad32ae74be63b0b5c6bacd1f327a4da7f0e1a15"
REPLAY_AUTHORITY_IDENTITY = (
    "sha256:0da17b25695ea103e578d2678762297df9bc34a4c082ad7155490008da61ac6f"
)
EXECUTION_RELEASE_AUTHORITY_IDENTITY = (
    "sha256:5295da97f54d18f8d9fdc648d6bfcc57b6a6ddc0a207781617612b632a685e81"
)
G2B_ARTIFACT_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f"
)
TARGET_RISK = "0.001"
SOURCE_ROW_COUNT = 584_914
STRATEGY_IDS = replay_module.GENERATION2B_REPLAY_STRATEGY_IDS
LEDGER_IDENTITIES = replay_module.GENERATION2B_REPLAY_LEDGER_IDENTITIES
DECIMAL_AUTHORITY = release_module.GENERATION2B_REPLAY_DECIMAL_CONTEXT_AUTHORITY
CANONICAL_OUTPUT_PATH = Path(
    "results/strategy_research/generation_2b/trade_level_sizing_replay.json"
)
G2B_ARTIFACT_PATH = Path(
    "results/strategy_research/generation_2b/corrected_execution_result.json"
)
G2C_OUTPUT_PATH = Path(
    "results/strategy_research/generation_2c/portfolio_feasibility_result.json"
)


def _module():
    from src.research.strategy import (
        generation2b_trade_level_sizing_replay_production_invocation,
    )

    return generation2b_trade_level_sizing_replay_production_invocation


def _release_authority():
    return release_module.Generation2BTradeLevelSizingReplayExecutionReleaseAuthority(
        execution_release_authority_identity=(
            EXECUTION_RELEASE_AUTHORITY_IDENTITY
        ),
        scientific_replay_code_commit=SCIENTIFIC_REPLAY_COMMIT,
        replay_authority_identity=REPLAY_AUTHORITY_IDENTITY,
        generation2b_semantic_result_identity=(
            replay_module.GENERATION2B_SEMANTIC_RESULT_IDENTITY
        ),
        generation2b_artifact_identity=(
            replay_module.GENERATION2B_ARTIFACT_IDENTITY
        ),
        generation2b_artifact_sha256=G2B_ARTIFACT_SHA256,
        generation2b_execution_manifest_identity=(
            replay_module.GENERATION2B_EXECUTION_MANIFEST_IDENTITY
        ),
        generation2a_normalized_result_identity=(
            replay_module.GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ),
        generation2b_phase2b_batch_result_identity=(
            replay_module.GENERATION2B_PHASE2B_BATCH_RESULT_IDENTITY
        ),
        generation2b_sizing_evaluator_code_identity=(
            replay_module.GENERATION2B_SIZING_EVALUATOR_CODE_IDENTITY
        ),
        target_risk_fraction=TARGET_RISK,
        strategy_hypothesis_ids=STRATEGY_IDS,
        ledger_identities=LEDGER_IDENTITIES,
        per_ledger_row_counts=(
            release_module.GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS
        ),
        source_row_count=SOURCE_ROW_COUNT,
        decimal_context_authority=DECIMAL_AUTHORITY,
        production_destination=CANONICAL_OUTPUT_PATH,
    )


def _corrupt_authority(field_name, value):
    valid = _release_authority()
    corrupted = object.__new__(type(valid))
    for field in fields(valid):
        object.__setattr__(
            corrupted,
            field.name,
            value if field.name == field_name else getattr(valid, field.name),
        )
    return corrupted


def _invoke(module, tmp_path, **changes):
    values = {
        "invocation_authority_identity": INVOCATION_AUTHORITY_IDENTITY,
        "scientific_replay_commit": SCIENTIFIC_REPLAY_COMMIT,
        "execution_release_commit": EXECUTION_RELEASE_COMMIT,
        "execution_release_authority": _release_authority(),
        "ledgers": {},
        "expected_reconciliation": (),
        "results_root": tmp_path,
        "enforce_production_inventory": False,
    }
    values.update(changes)
    return module.invoke_generation2b_trade_level_sizing_replay_production(
        **values
    )


def _release_result(output_path: Path, *, published: bool = True):
    return release_module.Generation2BTradeLevelSizingReplayExecutionReleaseResult(
        execution_release_authority_identity=(
            EXECUTION_RELEASE_AUTHORITY_IDENTITY
        ),
        replay_result=object(),
        semantic_result_identity="sha256:" + "a" * 64,
        artifact_identity="sha256:" + "b" * 64,
        output_path=output_path,
        published=published,
    )


def test_production_invocation_public_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2BTradeLevelSizingReplayProductionInvocationResult",
    )
    assert hasattr(
        module,
        "invoke_generation2b_trade_level_sizing_replay_production",
    )


def test_frozen_invocation_constants_are_exact() -> None:
    module = _module()

    assert module.GENERATION2B_SIZING_REPLAY_INVOCATION_AUTHORITY_IDENTITY == (
        INVOCATION_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2B_SIZING_REPLAY_SCIENTIFIC_COMMIT == (
        SCIENTIFIC_REPLAY_COMMIT
    )
    assert module.GENERATION2B_SIZING_REPLAY_EXECUTION_RELEASE_COMMIT == (
        EXECUTION_RELEASE_COMMIT
    )
    assert module.GENERATION2B_SIZING_REPLAY_AUTHORITY_IDENTITY == (
        REPLAY_AUTHORITY_IDENTITY
    )
    assert (
        module.GENERATION2B_SIZING_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY
        == EXECUTION_RELEASE_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2B_SIZING_REPLAY_CANONICAL_OUTPUT_PATH == (
        CANONICAL_OUTPUT_PATH
    )
    assert module.GENERATION2B_SIZING_REPLAY_G2B_ARTIFACT_SHA256 == (
        G2B_ARTIFACT_SHA256
    )
    assert module.GENERATION2B_SIZING_REPLAY_TARGET_RISK_FRACTION == TARGET_RISK
    assert module.GENERATION2B_SIZING_REPLAY_SOURCE_ROW_COUNT == SOURCE_ROW_COUNT
    assert module.GENERATION2B_SIZING_REPLAY_STRATEGY_IDS == STRATEGY_IDS


def test_three_code_and_scientific_authorities_remain_distinct() -> None:
    module = _module()

    values = {
        module.GENERATION2B_SIZING_REPLAY_INVOCATION_AUTHORITY_IDENTITY,
        module.GENERATION2B_SIZING_REPLAY_SCIENTIFIC_COMMIT,
        module.GENERATION2B_SIZING_REPLAY_EXECUTION_RELEASE_COMMIT,
    }
    assert len(values) == 3


def test_invocation_result_is_frozen_and_exact() -> None:
    module = _module()
    result = module.Generation2BTradeLevelSizingReplayProductionInvocationResult(
        execution_release_result=_release_result(CANONICAL_OUTPUT_PATH),
        replay_semantic_identity="sha256:" + "a" * 64,
        replay_artifact_identity="sha256:" + "b" * 64,
        output_path=CANONICAL_OUTPUT_PATH,
        published=True,
    )

    assert frozenset(result.__dataclass_fields__) == frozenset(
        {
            "execution_release_result",
            "replay_semantic_identity",
            "replay_artifact_identity",
            "output_path",
            "published",
        }
    )
    with pytest.raises(FrozenInstanceError):
        result.published = False


@pytest.mark.parametrize(
    "changes",
    [
        {"invocation_authority_identity": "sha256:" + "0" * 64},
        {"scientific_replay_commit": "0" * 40},
        {"execution_release_commit": "1" * 40},
    ],
)
def test_wrong_code_authority_fails_before_execution_release(
    changes,
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    called = False

    def forbidden(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("execution release must not be reached")

    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        forbidden,
    )

    with pytest.raises(ValueError):
        _invoke(module, tmp_path, **changes)
    assert called is False


@pytest.mark.parametrize(
    "field_name,value",
    [
        ("replay_authority_identity", "sha256:" + "1" * 64),
        ("execution_release_authority_identity", "sha256:" + "2" * 64),
        ("generation2b_artifact_sha256", "3" * 64),
        ("target_risk_fraction", "0.002"),
        ("strategy_hypothesis_ids", tuple(reversed(STRATEGY_IDS))),
        (
            "ledger_identities",
            (
                (LEDGER_IDENTITIES[0][0], "sha256:" + "4" * 64),
                *LEDGER_IDENTITIES[1:],
            ),
        ),
        ("source_row_count", SOURCE_ROW_COUNT - 1),
        (
            "decimal_context_authority",
            (("precision", 27), *DECIMAL_AUTHORITY[1:]),
        ),
    ],
)
def test_wrong_scientific_authority_fails_before_execution_release(
    field_name,
    value,
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    called = False

    def forbidden(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("execution release must not be reached")

    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        forbidden,
    )

    with pytest.raises(ValueError):
        _invoke(
            module,
            tmp_path,
            execution_release_authority=_corrupt_authority(
                field_name,
                value,
            ),
        )
    assert called is False


def test_success_delegates_once_through_execution_release(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/trade_level_sizing_replay.json"
    )
    calls = []

    def observing_release(*args, **kwargs):
        calls.append((args, kwargs))
        return _release_result(destination)

    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        observing_release,
    )

    result = _invoke(module, tmp_path)

    assert len(calls) == 1
    assert result.execution_release_result is not None
    assert result.output_path == destination
    assert result.replay_semantic_identity == "sha256:" + "a" * 64
    assert result.replay_artifact_identity == "sha256:" + "b" * 64
    assert result.published is True


def test_invocation_has_no_replay_serialization_or_publication_bypass() -> None:
    module = _module()

    assert not hasattr(module, "replay_generation2b_trade_level_sizing")
    assert not hasattr(
        module,
        "serialize_generation2b_trade_level_sizing_replay",
    )
    assert not hasattr(
        module,
        "publish_generation2b_trade_level_sizing_replay",
    )


def test_returned_destination_must_be_canonical(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        lambda *args, **kwargs: _release_result(tmp_path / "alternate.json"),
    )

    with pytest.raises(ValueError):
        _invoke(module, tmp_path)


def test_pre_evaluation_failure_creates_no_destination(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/trade_level_sizing_replay.json"
    )
    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        lambda *args, **kwargs: pytest.fail("release unexpectedly reached"),
    )

    with pytest.raises(ValueError):
        _invoke(
            module,
            tmp_path,
            invocation_authority_identity="sha256:" + "0" * 64,
        )
    assert not destination.exists()


def test_release_failure_creates_no_destination(tmp_path, monkeypatch) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/trade_level_sizing_replay.json"
    )

    def fail_before_publication(*args, **kwargs):
        raise ValueError("pre-publication verification failed")

    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        fail_before_publication,
    )

    with pytest.raises(ValueError):
        _invoke(module, tmp_path)
    assert not destination.exists()


def test_identical_existing_release_is_idempotent(tmp_path, monkeypatch) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/trade_level_sizing_replay.json"
    )
    destination.parent.mkdir(parents=True)
    destination.write_bytes(b"canonical\n")
    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        lambda *args, **kwargs: _release_result(destination, published=False),
    )

    result = _invoke(module, tmp_path)

    assert result.published is False
    assert destination.read_bytes() == b"canonical\n"


def test_collision_is_propagated_without_overwrite(tmp_path, monkeypatch) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/trade_level_sizing_replay.json"
    )
    destination.parent.mkdir(parents=True)
    destination.write_bytes(b"different\n")

    def collision(*args, **kwargs):
        raise FileExistsError("canonical destination collision")

    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        collision,
    )

    with pytest.raises(FileExistsError):
        _invoke(module, tmp_path)
    assert destination.read_bytes() == b"different\n"


def test_success_leaves_no_temporary_files(tmp_path, monkeypatch) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/trade_level_sizing_replay.json"
    )
    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        lambda *args, **kwargs: _release_result(destination),
    )

    _invoke(module, tmp_path)

    assert tuple(tmp_path.rglob("*.tmp")) == ()


def test_historical_g2b_artifact_remains_unchanged(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    before = G2B_ARTIFACT_PATH.read_bytes()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/trade_level_sizing_replay.json"
    )
    monkeypatch.setattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
        lambda *args, **kwargs: _release_result(destination),
    )

    _invoke(module, tmp_path)

    assert G2B_ARTIFACT_PATH.read_bytes() == before


def test_invocation_has_no_generation2c_surface() -> None:
    module = _module()

    assert not any(name.startswith("generation2c") for name in vars(module))
    assert not hasattr(module, "invoke_generation2c_production")


def test_failure_categories_are_frozen_by_contract() -> None:
    module = _module()

    assert module.GENERATION2B_SIZING_REPLAY_INVOCATION_FAILURE_CATEGORIES == (
        "CODE_AUTHORITY_FAILURE",
        "UPSTREAM_AUTHORITY_FAILURE",
        "LEDGER_IDENTITY_FAILURE",
        "ROW_COUNT_FAILURE",
        "DECIMAL_AUTHORITY_FAILURE",
        "INGRESS_FAILURE",
        "SCIENTIFIC_REPLAY_FAILURE",
        "RECONCILIATION_FAILURE",
        "SEMANTIC_IDENTITY_FAILURE",
        "SERIALIZATION_FAILURE",
        "PUBLICATION_FAILURE",
        "COLLISION_FAILURE",
    )


def test_production_artifacts_remain_absent_during_red() -> None:
    assert not CANONICAL_OUTPUT_PATH.exists()
    assert not G2C_OUTPUT_PATH.exists()
