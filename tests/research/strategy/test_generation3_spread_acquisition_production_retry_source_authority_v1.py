from __future__ import annotations

import importlib
import json
from hashlib import sha256
from pathlib import Path

import pytest


MODULE_NAME = (
    "src.research.strategy."
    "generation3_spread_acquisition_production_retry_"
    "source_authority_v1"
)

AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "159-generation-3-spread-acquisition-production-"
    "retry-source-authority-v1.json"
)

EXPECTED_NAMESPACE = (
    "MDE_GENERATION3_SPREAD_ACQUISITION_"
    "PRODUCTION_RETRY_SOURCE_AUTHORITY_V1"
)

EXPECTED_SOURCES = (
    (
        "src/research/strategy/"
        "generation3_spread_acquisition_"
        "controlled_retry_execution_v1.py",
        "1d6aaa883c2c8e9fb8d0d86a5ec2f5d"
        "c6cdada908fe871de0e610cb938ccc06d",
    ),
    (
        "src/research/strategy/"
        "generation3_spread_acquisition_"
        "production_retry_invocation_v1.py",
        "69162cfd6be6d71cb523695c110568aa"
        "db352e8186776b02bc123c017d836a2b",
    ),
    (
        "src/research/strategy/"
        "generation3_spread_acquisition_"
        "production_retry_pre_execution_gate_v1.py",
        "e362b710cd3211dbee56ad151d713963"
        "63767af2d2918446de51cda5ef032db3",
    ),
)

EXPECTED_M154_AUTHORITY_IDENTITY = (
    "sha256:"
    "5ae6ec9a2a05b7dfdd2554fbd6b22a8399591bcd455c65d445fc7402ca8e5149"
)

EXPECTED_M152_MANIFEST_SHA256 = (
    "5d6ff98492e69deed1e265331bf4c2b16501707ff85842c095e8133b0c975cc7"
)

EXPECTED_RETRY_CELL_COUNT = 8907

