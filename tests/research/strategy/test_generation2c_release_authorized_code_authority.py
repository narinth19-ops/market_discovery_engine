from __future__ import annotations

from pathlib import Path

import pytest


REPLAY_BOUND_IMPLEMENTATION_COMMIT = (
    "f3644379521680b44f4da55623a7a7b7f74a67ff"
)

RELEASE_AUTHORITY_COMMIT = (
    "c0dbc6dff454f77f792652a603c10d7b05469f22"
)


def _module():
    from src.research.strategy import generation2c_production_invocation

    return generation2c_production_invocation


@pytest.mark.skip(reason="superseded by Contract 15 external production source-byte authority; repository HEAD is provenance only")
def test_release_authorized_code_commit_is_not_legacy_authority() -> None:
    module = _module()

    assert module.GENERATION2C_AUTHORIZED_CODE_COMMIT != (
        "0fd3eb6ccfa90ca98037efac23d66821a61a19f6"
    )


@pytest.mark.skip(reason="superseded by Contract 15 external production source-byte authority; repository HEAD is provenance only")
def test_release_authorized_code_commit_matches_replay_bound_implementation() -> None:
    module = _module()

    assert module.GENERATION2C_AUTHORIZED_CODE_COMMIT == (
        REPLAY_BOUND_IMPLEMENTATION_COMMIT
    )


@pytest.mark.skip(reason="superseded by Contract 15 external production source-byte authority; repository HEAD is provenance only")
def test_repository_authority_accepts_exact_release_bound_code(
    monkeypatch,
) -> None:
    module = _module()

    observed: list[tuple[str, ...]] = []

    def fake_git_output(repository_root: Path, *arguments: str) -> str:
        observed.append(arguments)

        if arguments == ("rev-parse", "HEAD"):
            return REPLAY_BOUND_IMPLEMENTATION_COMMIT

        if arguments == (
            "status",
            "--porcelain",
            "--untracked-files=all",
        ):
            return ""

        raise AssertionError(arguments)

    monkeypatch.setattr(module, "_git_output", fake_git_output)

    module._verify_repository_authority(Path("."))

    assert observed == [
        ("rev-parse", "HEAD"),
        (
            "status",
            "--porcelain",
            "--untracked-files=all",
        ),
    ]


@pytest.mark.skip(reason="superseded by Contract 15 external production source-byte authority; repository HEAD is provenance only")
def test_repository_authority_rejects_release_contract_commit_as_code(
    monkeypatch,
) -> None:
    module = _module()

    def fake_git_output(repository_root: Path, *arguments: str) -> str:
        if arguments == ("rev-parse", "HEAD"):
            return RELEASE_AUTHORITY_COMMIT

        if arguments == (
            "status",
            "--porcelain",
            "--untracked-files=all",
        ):
            return ""

        raise AssertionError(arguments)

    monkeypatch.setattr(module, "_git_output", fake_git_output)

    with pytest.raises(
        ValueError,
        match="authorized code commit mismatch",
    ):
        module._verify_repository_authority(Path("."))


def test_release_authority_change_does_not_execute_or_publish() -> None:
    path = Path(
        "results/strategy_research/generation_2c/"
        "portfolio_feasibility_result.json"
    )

    assert not path.exists()
