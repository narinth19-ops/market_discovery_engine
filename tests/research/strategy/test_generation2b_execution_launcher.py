from __future__ import annotations

import importlib
from pathlib import Path

import pytest


CORRECTED_MANIFEST_IDENTITY = (
    "sha256:"
    "d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc"
)

G2A_RESULT_IDENTITY = (
    "sha256:"
    "6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9"
)

PHASE2B_BATCH_IDENTITY = (
    "sha256:"
    "c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0"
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
    return importlib.import_module(
        "src.research.strategy.generation2b_execution_launcher"
    )


def test_launcher_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2BExecutionLaunchAuthority",
    )
    assert hasattr(
        module,
        "Generation2BExecutionLaunchResult",
    )
    assert hasattr(
        module,
        "launch_generation2b_corrected_execution",
    )


def test_launcher_freezes_corrected_manifest_identity() -> None:
    module = _module()

    assert (
        module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        == CORRECTED_MANIFEST_IDENTITY
    )


def test_launcher_freezes_g2a_result_identity() -> None:
    module = _module()

    assert (
        module.GENERATION2A_NORMALIZED_RESULT_IDENTITY
        == G2A_RESULT_IDENTITY
    )


def test_launcher_freezes_phase2b_batch_identity() -> None:
    module = _module()

    assert (
        module.CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY
        == PHASE2B_BATCH_IDENTITY
    )


def test_launcher_freezes_complete_family() -> None:
    module = _module()

    assert module.GENERATION2B_STRATEGY_IDS == STRATEGY_IDS


def test_launch_authority_requires_exact_family_order() -> None:
    module = _module()

    identities = tuple(
        (
            strategy_id,
            "sha256:" + format(index + 1, "064x"),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    )

    module.Generation2BExecutionLaunchAuthority(
        execution_manifest_identity=CORRECTED_MANIFEST_IDENTITY,
        generation2a_normalized_result_identity=G2A_RESULT_IDENTITY,
        phase2b_batch_result_identity=PHASE2B_BATCH_IDENTITY,
        ledger_identities=identities,
    )

    with pytest.raises(ValueError):
        module.Generation2BExecutionLaunchAuthority(
            execution_manifest_identity=CORRECTED_MANIFEST_IDENTITY,
            generation2a_normalized_result_identity=G2A_RESULT_IDENTITY,
            phase2b_batch_result_identity=PHASE2B_BATCH_IDENTITY,
            ledger_identities=tuple(reversed(identities)),
        )


def test_launch_authority_rejects_wrong_manifest() -> None:
    module = _module()

    identities = tuple(
        (
            strategy_id,
            "sha256:" + format(index + 1, "064x"),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    )

    with pytest.raises(ValueError):
        module.Generation2BExecutionLaunchAuthority(
            execution_manifest_identity="sha256:" + "f" * 64,
            generation2a_normalized_result_identity=G2A_RESULT_IDENTITY,
            phase2b_batch_result_identity=PHASE2B_BATCH_IDENTITY,
            ledger_identities=identities,
        )


def test_launch_authority_rejects_wrong_g2a_result() -> None:
    module = _module()

    identities = tuple(
        (
            strategy_id,
            "sha256:" + format(index + 1, "064x"),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    )

    with pytest.raises(ValueError):
        module.Generation2BExecutionLaunchAuthority(
            execution_manifest_identity=CORRECTED_MANIFEST_IDENTITY,
            generation2a_normalized_result_identity=(
                "sha256:" + "f" * 64
            ),
            phase2b_batch_result_identity=PHASE2B_BATCH_IDENTITY,
            ledger_identities=identities,
        )


def test_launch_authority_rejects_wrong_phase2b_batch() -> None:
    module = _module()

    identities = tuple(
        (
            strategy_id,
            "sha256:" + format(index + 1, "064x"),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    )

    with pytest.raises(ValueError):
        module.Generation2BExecutionLaunchAuthority(
            execution_manifest_identity=CORRECTED_MANIFEST_IDENTITY,
            generation2a_normalized_result_identity=G2A_RESULT_IDENTITY,
            phase2b_batch_result_identity="sha256:" + "f" * 64,
            ledger_identities=identities,
        )


def test_launcher_does_not_overwrite_existing_result(
    tmp_path: Path,
) -> None:
    module = _module()

    target = tmp_path / "result.json"
    target.write_text("existing")

    with pytest.raises(FileExistsError):
        module._write_new_result_artifact(
            target,
            b'{"result":"new"}\n',
        )

    assert target.read_text() == "existing"


def test_result_writer_creates_exact_bytes(
    tmp_path: Path,
) -> None:
    module = _module()

    target = tmp_path / "result.json"
    payload = b'{"a":1,"b":2}\n'

    module._write_new_result_artifact(
        target,
        payload,
    )

    assert target.read_bytes() == payload


def test_result_writer_leaves_no_temp_file(
    tmp_path: Path,
) -> None:
    module = _module()

    target = tmp_path / "result.json"

    module._write_new_result_artifact(
        target,
        b'{"ok":true}\n',
    )

    assert tuple(tmp_path.iterdir()) == (target,)


def test_launch_result_exposes_result_identity() -> None:
    module = _module()

    assert "execution_result_identity" in {
        field.name
        for field in module.fields(
            module.Generation2BExecutionLaunchResult
        )
    }


def test_launch_result_exposes_result_path() -> None:
    module = _module()

    assert "result_path" in {
        field.name
        for field in module.fields(
            module.Generation2BExecutionLaunchResult
        )
    }
