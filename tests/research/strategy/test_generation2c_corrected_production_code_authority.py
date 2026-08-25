from __future__ import annotations

from pathlib import Path
import shutil

import pytest


pytestmark = pytest.mark.skip(
    reason=(
        "superseded by Generation-2C Contract 14 self-reference defect "
        "and Contract 15 external production source authority"
    )
)


AUTHORIZED_SOURCE_SHA256 = {
    Path("src/research/strategy/generation2c_production_invocation.py"): (
        "cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a"
    ),
    Path(
        "src/research/strategy/generation2c_sized_trade_replay_ingress.py"
    ): "85608ba0badb4c6bd68f50e219074b5fa2344ba8b0499eef4445458d6139b7ec",
    Path(
        "src/research/strategy/generation2c_portfolio_feasibility_runner.py"
    ): "1b0eb74a7fc304d75bd9fb3c021803638d918580cf41e188a121945a432d4173",
    Path(
        "src/research/strategy/generation2c_portfolio_feasibility_evaluator.py"
    ): "dd72297e0d58534ad898b688315a22be460cfc42ef454f56afdd647109817197",
    Path(
        "src/research/strategy/generation2c_portfolio_feasibility_result.py"
    ): "a2d7edcfbdd7ad6aa4357cf2257b6b934fa06faaf7cb39af54bfce71de0c05ff",
    Path(
        "src/research/strategy/generation2c_portfolio_feasibility_publication.py"
    ): "0fe119bbb7c8a33e995f63094639943a587db8907e48b519a2ca428c0899dd99",
}

PRODUCTION_OUTPUT = Path(
    "results/strategy_research/generation_2c/portfolio_feasibility_result.json"
)


def _module():
    from src.research.strategy import generation2c_production_invocation

    return generation2c_production_invocation


def _copy_authorized_sources(repository_root: Path) -> None:
    for relative_path in AUTHORIZED_SOURCE_SHA256:
        destination = repository_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(relative_path, destination)


def test_runtime_authority_has_no_literal_head_equality_gate() -> None:
    source = Path(
        "src/research/strategy/generation2c_production_invocation.py"
    ).read_text(encoding="utf-8")

    assert '"rev-parse", "HEAD"' not in source
    assert "GENERATION2C_AUTHORIZED_CODE_COMMIT" not in source


def test_exact_six_source_inventory_and_byte_authority_are_frozen() -> None:
    module = _module()

    assert module.GENERATION2C_AUTHORIZED_SOURCE_SHA256 == (
        AUTHORIZED_SOURCE_SHA256
    )


def test_source_bytes_are_verified_before_ingress_or_runner(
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
    monkeypatch.setattr(
        module,
        "_verify_production_source_authority",
        lambda repository_root: events.append("source-bytes"),
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: events.append("generation2b"),
    )

    def stop_at_ingress():
        events.append("ingress")
        raise RuntimeError("stop before scientific evaluation")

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

    with pytest.raises(RuntimeError, match="stop before scientific evaluation"):
        module.invoke_generation2c_production(
            generation2b_semantic_identity="unused by patched verifier",
            generation2b_artifact_identity="unused by patched verifier",
            target_risk_fraction="unused by patched verifier",
            strategy_hypothesis_ids=(),
        )

    assert events == [
        "requested",
        "repository",
        "source-bytes",
        "generation2b",
        "ingress",
    ]


@pytest.mark.parametrize("relative_path", tuple(AUTHORIZED_SOURCE_SHA256))
def test_any_single_source_byte_mismatch_fails_before_evaluation(
    relative_path: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    _copy_authorized_sources(tmp_path)
    path = tmp_path / relative_path
    path.write_bytes(path.read_bytes() + b"\n# unauthorized byte\n")
    evaluated = False

    def forbidden_runner(*args, **kwargs):
        nonlocal evaluated
        evaluated = True
        raise AssertionError("scientific evaluation must not execute")

    monkeypatch.setattr(
        module,
        "run_generation2c_portfolio_feasibility",
        forbidden_runner,
    )

    with pytest.raises(ValueError, match="source.*SHA-256 mismatch"):
        module._verify_production_source_authority(tmp_path)

    assert evaluated is False


def test_clean_working_tree_protection_remains(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    def fake_git_output(repository_root: Path, *arguments: str) -> str:
        if arguments == ("status", "--porcelain", "--untracked-files=all"):
            return " M src/research/strategy/generation2c_production_invocation.py"
        if arguments == ("branch", "--show-current"):
            return "feature/interaction-discovery"
        if arguments == ("rev-parse", "HEAD"):
            return "f" * 40
        raise AssertionError(arguments)

    monkeypatch.setattr(module, "_git_output", fake_git_output)

    with pytest.raises(ValueError, match="working tree must be clean"):
        module._verify_repository_authority(Path("."))


def test_valid_source_bytes_are_independent_of_later_non_source_commits(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    _copy_authorized_sources(tmp_path)

    def fake_git_output(repository_root: Path, *arguments: str) -> str:
        if arguments == ("status", "--porcelain", "--untracked-files=all"):
            return ""
        if arguments == ("branch", "--show-current"):
            return "feature/interaction-discovery"
        if arguments == ("rev-parse", "HEAD"):
            return "a" * 40
        raise AssertionError(arguments)

    monkeypatch.setattr(module, "_git_output", fake_git_output)

    module._verify_repository_authority(tmp_path)
    module._verify_production_source_authority(tmp_path)


def test_corrected_authority_red_phase_creates_no_production_artifact() -> None:
    assert not PRODUCTION_OUTPUT.exists()
