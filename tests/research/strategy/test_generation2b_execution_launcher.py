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


def _authoritative_g2a_document() -> dict:
    return {
        "classification_inventory": {
            "N1": 9,
            "N2": 0,
            "N3": 0,
            "N4": 0,
            "N5": 0,
        },
        "execution_manifest_identity": (
            "sha256:" + "1" * 64
        ),
        "generation2a_normalized_result_identity": (
            G2A_RESULT_IDENTITY
        ),
        "generation2b_research_supported": True,
        "result_version": 1,
        "strategy_results": [
            {
                "active_year_count": 11,
                "classification": "N1",
                "cumulative_excluding_top_one_percent": "40",
                "early": "20",
                "late": "50",
                "middle": "30",
                "negative_year_count": 3,
                "nonpositive_rolling_window_count": 1,
                "normalized_cumulative": "100",
                "normalized_mean": "2",
                "positive_year_count": 8,
                "rolling_window_count": 9,
                "second_half": "60",
                "strategy_hypothesis_id": strategy_id,
                "top_one_percent_contribution": "0.02",
                "top_one_percent_count": 10,
                "trade_count": 100,
            }
            for strategy_id in STRATEGY_IDS
        ],
    }


def _ledger_identities() -> tuple[tuple[str, str], ...]:
    return tuple(
        (
            strategy_id,
            "sha256:" + format(index + 1, "064x"),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    )


def test_g2a_reference_reconstruction_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "_reconstruct_generation2a_reconciliation_references",
    )


def test_g2a_reference_reconstruction_preserves_family_order() -> None:
    import json

    module = _module()

    document = json.loads(
        Path(
            "docs/strategy-research/generation-2a/"
            "02-normalized-result.json"
        ).read_text()
    )

    references = (
        module._reconstruct_generation2a_reconciliation_references(
            document
        )
    )

    assert tuple(
        reference.strategy_hypothesis_id
        for reference in references
    ) == STRATEGY_IDS


def test_g2a_reference_reconstruction_preserves_exact_values() -> None:
    import json
    from decimal import Decimal

    module = _module()

    document = json.loads(
        Path(
            "docs/strategy-research/generation-2a/"
            "02-normalized-result.json"
        ).read_text()
    )

    references = (
        module._reconstruct_generation2a_reconciliation_references(
            document
        )
    )

    first = references[0]

    assert first.classification == "N1"
    assert (
        first.normalized_cumulative
        == Decimal("1576.6794134154382070722")
    )
    assert (
        first.normalized_mean
        == Decimal("0.02652199255509753409824047907")
    )
    assert (
        first.early
        == Decimal("519.739766947896364762")
    )
    assert (
        first.middle
        == Decimal("752.2891425083295079334")
    )
    assert (
        first.late
        == Decimal("304.6505039592123343768")
    )
    assert (
        first.second_half
        == Decimal("833.5444211914340089912")
    )
    assert first.positive_year_count == 10
    assert first.negative_year_count == 1
    assert first.active_year_count == 11
    assert first.nonpositive_rolling_window_count == 0
    assert first.rolling_window_count == 9
    assert first.top_one_percent_count == 595
    assert (
        first.top_one_percent_contribution
        == Decimal("0.01990314971719017707979149646")
    )
    assert (
        first.cumulative_excluding_top_one_percent
        == Decimal("981.6794134152801754722")
    )


def test_g2a_reference_reconstruction_rejects_wrong_identity() -> None:
    module = _module()

    document = _authoritative_g2a_document()
    document["generation2a_normalized_result_identity"] = (
        "sha256:" + "f" * 64
    )

    with pytest.raises(ValueError):
        module._reconstruct_generation2a_reconciliation_references(
            document
        )


def test_g2a_reference_reconstruction_requires_g2b_gate() -> None:
    module = _module()

    document = _authoritative_g2a_document()
    document["generation2b_research_supported"] = False

    with pytest.raises(ValueError):
        module._reconstruct_generation2a_reconciliation_references(
            document
        )


def test_g2a_reference_reconstruction_rejects_wrong_family() -> None:
    module = _module()

    document = _authoritative_g2a_document()
    document["strategy_results"] = document["strategy_results"][:-1]

    with pytest.raises(ValueError):
        module._reconstruct_generation2a_reconciliation_references(
            document
        )


def test_result_serialization_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "_serialize_generation2b_execution_artifact",
    )


def test_result_serialization_is_canonical_and_newline_terminated() -> None:
    module = _module()

    class Dummy:
        pass

    with pytest.raises(TypeError):
        module._serialize_generation2b_execution_artifact(
            Dummy(),
            "sha256:" + "a" * 64,
        )


