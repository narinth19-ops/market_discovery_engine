from __future__ import annotations

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
    GENERATION2C_STRATEGY_IDS,
)
from tests.research.strategy.test_generation2c_portfolio_feasibility_runner import (
    _run,
)


def _module():
    from src.research.strategy import (
        generation2c_portfolio_feasibility_publication,
    )

    return generation2c_portfolio_feasibility_publication


def _runner_result():
    from src.research.strategy import (
        generation2c_portfolio_feasibility_runner,
    )

    return _run(generation2c_portfolio_feasibility_runner)


def test_publication_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2CPortfolioFeasibilityPublicationResult",
    )
    assert hasattr(
        module,
        "serialize_generation2c_portfolio_feasibility_publication",
    )
    assert hasattr(
        module,
        "compute_generation2c_portfolio_feasibility_artifact_identity",
    )
    assert hasattr(
        module,
        "publish_generation2c_portfolio_feasibility_result",
    )


def test_publication_result_is_immutable() -> None:
    module = _module()

    result = module.Generation2CPortfolioFeasibilityPublicationResult(
        output_path=Path(
            "results/strategy_research/generation_2c/"
            "portfolio_feasibility_result.json"
        ),
        semantic_result_identity="sha256:" + "a" * 64,
        artifact_identity="sha256:" + "b" * 64,
        published=True,
    )

    with pytest.raises(
        (FrozenInstanceError, AttributeError),
    ):
        result.published = False


def test_serialization_is_deterministic() -> None:
    module = _module()
    runner_result = _runner_result()

    first = (
        module.serialize_generation2c_portfolio_feasibility_publication(
            runner_result
        )
    )
    second = (
        module.serialize_generation2c_portfolio_feasibility_publication(
            runner_result
        )
    )

    assert first == second
    assert first.endswith(b"\n")


def test_serialization_contains_exact_top_level_fields() -> None:
    import json

    module = _module()
    runner_result = _runner_result()

    payload = (
        module.serialize_generation2c_portfolio_feasibility_publication(
            runner_result
        )
    )
    document = json.loads(payload)

    assert set(document) == {
        "publication_version",
        "semantic_result_identity",
        "result",
    }
    assert document["publication_version"] == 1
    assert (
        document["semantic_result_identity"]
        == runner_result.semantic_result_identity
    )


def test_serialization_preserves_frozen_upstream_authority() -> None:
    import json

    module = _module()
    runner_result = _runner_result()

    document = json.loads(
        module.serialize_generation2c_portfolio_feasibility_publication(
            runner_result
        )
    )

    result = document["result"]

    assert (
        result["generation2b_semantic_identity"]
        == GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
    )
    assert (
        result["generation2b_artifact_identity"]
        == GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
    )
    assert result["target_risk_fraction"] == "0.001"
    assert tuple(
        result["strategy_hypothesis_ids"]
    ) == GENERATION2C_STRATEGY_IDS


def test_artifact_identity_binds_exact_serialized_bytes() -> None:
    module = _module()
    runner_result = _runner_result()

    payload = (
        module.serialize_generation2c_portfolio_feasibility_publication(
            runner_result
        )
    )

    identity = (
        module.compute_generation2c_portfolio_feasibility_artifact_identity(
            payload
        )
    )

    assert identity.startswith("sha256:")
    assert len(identity) == 71

    mutated = payload[:-1] + b" \n"

    assert (
        module.compute_generation2c_portfolio_feasibility_artifact_identity(
            mutated
        )
        != identity
    )


def test_publication_rejects_semantic_identity_mismatch_before_write(
    tmp_path: Path,
    monkeypatch,
) -> None:
    module = _module()
    runner_result = _runner_result()

    bad_result = type(runner_result)(
        canonical_result=runner_result.canonical_result,
        semantic_result_identity="sha256:" + "f" * 64,
    )

    def forbidden_write(*args, **kwargs):
        raise AssertionError(
            "filesystem mutation occurred before semantic verification"
        )

    monkeypatch.setattr(Path, "mkdir", forbidden_write)
    monkeypatch.setattr(Path, "write_bytes", forbidden_write)
    monkeypatch.setattr(Path, "write_text", forbidden_write)

    with pytest.raises(ValueError):
        module.publish_generation2c_portfolio_feasibility_result(
            bad_result,
            results_root=tmp_path,
        )


