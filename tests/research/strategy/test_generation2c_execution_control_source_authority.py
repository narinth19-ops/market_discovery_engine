from __future__ import annotations

import importlib
import json
from hashlib import sha256
from pathlib import Path

import pytest


MODULE_NAME = (
    "src.research.strategy."
    "generation2c_execution_control_source_authority"
)

MANIFEST_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "17-execution-control-source-authority-manifest.json"
)

EXPECTED_NAMESPACE = (
    "MDE_GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_V1"
)

EXPECTED_SOURCES = (
    (
        "src/research/strategy/"
        "generation2c_production_release_preflight_authority.py",
        "0458dbc5cdbc26358784fd4c90a263c75"
        "ea9b9971ef53d299676f497214837b9",
    ),
    (
        "src/research/strategy/"
        "generation2c_one_time_production_execution_authorization.py",
        "d015d1d3087661216ea44a94c0cd4e0c"
        "9fc7b123415d9ce433784b05c7dcfae0",
    ),
    (
        "src/research/strategy/"
        "generation2c_authorized_execution_adapter.py",
        "b19ddc43676b0244a51994037f20f538"
        "e8f3af30707b2adc071f19966382c2fc",
    ),
)


def _module():
    return importlib.import_module(MODULE_NAME)


def test_public_surface_is_exact() -> None:
    module = _module()

    assert (
        module.GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_NAMESPACE
        == EXPECTED_NAMESPACE
    )
    assert (
        module.GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_PATH
        == MANIFEST_PATH
    )
    assert hasattr(
        module,
        "Generation2CExecutionControlSourceAuthority",
    )
    assert hasattr(
        module,
        "load_generation2c_execution_control_source_authority",
    )
    assert hasattr(
        module,
        "verify_generation2c_execution_control_source_authority",
    )


def test_manifest_exists_and_has_exact_top_level_contract() -> None:
    document = json.loads(MANIFEST_PATH.read_text())

    assert tuple(sorted(document)) == (
        "authority_identity",
        "authority_namespace",
        "authorized_source_count",
        "authorized_sources",
        "contract_version",
    )

    assert document["contract_version"] == 1
    assert document["authority_namespace"] == EXPECTED_NAMESPACE
    assert document["authorized_source_count"] == 3


def test_manifest_freezes_exact_three_sources_in_exact_order() -> None:
    document = json.loads(MANIFEST_PATH.read_text())

    observed = tuple(
        (row["path"], row["sha256"])
        for row in document["authorized_sources"]
    )

    assert observed == EXPECTED_SOURCES


def test_manifest_source_rows_are_exact_schema() -> None:
    document = json.loads(MANIFEST_PATH.read_text())

    for row in document["authorized_sources"]:
        assert tuple(row) == ("path", "sha256")
        assert len(row["sha256"]) == 64
        assert row["sha256"] == row["sha256"].lower()
        int(row["sha256"], 16)


def test_manifest_identity_is_canonical_and_recomputable() -> None:
    document = json.loads(MANIFEST_PATH.read_text())

    preimage = {
        "authority_namespace": document["authority_namespace"],
        "authorized_source_count": document["authorized_source_count"],
        "authorized_sources": document["authorized_sources"],
        "contract_version": document["contract_version"],
    }

    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    expected = "sha256:" + sha256(canonical).hexdigest()

    assert document["authority_identity"] == expected


def test_loader_returns_exact_frozen_authority() -> None:
    module = _module()

    authority = (
        module.load_generation2c_execution_control_source_authority()
    )

    assert authority.contract_version == 1
    assert authority.authority_namespace == EXPECTED_NAMESPACE
    assert authority.authorized_source_count == 3

    observed = tuple(
        (row["path"], row["sha256"])
        for row in authority.authorized_sources
    )

    assert observed == EXPECTED_SOURCES
    assert authority.authority_identity.startswith("sha256:")


def test_verifier_accepts_exact_repository_bytes() -> None:
    module = _module()

    repository_root = Path(__file__).resolve().parents[3]

    authority = (
        module.load_generation2c_execution_control_source_authority()
    )

    module.verify_generation2c_execution_control_source_authority(
        authority=authority,
        repository_root=repository_root,
    )


def test_verifier_rejects_any_control_source_byte_change(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    module = _module()

    authority = (
        module.load_generation2c_execution_control_source_authority()
    )

    for path, digest in EXPECTED_SOURCES:
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"tampered")

    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        module.verify_generation2c_execution_control_source_authority(
            authority=authority,
            repository_root=tmp_path,
        )


def test_authority_is_distinct_from_contract15_six_source_authority() -> None:
    module = _module()

    source = Path(module.__file__).read_text()

    assert (
        "generation2c_external_production_source_authority"
        not in source
    )

    contract15 = Path(
        "docs/strategy-research/generation-2c/"
        "16-production-source-authority-manifest.json"
    )

    assert contract15.exists()
    assert contract15 != MANIFEST_PATH


def test_execution_control_authority_has_no_git_head_binding() -> None:
    module = _module()

    source = Path(module.__file__).read_text()

    forbidden = (
        "rev-parse HEAD",
        "git rev-parse",
        "authorized_code_commit",
        "scientific_code_commit",
    )

    for token in forbidden:
        assert token not in source


def test_red_contract_keeps_real_execution_state_absent() -> None:
    repository_root = Path(__file__).resolve().parents[3]

    assert not (
        repository_root
        / "results/strategy_research/generation_2c/"
        "portfolio_feasibility_result.json"
    ).exists()

    assert not (
        repository_root
        / "results/strategy_research/generation_2c/"
        "portfolio_feasibility_execution_claim.json"
    ).exists()