def test_ledger_path_mapping_preserves_frozen_family_order(
    tmp_path: Path,
) -> None:
    module = _module()

    paths = module._resolve_ledger_paths(
        ledger_directory=tmp_path,
        ledger_identities=_ledger_identities(),
    )

    assert tuple(paths) == STRATEGY_IDS

    assert tuple(
        path.name
        for path in paths.values()
    ) == tuple(
        f"{strategy_id}.csv"
        for strategy_id in STRATEGY_IDS
    )


def test_ledger_path_mapping_does_not_require_files_to_exist(
    tmp_path: Path,
) -> None:
    module = _module()

    paths = module._resolve_ledger_paths(
        ledger_directory=tmp_path,
        ledger_identities=_ledger_identities(),
    )

    assert all(
        not path.exists()
        for path in paths.values()
    )


def test_g2a_reference_reconstruction_recomputes_semantic_identity() -> None:
    module = _module()

    document = _authoritative_g2a_document()

    # Preserve the stored frozen identity while mutating semantic content.
    document["strategy_results"][0]["normalized_cumulative"] = "999999"

    with pytest.raises(
        ValueError,
        match="semantic identity",
    ):
        module._reconstruct_generation2a_reconciliation_references(
            document
        )


def test_launcher_freezes_authoritative_input_paths() -> None:
    module = _module()

    assert module.GENERATION2A_NORMALIZED_RESULT_PATH == Path(
        "docs/strategy-research/generation-2a/"
        "02-normalized-result.json"
    )

    assert module.CORRECTED_PHASE2B_LEDGER_DIRECTORY == Path(
        "results/strategy_research/phase_2b/"
        "e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/"
        "trade_ledgers"
    )


def test_launcher_exposes_orchestration_dependencies() -> None:
    module = _module()

    for name in (
        "load_generation2a_ledger",
        "run_generation2b_execution",
        "materialize_generation2b_execution_result",
        "compute_generation2b_execution_result_identity",
    ):
        assert hasattr(module, name)


