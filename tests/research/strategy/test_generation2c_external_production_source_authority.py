from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

import pytest


AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "16-production-source-authority-manifest.json"
)

PRODUCTION_OUTPUT = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)

AUTHORIZED_SOURCE_SHA256 = {
    Path(
        "src/research/strategy/"
        "generation2c_production_invocation.py"
    ): "cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a",
    Path(
        "src/research/strategy/"
        "generation2c_sized_trade_replay_ingress.py"
    ): "85608ba0badb4c6bd68f50e219074b5fa2344ba8b0499eef4445458d6139b7ec",
    Path(
        "src/research/strategy/"
        "generation2c_portfolio_feasibility_runner.py"
    ): "1b0eb74a7fc304d75bd9fb3c021803638d918580cf41e188a121945a432d4173",
    Path(
        "src/research/strategy/"
        "generation2c_portfolio_feasibility_evaluator.py"
    ): "dd72297e0d58534ad898b688315a22be460cfc42ef454f56afdd647109817197",
    Path(
        "src/research/strategy/"
        "generation2c_portfolio_feasibility_result.py"
    ): "a2d7edcfbdd7ad6aa4357cf2257b6b934fa06faaf7cb39af54bfce71de0c05ff",
    Path(
        "src/research/strategy/"
        "generation2c_portfolio_feasibility_publication.py"
    ): "0fe119bbb7c8a33e995f63094639943a587db8907e48b519a2ca428c0899dd99",
}

EXPECTED_SOURCE_ROWS = tuple(
    {
        "path": str(path),
        "sha256": digest,
    }
    for path, digest in AUTHORIZED_SOURCE_SHA256.items()
)


def _module():
    from src.research.strategy import (
        generation2c_external_production_source_authority,
    )

    return generation2c_external_production_source_authority


def test_external_authority_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2CExternalProductionSourceAuthority",
    )
    assert hasattr(
        module,
        "load_generation2c_external_production_source_authority",
    )
    assert hasattr(
        module,
        "verify_generation2c_external_production_source_authority",
    )


def test_external_authority_path_is_exact() -> None:
    module = _module()

    assert module.GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_PATH == AUTHORITY_PATH


def test_external_authority_manifest_schema_is_exact() -> None:
    document = json.loads(AUTHORITY_PATH.read_text(encoding="utf-8"))

    assert tuple(document) == (
        "contract_version",
        "authority_namespace",
        "authorized_source_count",
        "authorized_sources",
        "authority_identity",
    )
    assert document["contract_version"] == 1
    assert document["authorized_source_count"] == 6
    assert document["authorized_sources"] == list(EXPECTED_SOURCE_ROWS)


def test_external_authority_identity_is_canonical() -> None:
    module = _module()
    document = json.loads(AUTHORITY_PATH.read_text(encoding="utf-8"))

    preimage = {
        "contract_version": document["contract_version"],
        "authority_namespace": document["authority_namespace"],
        "authorized_source_count": document["authorized_source_count"],
        "authorized_sources": document["authorized_sources"],
    }

    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    expected = "sha256:" + sha256(canonical).hexdigest()

    assert document["authority_identity"] == expected
    assert module.GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY == expected


def test_external_authority_load_returns_immutable_exact_inventory() -> None:
    module = _module()

    result = module.load_generation2c_external_production_source_authority()

    assert type(result) is module.Generation2CExternalProductionSourceAuthority
    assert result.authorized_source_count == 6
    assert result.authorized_sources == EXPECTED_SOURCE_ROWS
    assert isinstance(result.authorized_sources, tuple)


def test_external_authority_verifier_accepts_exact_source_bytes(
    tmp_path: Path,
) -> None:
    module = _module()

    for relative_path in AUTHORIZED_SOURCE_SHA256:
        target = tmp_path / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(relative_path.read_bytes())

    authority = module.load_generation2c_external_production_source_authority()

    module.verify_generation2c_external_production_source_authority(
        authority=authority,
        repository_root=tmp_path,
    )


@pytest.mark.parametrize(
    "relative_path",
    tuple(AUTHORIZED_SOURCE_SHA256),
)
def test_external_authority_rejects_any_single_source_byte_change(
    relative_path: Path,
    tmp_path: Path,
) -> None:
    module = _module()

    for source_path in AUTHORIZED_SOURCE_SHA256:
        target = tmp_path / source_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source_path.read_bytes())

    target = tmp_path / relative_path
    target.write_bytes(target.read_bytes() + b"\n# unauthorized byte\n")

    authority = module.load_generation2c_external_production_source_authority()

    with pytest.raises(
        ValueError,
        match="source.*SHA-256 mismatch",
    ):
        module.verify_generation2c_external_production_source_authority(
            authority=authority,
            repository_root=tmp_path,
        )


def test_external_authority_requires_exact_six_source_inventory() -> None:
    module = _module()
    authority = module.load_generation2c_external_production_source_authority()

    assert authority.authorized_source_count == len(AUTHORIZED_SOURCE_SHA256)
    assert tuple(
        Path(row["path"]) for row in authority.authorized_sources
    ) == tuple(AUTHORIZED_SOURCE_SHA256)


def test_red_phase_creates_no_generation2c_production_artifact() -> None:
    assert not PRODUCTION_OUTPUT.exists()
