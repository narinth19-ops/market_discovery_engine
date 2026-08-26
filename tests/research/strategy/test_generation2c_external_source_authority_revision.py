from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

import pytest


MANIFEST_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "16-production-source-authority-manifest.json"
)

INVOCATION_PATH = Path(
    "src/research/strategy/generation2c_production_invocation.py"
)

PRODUCTION_OUTPUT = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)

CURRENT_AUTHORITY_IDENTITY = (
    "sha256:04193a5e6597ddbf8b40831533686d797a523774094803697d60a321d613ff4e"
)

CURRENT_INVOCATION_SHA256 = (
    "cadb75d74f3f55056e80c54865622d18070149e27cb2490c09a1953a0591157a"
)

UNCHANGED_SOURCE_SHA256 = {
    "src/research/strategy/generation2c_sized_trade_replay_ingress.py":
        "85608ba0badb4c6bd68f50e219074b5fa2344ba8b0499eef4445458d6139b7ec",
    "src/research/strategy/generation2c_portfolio_feasibility_runner.py":
        "1b0eb74a7fc304d75bd9fb3c021803638d918580cf41e188a121945a432d4173",
    "src/research/strategy/generation2c_portfolio_feasibility_result.py":
        "a2d7edcfbdd7ad6aa4357cf2257b6b934fa06faaf7cb39af54bfce71de0c05ff",
    "src/research/strategy/generation2c_portfolio_feasibility_publication.py":
        "0fe119bbb7c8a33e995f63094639943a587db8907e48b519a2ca428c0899dd99",
}

REVISED_EVALUATOR_PATH = (
    "src/research/strategy/"
    "generation2c_portfolio_feasibility_evaluator.py"
)

SUPERSEDED_EVALUATOR_SHA256 = (
    "dd72297e0d58534ad898b688315a22be460cfc42ef454f56afdd647109817197"
)


def _module():
    from src.research.strategy import (
        generation2c_external_production_source_authority,
    )

    return generation2c_external_production_source_authority


def _canonical_identity(document: dict[str, object]) -> str:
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
    return "sha256:" + sha256(canonical).hexdigest()


def test_runtime_binding_requires_authority_revision() -> None:
    source = INVOCATION_PATH.read_text(encoding="utf-8")

    assert (
        "load_generation2c_external_production_source_authority"
        in source
    )
    assert (
        "verify_generation2c_external_production_source_authority"
        in source
    )


def test_revised_manifest_tracks_exact_runtime_bound_invocation_bytes() -> None:
    document = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    invocation_row = document["authorized_sources"][0]

    assert invocation_row["path"] == str(INVOCATION_PATH)
    assert invocation_row["sha256"] == sha256(
        INVOCATION_PATH.read_bytes()
    ).hexdigest()
    assert invocation_row["sha256"] != CURRENT_INVOCATION_SHA256


def test_revised_manifest_changes_only_evaluator_authority() -> None:
    document = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    observed = {
        row["path"]: row["sha256"]
        for row in document["authorized_sources"][1:]
        if row["path"] != REVISED_EVALUATOR_PATH
    }

    assert observed == UNCHANGED_SOURCE_SHA256

    for path, expected in UNCHANGED_SOURCE_SHA256.items():
        assert sha256(Path(path).read_bytes()).hexdigest() == expected

    evaluator_row = next(
        row
        for row in document["authorized_sources"]
        if row["path"] == REVISED_EVALUATOR_PATH
    )
    expected = sha256(
        Path(REVISED_EVALUATOR_PATH).read_bytes()
    ).hexdigest()

    assert evaluator_row["sha256"] == expected
    assert expected != SUPERSEDED_EVALUATOR_SHA256


def test_revised_manifest_identity_is_canonical_and_changed() -> None:
    module = _module()
    document = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    expected = _canonical_identity(document)

    assert document["authority_identity"] == expected
    assert expected != CURRENT_AUTHORITY_IDENTITY
    assert (
        module.GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY
        == expected
    )


def test_revised_authority_verifies_exact_runtime_bound_source_set() -> None:
    module = _module()

    authority = (
        module.load_generation2c_external_production_source_authority()
    )

    module.verify_generation2c_external_production_source_authority(
        authority=authority,
        repository_root=Path("."),
    )


def test_authority_revision_does_not_execute_or_publish() -> None:
    assert not PRODUCTION_OUTPUT.exists()
