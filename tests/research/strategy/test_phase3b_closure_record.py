from pathlib import Path
import hashlib
import json

from src.research.strategy.phase3b_closure_chain import (
    assemble_phase3b_closure_chain,
)


RESULT = (
    "sha256:"
    "cba99d0dd707cc1be5bcec177ee649fbb88984ffb390a02d558a67bac5e1be7f"
)
PATTERN = (
    "sha256:"
    "7e9c4c55bd555c1469cb996db852fe9e83d84f564f02d4cc03b752bc8205c785"
)
CLUSTER = (
    "sha256:"
    "2226165d68e15f2daaf2a9b70c9c47a8c781d20eef6ac865d9c21c45c65d09d4"
)
EXPECTED_PHASE3B = (
    "sha256:"
    "43ab6e4dbad5b7e4c4844750adae26964b5f3202c809ce0b0c44f285e56a50db"
)
EXPECTED_CLOSURE = (
    "sha256:"
    "cf0620c0da6c29422ec03b52ebd56fa667c7326d2a6d422f5d55bf718cdb3b52"
)


def test_real_closure_chain_is_exact() -> None:
    chain = assemble_phase3b_closure_chain(
        phase3_batch_result_identity=RESULT,
        pattern_identity=PATTERN,
        cluster_identity=CLUSTER,
    )

    assert chain["phase3b_identity"] == EXPECTED_PHASE3B
    assert chain["closure_manifest_identity"] == EXPECTED_CLOSURE


def test_frozen_source_bytes_are_exact() -> None:
    pattern = Path(
        "results/focused_canonical_review_c9f05824b729_20260727T015524Z/"
        "focused_validated_edge_canonical_patterns.csv"
    )
    cluster = Path(
        "results/focused_canonical_review_c9f05824b729_20260727T015524Z/"
        "focused_validated_edge_clusters.csv"
    )

    assert "sha256:" + hashlib.sha256(pattern.read_bytes()).hexdigest() == PATTERN
    assert "sha256:" + hashlib.sha256(cluster.read_bytes()).hexdigest() == CLUSTER


def test_phase3_result_manifest_is_complete_and_exact() -> None:
    p = Path(
        "results/strategy_research/phase_3b/"
        "f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7/"
        "result_manifest.json"
    )
    d = json.loads(p.read_text())

    assert d["phase_3_batch_result_identity"] == RESULT
    assert d["edges_completed"] == 9
    assert len(d["edge_inventory"]) == 9


def test_future_confirmation_remains_isolated() -> None:
    p = Path(
        "docs/strategy-research/generation-2d/"
        "55-prospective-clock-start-checkpoint.json"
    )
    d = json.loads(p.read_text())

    assert d["prospective_clock_status"] == "STARTED"
    assert d["admitted_evidence_identities"] == []
    assert d["p3_calibration_execution"] == "NOT_AUTHORIZED"
    assert d["generation_2d_evaluation"] == "NOT_AUTHORIZED"
