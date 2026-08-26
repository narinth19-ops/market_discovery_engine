from __future__ import annotations

from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace

import pytest


BRANCH = "feature/interaction-discovery"
EXTERNAL_SOURCE_AUTHORITY_IDENTITY = (
    "sha256:04193a5e6597ddbf8b40831533686d797"
    "a523774094803697d60a321d613ff4e"
)
G2B_SIZING_REPLAY_AUTHORITY_IDENTITY = (
    "sha256:5295da97f54d18f8d9fdc648d6bfcc57"
    "b6a6ddc0a207781617612b632a685e81"
)
G2B_SEMANTIC_IDENTITY = (
    "sha256:4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)
G2B_ARTIFACT_IDENTITY = (
    "sha256:2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)
G2B_ARTIFACT_SHA256 = G2B_ARTIFACT_IDENTITY.removeprefix("sha256:")
TARGET_RISK = "0.001"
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
DESTINATION = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)


def _module():
    from src.research.strategy import (
        generation2c_production_release_preflight_authority,
    )

    return generation2c_production_release_preflight_authority


def _authority(module):
    return module.Generation2CProductionReleaseAuthority(
        repository_branch=BRANCH,
        external_source_authority_identity=(
            EXTERNAL_SOURCE_AUTHORITY_IDENTITY
        ),
        generation2b_sizing_replay_authority_identity=(
            G2B_SIZING_REPLAY_AUTHORITY_IDENTITY
        ),
        generation2b_semantic_identity=G2B_SEMANTIC_IDENTITY,
        generation2b_artifact_identity=G2B_ARTIFACT_IDENTITY,
        generation2b_artifact_sha256=G2B_ARTIFACT_SHA256,
        target_risk_fraction=TARGET_RISK,
        strategy_hypothesis_ids=STRATEGY_IDS,
        production_destination=DESTINATION,
    )


def test_preflight_public_surface_and_frozen_authority_are_exact() -> None:
    module = _module()

    assert hasattr(module, "Generation2CProductionReleaseAuthority")
    assert hasattr(module, "Generation2CProductionPreflightResult")
    assert hasattr(module, "preflight_generation2c_production_release")
    assert module.GENERATION2C_PRODUCTION_BRANCH == BRANCH
    assert module.GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY == (
        EXTERNAL_SOURCE_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2C_G2B_SIZING_REPLAY_AUTHORITY_IDENTITY == (
        G2B_SIZING_REPLAY_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY == (
        G2B_SEMANTIC_IDENTITY
    )
    assert module.GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY == (
        G2B_ARTIFACT_IDENTITY
    )
    assert module.GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256 == (
        G2B_ARTIFACT_SHA256
    )
    assert module.GENERATION2C_TARGET_RISK_FRACTION == TARGET_RISK
    assert module.GENERATION2C_STRATEGY_IDS == STRATEGY_IDS
    assert module.GENERATION2C_PRODUCTION_OUTPUT_PATH == DESTINATION


def test_release_authority_is_immutable_and_exact() -> None:
    module = _module()
    authority = _authority(module)

    assert tuple(authority.__dataclass_fields__) == (
        "repository_branch",
        "external_source_authority_identity",
        "generation2b_sizing_replay_authority_identity",
        "generation2b_semantic_identity",
        "generation2b_artifact_identity",
        "generation2b_artifact_sha256",
        "target_risk_fraction",
        "strategy_hypothesis_ids",
        "production_destination",
    )
    with pytest.raises(FrozenInstanceError):
        authority.repository_branch = "main"


@pytest.mark.parametrize(
    ("branch", "status", "error"),
    [
        ("main", "", "branch"),
        (BRANCH, " M src/example.py", "clean"),
    ],
)
def test_repository_release_state_requires_exact_branch_and_clean_tree(
    branch: str,
    status: str,
    error: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    observed: list[tuple[str, ...]] = []

    def fake_git_output(repository_root: Path, *arguments: str) -> str:
        observed.append(arguments)
        if arguments == ("branch", "--show-current"):
            return branch
        if arguments == (
            "status",
            "--porcelain",
            "--untracked-files=all",
        ):
            return status
        raise AssertionError(arguments)

    monkeypatch.setattr(module, "_git_output", fake_git_output)

    with pytest.raises(ValueError, match=error):
        module._verify_repository_release_state(Path("."), BRANCH)

    assert ("rev-parse", "HEAD") not in observed


def test_repository_release_state_accepts_exact_branch_and_clean_tree(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    observed: list[tuple[str, ...]] = []

    def fake_git_output(repository_root: Path, *arguments: str) -> str:
        observed.append(arguments)
        if arguments == ("branch", "--show-current"):
            return BRANCH
        if arguments == (
            "status",
            "--porcelain",
            "--untracked-files=all",
        ):
            return ""
        raise AssertionError(arguments)

    monkeypatch.setattr(module, "_git_output", fake_git_output)
    module._verify_repository_release_state(Path("."), BRANCH)

    assert observed == [
        ("branch", "--show-current"),
        ("status", "--porcelain", "--untracked-files=all"),
    ]


def test_preflight_verifies_all_authority_without_evaluation_or_publication(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    events: list[str] = []
    external = SimpleNamespace(
        authority_identity=EXTERNAL_SOURCE_AUTHORITY_IDENTITY
    )

    monkeypatch.setattr(
        module,
        "_verify_repository_release_state",
        lambda repository_root, expected_branch: events.append("repository"),
    )
    monkeypatch.setattr(
        module,
        "load_generation2c_external_production_source_authority",
        lambda: events.append("source-load") or external,
    )
    monkeypatch.setattr(
        module,
        "verify_generation2c_external_production_source_authority",
        lambda *, authority, repository_root: events.append("source-bytes"),
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: events.append("generation2b-artifact") or {},
    )
    monkeypatch.setattr(
        module,
        "run_generation2c_portfolio_feasibility",
        lambda **kwargs: pytest.fail("preflight must not call runner"),
        raising=False,
    )
    monkeypatch.setattr(
        module,
        "publish_generation2c_portfolio_feasibility_result",
        lambda *args, **kwargs: pytest.fail("preflight must not publish"),
        raising=False,
    )

    result = module.preflight_generation2c_production_release(
        authority=_authority(module),
        repository_root=tmp_path,
    )

    assert events == [
        "repository",
        "source-load",
        "source-bytes",
        "generation2b-artifact",
    ]
    assert result.authorized is True
    assert result.production_destination == tmp_path / DESTINATION
    assert not (tmp_path / DESTINATION).exists()


@pytest.mark.parametrize(
    ("field", "wrong"),
    [
        ("repository_branch", "main"),
        ("external_source_authority_identity", "sha256:" + "1" * 64),
        (
            "generation2b_sizing_replay_authority_identity",
            "sha256:" + "2" * 64,
        ),
        ("generation2b_semantic_identity", "sha256:" + "3" * 64),
        ("generation2b_artifact_identity", "sha256:" + "4" * 64),
        ("generation2b_artifact_sha256", "5" * 64),
        ("target_risk_fraction", "0.0010"),
        ("strategy_hypothesis_ids", STRATEGY_IDS[::-1]),
        ("production_destination", Path("alternate.json")),
    ],
)
def test_wrong_release_authority_fails_before_any_preflight_io(
    field: str,
    wrong: object,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    authority = object.__new__(module.Generation2CProductionReleaseAuthority)
    for name in _authority(module).__dataclass_fields__:
        value = getattr(_authority(module), name)
        object.__setattr__(authority, name, wrong if name == field else value)

    monkeypatch.setattr(
        module,
        "_verify_repository_release_state",
        lambda *args, **kwargs: pytest.fail("I/O before authority check"),
    )

    with pytest.raises((TypeError, ValueError)):
        module.preflight_generation2c_production_release(
            authority=authority,
            repository_root=tmp_path,
        )


def test_destination_must_be_absent_after_authority_verification(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()
    destination = tmp_path / DESTINATION
    destination.parent.mkdir(parents=True)
    destination.write_text("existing", encoding="utf-8")

    monkeypatch.setattr(
        module, "_verify_repository_release_state", lambda *args: None
    )
    external = SimpleNamespace(
        authority_identity=EXTERNAL_SOURCE_AUTHORITY_IDENTITY
    )
    monkeypatch.setattr(
        module,
        "load_generation2c_external_production_source_authority",
        lambda: external,
    )
    monkeypatch.setattr(
        module,
        "verify_generation2c_external_production_source_authority",
        lambda **kwargs: None,
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: {},
    )

    with pytest.raises(ValueError, match="destination.*exist"):
        module.preflight_generation2c_production_release(
            authority=_authority(module),
            repository_root=tmp_path,
        )
    assert destination.read_text(encoding="utf-8") == "existing"


def test_preflight_source_has_no_literal_head_scientific_authority() -> None:
    source = Path(
        "src/research/strategy/"
        "generation2c_production_release_preflight_authority.py"
    ).read_text(encoding="utf-8")

    assert '"rev-parse", "HEAD"' not in source
    assert "AUTHORIZED_CODE_COMMIT" not in source
    assert "779abcbd95ee8b6b7628615826ce4d92cf523ea0" not in source


def test_red_contract_keeps_production_artifact_absent() -> None:
    assert not DESTINATION.exists()