def test_publication_writes_exact_canonical_destination(
    tmp_path: Path,
) -> None:
    module = _module()
    runner_result = _runner_result()

    publication = (
        module.publish_generation2c_portfolio_feasibility_result(
            runner_result,
            results_root=tmp_path,
        )
    )

    expected = (
        tmp_path
        / "strategy_research"
        / "generation_2c"
        / "portfolio_feasibility_result.json"
    )

    assert publication.output_path == expected
    assert expected.is_file()
    assert publication.published is True


def test_publication_is_idempotent(
    tmp_path: Path,
) -> None:
    module = _module()
    runner_result = _runner_result()

    first = (
        module.publish_generation2c_portfolio_feasibility_result(
            runner_result,
            results_root=tmp_path,
        )
    )
    second = (
        module.publish_generation2c_portfolio_feasibility_result(
            runner_result,
            results_root=tmp_path,
        )
    )

    assert first.output_path == second.output_path
    assert (
        first.semantic_result_identity
        == second.semantic_result_identity
    )
    assert first.artifact_identity == second.artifact_identity
    assert first.published is True
    assert second.published is False


def test_publication_rejects_collision_without_overwrite(
    tmp_path: Path,
) -> None:
    module = _module()
    runner_result = _runner_result()

    destination = (
        tmp_path
        / "strategy_research"
        / "generation_2c"
        / "portfolio_feasibility_result.json"
    )
    destination.parent.mkdir(parents=True)
    original = b'{"different":"authority"}\n'
    destination.write_bytes(original)

    with pytest.raises(FileExistsError):
        module.publish_generation2c_portfolio_feasibility_result(
            runner_result,
            results_root=tmp_path,
        )

    assert destination.read_bytes() == original


def test_publication_reports_artifact_identity_of_destination_bytes(
    tmp_path: Path,
) -> None:
    module = _module()
    runner_result = _runner_result()

    publication = (
        module.publish_generation2c_portfolio_feasibility_result(
            runner_result,
            results_root=tmp_path,
        )
    )

    assert (
        module.compute_generation2c_portfolio_feasibility_artifact_identity(
            publication.output_path.read_bytes()
        )
        == publication.artifact_identity
    )


def test_publication_rejects_wrong_runner_type_before_filesystem_mutation(
    tmp_path: Path,
    monkeypatch,
) -> None:
    module = _module()

    mutations = []

    def forbidden_mkdir(*args, **kwargs):
        mutations.append(("mkdir", args, kwargs))
        raise AssertionError(
            "filesystem mutation occurred before runner validation"
        )

    monkeypatch.setattr(
        Path,
        "mkdir",
        forbidden_mkdir,
    )

    with pytest.raises(TypeError):
        module.publish_generation2c_portfolio_feasibility_result(
            object(),
            results_root=tmp_path,
        )

    assert mutations == []


def test_semantic_identity_mismatch_does_not_create_destination_directory(
    tmp_path: Path,
) -> None:
    module = _module()

    runner_result = _runner_result()

    invalid = type(runner_result)(
        canonical_result=runner_result.canonical_result,
        semantic_result_identity="sha256:" + "0" * 64,
    )

    destination_dir = (
        tmp_path
        / "strategy_research"
        / "generation_2c"
    )

    assert not destination_dir.exists()

    with pytest.raises(ValueError):
        module.publish_generation2c_portfolio_feasibility_result(
            invalid,
            results_root=tmp_path,
        )

    assert not destination_dir.exists()