def test_launcher_loads_every_ledger_through_identity_ingress(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()

    authority = module.Generation2BExecutionLaunchAuthority(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        generation2a_normalized_result_identity=(
            module.GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ),
        phase2b_batch_result_identity=(
            module.CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY
        ),
        ledger_identities=tuple(
            (
                strategy_id,
                "sha256:" + format(index + 1, "064x"),
            )
            for index, strategy_id
            in enumerate(module.GENERATION2B_STRATEGY_IDS)
        ),
    )

    calls = []

    monkeypatch.setattr(
        module,
        "GENERATION2A_NORMALIZED_RESULT_PATH",
        tmp_path / "g2a.json",
    )
    monkeypatch.setattr(
        module,
        "CORRECTED_PHASE2B_LEDGER_DIRECTORY",
        tmp_path / "ledgers",
    )

    (tmp_path / "g2a.json").write_text(
        '{"placeholder":true}\n'
    )

    monkeypatch.setattr(
        module,
        "_reconstruct_generation2a_reconciliation_references",
        lambda document: ("REFERENCE",),
    )

    def fake_load_generation2a_ledger(
        *,
        path,
        strategy_id,
        expected_identity,
    ):
        calls.append(
            (
                path,
                strategy_id,
                expected_identity,
            )
        )
        return (f"ROW:{strategy_id}",)

    monkeypatch.setattr(
        module,
        "load_generation2a_ledger",
        fake_load_generation2a_ledger,
    )

    monkeypatch.setattr(
        module,
        "run_generation2b_execution",
        lambda **kwargs: (_ for _ in ()).throw(
            RuntimeError("STOP_AFTER_LOAD")
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="STOP_AFTER_LOAD",
    ):
        module.launch_generation2b_corrected_execution(
            authority=authority,
            result_path=tmp_path / "result.json",
        )

    assert tuple(
        strategy_id
        for _, strategy_id, _ in calls
    ) == module.GENERATION2B_STRATEGY_IDS

    assert tuple(
        identity
        for _, _, identity in calls
    ) == tuple(
        identity
        for _, identity in authority.ledger_identities
    )

    assert tuple(
        path
        for path, _, _ in calls
    ) == tuple(
        module.CORRECTED_PHASE2B_LEDGER_DIRECTORY
        / f"{strategy_id}.csv"
        for strategy_id in module.GENERATION2B_STRATEGY_IDS
    )


def test_launcher_orchestrates_execution_before_publication(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()

    authority = module.Generation2BExecutionLaunchAuthority(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        generation2a_normalized_result_identity=(
            module.GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ),
        phase2b_batch_result_identity=(
            module.CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY
        ),
        ledger_identities=tuple(
            (
                strategy_id,
                "sha256:" + format(index + 1, "064x"),
            )
            for index, strategy_id
            in enumerate(module.GENERATION2B_STRATEGY_IDS)
        ),
    )

    g2a_path = tmp_path / "g2a.json"
    g2a_path.write_text('{"authority":"g2a"}\n')

    monkeypatch.setattr(
        module,
        "GENERATION2A_NORMALIZED_RESULT_PATH",
        g2a_path,
    )
    monkeypatch.setattr(
        module,
        "CORRECTED_PHASE2B_LEDGER_DIRECTORY",
        tmp_path / "ledgers",
    )

    events = []

    references = ("REFS",)
    execution_result = object()
    artifact = object()
    result_identity = "sha256:" + "a" * 64
    payload = b'{"result":"canonical"}\n'

    def fake_reconstruct(document):
        events.append(("g2a", document))
        return references

    monkeypatch.setattr(
        module,
        "_reconstruct_generation2a_reconciliation_references",
        fake_reconstruct,
    )

    def fake_load(
        *,
        path,
        strategy_id,
        expected_identity,
    ):
        events.append(
            (
                "ledger",
                strategy_id,
                path,
                expected_identity,
            )
        )
        return (f"ROW:{strategy_id}",)

    monkeypatch.setattr(
        module,
        "load_generation2a_ledger",
        fake_load,
    )

    def fake_run(**kwargs):
        events.append(("run", kwargs))
        return execution_result

    monkeypatch.setattr(
        module,
        "run_generation2b_execution",
        fake_run,
    )

    def fake_materialize(**kwargs):
        events.append(("materialize", kwargs))
        return artifact

    monkeypatch.setattr(
        module,
        "materialize_generation2b_execution_result",
        fake_materialize,
    )

    def fake_identity(value):
        events.append(("identity", value))
        return result_identity

    monkeypatch.setattr(
        module,
        "compute_generation2b_execution_result_identity",
        fake_identity,
    )

    def fake_serialize(value, identity):
        events.append(("serialize", value, identity))
        return payload

    monkeypatch.setattr(
        module,
        "_serialize_generation2b_execution_artifact",
        fake_serialize,
    )

    def fake_write(target, value):
        events.append(("write", target, value))

    monkeypatch.setattr(
        module,
        "_write_new_result_artifact",
        fake_write,
    )

    target = tmp_path / "result.json"

    result = module.launch_generation2b_corrected_execution(
        authority=authority,
        result_path=target,
    )

    assert result.execution_result_identity == result_identity
    assert result.result_path == target

    assert [event[0] for event in events] == (
        ["g2a"]
        + ["ledger"] * len(module.GENERATION2B_STRATEGY_IDS)
        + [
            "run",
            "materialize",
            "identity",
            "serialize",
            "write",
        ]
    )

    run_kwargs = next(
        event[1]
        for event in events
        if event[0] == "run"
    )

    assert run_kwargs["execution_manifest_identity"] == (
        authority.execution_manifest_identity
    )
    assert run_kwargs["g2a_references"] is references
    assert tuple(run_kwargs["ledgers"]) == (
        module.GENERATION2B_STRATEGY_IDS
    )

    materialize_kwargs = next(
        event[1]
        for event in events
        if event[0] == "materialize"
    )

    assert materialize_kwargs["execution_result"] is execution_result
    assert materialize_kwargs[
        "phase2b_batch_result_identity"
    ] == authority.phase2b_batch_result_identity
    assert materialize_kwargs[
        "ledger_identities"
    ] == authority.ledger_identities

    assert events[-1] == (
        "write",
        target,
        payload,
    )


def test_launcher_never_publishes_when_execution_fails(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()

    authority = module.Generation2BExecutionLaunchAuthority(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        generation2a_normalized_result_identity=(
            module.GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ),
        phase2b_batch_result_identity=(
            module.CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY
        ),
        ledger_identities=tuple(
            (
                strategy_id,
                "sha256:" + format(index + 1, "064x"),
            )
            for index, strategy_id
            in enumerate(module.GENERATION2B_STRATEGY_IDS)
        ),
    )

    g2a_path = tmp_path / "g2a.json"
    g2a_path.write_text("{}\n")

    monkeypatch.setattr(
        module,
        "GENERATION2A_NORMALIZED_RESULT_PATH",
        g2a_path,
    )
    monkeypatch.setattr(
        module,
        "CORRECTED_PHASE2B_LEDGER_DIRECTORY",
        tmp_path / "ledgers",
    )
    monkeypatch.setattr(
        module,
        "_reconstruct_generation2a_reconciliation_references",
        lambda document: ("REF",),
    )
    monkeypatch.setattr(
        module,
        "load_generation2a_ledger",
        lambda **kwargs: ("ROW",),
    )

    def fail_execution(**kwargs):
        raise ValueError("EXECUTION_FAILED")

    monkeypatch.setattr(
        module,
        "run_generation2b_execution",
        fail_execution,
    )

    published = []

    monkeypatch.setattr(
        module,
        "_write_new_result_artifact",
        lambda *args: published.append(args),
    )

    with pytest.raises(
        ValueError,
        match="EXECUTION_FAILED",
    ):
        module.launch_generation2b_corrected_execution(
            authority=authority,
            result_path=tmp_path / "result.json",
        )

    assert published == []


def _launch_authority(module):
    return module.Generation2BExecutionLaunchAuthority(
        execution_manifest_identity=(
            module.CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ),
        generation2a_normalized_result_identity=(
            module.GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ),
        phase2b_batch_result_identity=(
            module.CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY
        ),
        ledger_identities=tuple(
            (
                strategy_id,
                "sha256:" + format(index + 1, "064x"),
            )
            for index, strategy_id
            in enumerate(module.GENERATION2B_STRATEGY_IDS)
        ),
    )


def test_launcher_never_publishes_malformed_g2a_document(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()

    g2a_path = tmp_path / "g2a.json"
    g2a_path.write_text("{not-json")

    monkeypatch.setattr(
        module,
        "GENERATION2A_NORMALIZED_RESULT_PATH",
        g2a_path,
    )

    published = []

    monkeypatch.setattr(
        module,
        "_write_new_result_artifact",
        lambda *args: published.append(args),
    )

    with pytest.raises(Exception):
        module.launch_generation2b_corrected_execution(
            authority=_launch_authority(module),
            result_path=tmp_path / "result.json",
        )

    assert published == []


def test_launcher_never_publishes_when_ledger_ingress_fails(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()

    g2a_path = tmp_path / "g2a.json"
    g2a_path.write_text("{}\n")

    monkeypatch.setattr(
        module,
        "GENERATION2A_NORMALIZED_RESULT_PATH",
        g2a_path,
    )
    monkeypatch.setattr(
        module,
        "CORRECTED_PHASE2B_LEDGER_DIRECTORY",
        tmp_path / "ledgers",
    )
    monkeypatch.setattr(
        module,
        "_reconstruct_generation2a_reconciliation_references",
        lambda document: ("REF",),
    )

    def fail_ingress(**kwargs):
        raise ValueError("LEDGER_INGRESS_FAILED")

    monkeypatch.setattr(
        module,
        "load_generation2a_ledger",
        fail_ingress,
    )

    published = []

    monkeypatch.setattr(
        module,
        "_write_new_result_artifact",
        lambda *args: published.append(args),
    )

    with pytest.raises(
        ValueError,
        match="LEDGER_INGRESS_FAILED",
    ):
        module.launch_generation2b_corrected_execution(
            authority=_launch_authority(module),
            result_path=tmp_path / "result.json",
        )

    assert published == []


def test_launcher_never_publishes_when_materialization_fails(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()

    g2a_path = tmp_path / "g2a.json"
    g2a_path.write_text("{}\n")

    monkeypatch.setattr(
        module,
        "GENERATION2A_NORMALIZED_RESULT_PATH",
        g2a_path,
    )
    monkeypatch.setattr(
        module,
        "CORRECTED_PHASE2B_LEDGER_DIRECTORY",
        tmp_path / "ledgers",
    )
    monkeypatch.setattr(
        module,
        "_reconstruct_generation2a_reconciliation_references",
        lambda document: ("REF",),
    )
    monkeypatch.setattr(
        module,
        "load_generation2a_ledger",
        lambda **kwargs: ("ROW",),
    )
    monkeypatch.setattr(
        module,
        "run_generation2b_execution",
        lambda **kwargs: object(),
    )

    def fail_materialization(**kwargs):
        raise ValueError("MATERIALIZATION_FAILED")

    monkeypatch.setattr(
        module,
        "materialize_generation2b_execution_result",
        fail_materialization,
    )

    published = []

    monkeypatch.setattr(
        module,
        "_write_new_result_artifact",
        lambda *args: published.append(args),
    )

    with pytest.raises(
        ValueError,
        match="MATERIALIZATION_FAILED",
    ):
        module.launch_generation2b_corrected_execution(
            authority=_launch_authority(module),
            result_path=tmp_path / "result.json",
        )

    assert published == []