EXPECTED_RETRY_MANIFEST_PATH = (
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

EXPECTED_RETRY_RESULT_PATH = (
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-"
    "controlled-retry-execution-v1.json"
)


def _module():
    return importlib.import_module(MODULE_NAME)


def _canonical_identity(document: dict) -> str:
    preimage = {
        key: document[key]
        for key in (
            "contract_version",
            "authority_namespace",
            "authorized_source_count",
            "authorized_sources",
            "m154_authority_identity",
            "m152_manifest_sha256",
            "authorized_retry_cell_count",
            "authorized_cell_scope",
            "retry_manifest_path",
            "retry_result_path",
            "network_retry_authorized",
            "representativeness_assessment_authorized",
            "spread_distribution_computation_authorized",
            "economic_evaluation_authorized",
        )
    }

    encoded = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + sha256(encoded).hexdigest()


def test_m159_public_surface_is_explicit() -> None:
    m = _module()

    assert hasattr(
        m,
        "Generation3ProductionRetrySourceAuthority",
    )
    assert hasattr(
        m,
        "load_generation3_production_retry_source_authority_v1",
    )
    assert hasattr(
        m,
        "verify_generation3_production_retry_source_authority_v1",
    )


def test_m159_authority_path_and_namespace_are_exact() -> None:
    m = _module()

    assert (
        m.GENERATION3_PRODUCTION_RETRY_SOURCE_AUTHORITY_PATH
        == AUTHORITY_PATH
    )
    assert (
        m.GENERATION3_PRODUCTION_RETRY_SOURCE_AUTHORITY_NAMESPACE
        == EXPECTED_NAMESPACE
    )


def test_m159_manifest_has_exact_closed_schema() -> None:
    document = json.loads(
        AUTHORITY_PATH.read_text(encoding="utf-8")
    )

    assert tuple(document) == (
        "contract_version",
        "authority_namespace",
        "authorized_source_count",
        "authorized_sources",
        "m154_authority_identity",
        "m152_manifest_sha256",
        "authorized_retry_cell_count",
        "authorized_cell_scope",
        "retry_manifest_path",
        "retry_result_path",
        "network_retry_authorized",
        "representativeness_assessment_authorized",
        "spread_distribution_computation_authorized",
        "economic_evaluation_authorized",
        "authority_identity",
    )


def test_m159_manifest_freezes_exact_m156_m158_source_bytes() -> None:
    document = json.loads(
        AUTHORITY_PATH.read_text(encoding="utf-8")
    )

    assert document["contract_version"] == 1
    assert document["authority_namespace"] == EXPECTED_NAMESPACE
    assert document["authorized_source_count"] == 3

    observed = tuple(
        (row["path"], row["sha256"])
        for row in document["authorized_sources"]
    )

    assert observed == EXPECTED_SOURCES


def test_m159_manifest_freezes_scientific_retry_scope() -> None:
    document = json.loads(
        AUTHORITY_PATH.read_text(encoding="utf-8")
    )

    assert (
        document["m154_authority_identity"]
        == EXPECTED_M154_AUTHORITY_IDENTITY
    )
    assert (
        document["m152_manifest_sha256"]
        == EXPECTED_M152_MANIFEST_SHA256
    )
    assert (
        document["authorized_retry_cell_count"]
        == EXPECTED_RETRY_CELL_COUNT
    )
    assert (
        document["authorized_cell_scope"]
        == "EXACT_RETRY_UNIVERSE_ONLY"
    )


def test_m159_manifest_freezes_canonical_destinations() -> None:
    document = json.loads(
        AUTHORITY_PATH.read_text(encoding="utf-8")
    )

    assert (
        document["retry_manifest_path"]
        == EXPECTED_RETRY_MANIFEST_PATH
    )
    assert (
        document["retry_result_path"]
        == EXPECTED_RETRY_RESULT_PATH
    )


def test_m159_authorizes_only_network_retry_not_inference() -> None:
    document = json.loads(
        AUTHORITY_PATH.read_text(encoding="utf-8")
    )

    assert document["network_retry_authorized"] is True
    assert (
        document["representativeness_assessment_authorized"]
        is False
    )
    assert (
        document["spread_distribution_computation_authorized"]
        is False
    )
    assert document["economic_evaluation_authorized"] is False


def test_m159_authority_identity_is_canonical() -> None:
    document = json.loads(
        AUTHORITY_PATH.read_text(encoding="utf-8")
    )

    assert document["authority_identity"] == _canonical_identity(
        document
    )


def test_m159_loader_returns_exact_immutable_authority() -> None:
    m = _module()

    authority = (
        m.load_generation3_production_retry_source_authority_v1()
    )

    assert type(authority) is (
        m.Generation3ProductionRetrySourceAuthority
    )
    assert authority.authorized_source_count == 3
    assert isinstance(authority.authorized_sources, tuple)

    observed = tuple(
        (row["path"], row["sha256"])
        for row in authority.authorized_sources
    )

    assert observed == EXPECTED_SOURCES


def test_m159_verifier_accepts_exact_frozen_source_bytes(
    tmp_path: Path,
) -> None:
    m = _module()

    for path, _digest in EXPECTED_SOURCES:
        source = Path(path)
        target = tmp_path / source
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())

    authority = (
        m.load_generation3_production_retry_source_authority_v1()
    )

    m.verify_generation3_production_retry_source_authority_v1(
        authority=authority,
        repository_root=tmp_path,
    )


@pytest.mark.parametrize(
    "relative_path",
    tuple(path for path, _digest in EXPECTED_SOURCES),
)
def test_m159_verifier_rejects_any_single_source_byte_change(
    relative_path: str,
    tmp_path: Path,
) -> None:
    m = _module()

    for path, _digest in EXPECTED_SOURCES:
        source = Path(path)
        target = tmp_path / source
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())

    changed = tmp_path / relative_path
    changed.write_bytes(
        changed.read_bytes()
        + b"\n# unauthorized mutation\n"
    )

    authority = (
        m.load_generation3_production_retry_source_authority_v1()
    )

    with pytest.raises(
        ValueError,
        match="SHA-256 mismatch",
    ):
        m.verify_generation3_production_retry_source_authority_v1(
            authority=authority,
            repository_root=tmp_path,
        )


def test_m159_source_authority_has_no_git_head_binding() -> None:
    m = _module()

    source = Path(m.__file__).read_text(encoding="utf-8")

    forbidden = (
        "rev-parse HEAD",
        "git rev-parse",
        "EXPECTED_GIT_COMMIT",
        "_current_git_commit",
    )

    for token in forbidden:
        assert token not in source


def test_m159_source_authority_does_not_call_m158_gate() -> None:
    m = _module()

    source = Path(m.__file__).read_text(encoding="utf-8")

    assert (
        "verify_generation3_production_retry_"
        "pre_execution_gate_v1"
        not in source
    )


def test_m159_source_authority_has_no_execution_surface() -> None:
    m = _module()

    source = Path(m.__file__).read_text(encoding="utf-8")

    forbidden = (
        "invoke_generation3_controlled_spread_retry_v1(",
        "execute_generation3_spread_acquisition_"
        "controlled_retry_v1(",
        "requests.Session(",
        ".get(",
    )

    for token in forbidden:
        assert token not in source
