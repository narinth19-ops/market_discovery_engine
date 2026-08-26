from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

from src.research.strategy.generation2c_post_corrective_attempt2_execution import (
    compute_generation2c_attempt2_execution_claim_identity,
)


HISTORICAL_CLAIM = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim.json"
)
ATTEMPT2_CLAIM = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim_attempt_2.json"
)
RESULT_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)
HISTORICAL_CLAIM_SHA256 = (
    "872cba67ac604587e295883a76d26fc8"
    "6c4fcf5cf73bd5777078ef884b2c68a2"
)
ATTEMPT2_CLAIM_SHA256 = (
    "c03cebb7d1a780733bddf40d10dde22e"
    "1a55d6620ba830bb4170dca4ba4df734"
)
RESULT_SHA256 = (
    "ff0ffc819df7ce67d6a8189e5251f1a2"
    "5c0a88f9469205b694ceafc2ac771f91"
)
SEMANTIC_RESULT_IDENTITY = (
    "sha256:763af9716481da2ae5627008fb82fedef"
    "d005036edf4cbb2e971af2eca254ff3"
)


def _raw_sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def test_post_execution_claim_chain_is_exact_and_immutable() -> None:
    assert _raw_sha256(HISTORICAL_CLAIM) == HISTORICAL_CLAIM_SHA256
    assert _raw_sha256(ATTEMPT2_CLAIM) == ATTEMPT2_CLAIM_SHA256

    raw = ATTEMPT2_CLAIM.read_bytes()
    document = json.loads(raw)
    assert raw == json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    assert document["attempt_number"] == 2
    assert document["predecessor_execution_claim_sha256"] == (
        HISTORICAL_CLAIM_SHA256
    )
    assert document["claim_identity"] == (
        compute_generation2c_attempt2_execution_claim_identity(document)
    )


def test_post_execution_result_is_exact_canonical_publication() -> None:
    raw = RESULT_PATH.read_bytes()
    assert sha256(raw).hexdigest() == RESULT_SHA256

    document = json.loads(raw)
    assert raw == (
        json.dumps(
            document,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        + b"\n"
    )
    assert document["publication_version"] == 1
    assert document["semantic_result_identity"] == (
        SEMANTIC_RESULT_IDENTITY
    )

    semantic_preimage = json.dumps(
        document["result"],
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    assert "sha256:" + sha256(semantic_preimage).hexdigest() == (
        document["semantic_result_identity"]
    )