def test_serialization_uses_exact_canonical_json_encoding() -> None:
    import json

    module = _module()
    runner_result = _runner_result()

    payload = (
        module.serialize_generation2c_portfolio_feasibility_publication(
            runner_result
        )
    )

    assert payload.endswith(b"\n")
    assert not payload.endswith(b"\n\n")

    document = json.loads(payload)

    expected = (
        json.dumps(
            document,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        + b"\n"
    )

    assert payload == expected


def test_serialization_contains_no_volatile_top_level_metadata() -> None:
    import json

    module = _module()

    payload = (
        module.serialize_generation2c_portfolio_feasibility_publication(
            _runner_result()
        )
    )

    document = json.loads(payload)

    forbidden = {
        "created_at",
        "creation_timestamp",
        "execution_duration",
        "hostname",
        "username",
        "process_id",
        "pid",
        "temporary_path",
        "working_directory",
        "cwd",
        "random_id",
    }

    assert forbidden.isdisjoint(document)


def test_failed_collision_leaves_existing_destination_bytes_unchanged(
    tmp_path: Path,
) -> None:
    module = _module()

    destination = (
        tmp_path
        / "strategy_research"
        / "generation_2c"
        / "portfolio_feasibility_result.json"
    )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    existing = b"existing-authority\n"
    destination.write_bytes(existing)

    with pytest.raises(FileExistsError):
        module.publish_generation2c_portfolio_feasibility_result(
            _runner_result(),
            results_root=tmp_path,
        )

    assert destination.read_bytes() == existing


def test_successful_publication_leaves_no_temporary_files(
    tmp_path: Path,
) -> None:
    module = _module()

    result = (
        module.publish_generation2c_portfolio_feasibility_result(
            _runner_result(),
            results_root=tmp_path,
        )
    )

    assert result.published is True

    destination_dir = result.output_path.parent

    assert tuple(
        path
        for path in destination_dir.iterdir()
        if path.name.startswith(".portfolio_feasibility_result.")
    ) == ()


def test_idempotent_publication_leaves_no_temporary_files(
    tmp_path: Path,
) -> None:
    module = _module()

    first = (
        module.publish_generation2c_portfolio_feasibility_result(
            _runner_result(),
            results_root=tmp_path,
        )
    )

    second = (
        module.publish_generation2c_portfolio_feasibility_result(
            _runner_result(),
            results_root=tmp_path,
        )
    )

    assert first.published is True
    assert second.published is False
    assert first.output_path == second.output_path
    assert first.artifact_identity == second.artifact_identity

    assert tuple(
        path
        for path in first.output_path.parent.iterdir()
        if path.name.startswith(".portfolio_feasibility_result.")
    ) == ()


def test_publication_layer_does_not_call_scientific_evaluators(
    tmp_path: Path,
    monkeypatch,
) -> None:
    module = _module()

    # The publication boundary consumes an already completed runner result.
    # Build that upstream authority before forbidding evaluator execution.
    runner_result = _runner_result()

    from src.research.strategy import (
        generation2c_portfolio_feasibility_evaluator as evaluator,
    )

    forbidden_names = (
        "aggregate_concurrent_exposure",
        "summarize_generation2c_family_concurrency",
        "summarize_generation2c_yearly_concurrency",
        "summarize_generation2c_strategy_exposure",
        "evaluate_generation2c_pairwise_overlap",
        "compute_generation2c_strategy_tail_concentration",
        "build_generation2c_contiguous_exposure_episodes",
    )

    def forbidden(*args, **kwargs):
        raise AssertionError(
            "publication layer must not perform scientific recomputation"
        )

    for name in forbidden_names:
        monkeypatch.setattr(
            evaluator,
            name,
            forbidden,
        )

    result = (
        module.publish_generation2c_portfolio_feasibility_result(
            runner_result,
            results_root=tmp_path,
        )
    )

    assert result.output_path.exists()


def test_artifact_identity_changes_when_serialized_bytes_change() -> None:
    module = _module()

    payload = (
        module.serialize_generation2c_portfolio_feasibility_publication(
            _runner_result()
        )
    )

    changed = payload[:-1] + b" \n"

    assert (
        module.compute_generation2c_portfolio_feasibility_artifact_identity(
            payload
        )
        !=
        module.compute_generation2c_portfolio_feasibility_artifact_identity(
            changed
        )
    )
