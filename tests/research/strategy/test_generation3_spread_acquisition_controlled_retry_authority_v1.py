import hashlib
import json
from pathlib import Path

import pytest

from src.research.strategy.generation3_spread_acquisition_controlled_retry_authority_v1 import (
    build_generation3_spread_acquisition_controlled_retry_authority,
    compute_generation3_spread_acquisition_controlled_retry_authority_identity,
    verify_generation3_spread_acquisition_controlled_retry_authority,
)


M151 = Path(
    "docs/strategy-research/generation-3/"
    "151-generation-3-multiperiod-empirical-spread-acquisition-authority-v1.json"
)

MANIFEST = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_v1/acquisition_manifest.jsonl"
)

M152 = Path(
    "results/strategy_research/generation_3/"
    "152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json"
)

M153 = Path(
    "results/strategy_research/generation_3/"
    "153-generation-3-spread-acquisition-missingness-forensics-v1.json"
)

ACQUISITION_SCRIPT = Path(
    "scripts/acquire_generation3_multiperiod_spread_v1.py"
)

M151_SHA256 = (
    "618b3bc2ee6e1c0c138ccc7c6a628cbf15b9921913aba8ca9778522cfa9716cb"
)
MANIFEST_SHA256 = (
    "5d6ff98492e69deed1e265331bf4c2b16501707ff85842c095e8133b0c975cc7"
)
M152_SHA256 = (
    "30cebb08992f2d9347647dfb76b35ea00c494177a58973a4dd9a043c89ff64c6"
)
M153_SHA256 = (
    "426f66c507362c1467be6dce9033b5740ce03081811d92c6efadfa7b33f5c767"
)
ACQUISITION_SCRIPT_SHA256 = (
    "4b3edecaa76f1bf8056b1d3105b8be6b3f22d6a54a6eda4fefa45d4b076ac3d2"
)

M151_AUTHORITY_IDENTITY = (
    "sha256:0ada10f38853f9cb7b3d2868d75eb93311f514f0255d9cc959b8e5a312887b46"
)
M153_FORENSICS_IDENTITY = (
    "sha256:e7a5c9432e31093ef3529438f66ee9cb6813151f570da952dbeda553a3e9becc"
)

RECOVERABLE_REASONS = (
    "TRANSPORT_ConnectTimeout",
    "TRANSPORT_ConnectionError",
    "TRANSPORT_HTTPError",
    "TRANSPORT_ReadTimeout",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _manifest_rows():
    return [
        json.loads(line)
        for line in MANIFEST.read_text().splitlines()
        if line.strip()
    ]


def _retry_cell_ids():
    return sorted(
        row["cell_id"]
        for row in _manifest_rows()
        if row["status"] == "REJECTED"
        and row["reason"] in RECOVERABLE_REASONS
    )


def _document():
    return build_generation3_spread_acquisition_controlled_retry_authority()


def test_frozen_predecessor_files_are_exact() -> None:
    assert _sha256(M151) == M151_SHA256
    assert _sha256(MANIFEST) == MANIFEST_SHA256
    assert _sha256(M152) == M152_SHA256
    assert _sha256(M153) == M153_SHA256
    assert _sha256(ACQUISITION_SCRIPT) == ACQUISITION_SCRIPT_SHA256


def test_retry_universe_is_exactly_mechanical() -> None:
    rows = _manifest_rows()
    retry_ids = _retry_cell_ids()

    assert len(rows) == 14400
    assert len(retry_ids) == 8907
    assert len(set(retry_ids)) == 8907

    assert sum(row["status"] == "ACQUIRED" for row in rows) == 5230
    assert sum(row["status"] == "UNAVAILABLE" for row in rows) == 263

    assert all(
        row["status"] == "REJECTED"
        and row["reason"] in RECOVERABLE_REASONS
        for row in rows
        if row["cell_id"] in set(retry_ids)
    )


def test_authority_binds_exact_predecessor_evidence() -> None:
    d = _document()

    assert d["schema_version"] == 1
    assert (
        d["feature"]
        == "GENERATION3_SPREAD_ACQUISITION_CONTROLLED_RETRY_AUTHORITY_V1"
    )

    assert d["predecessor_evidence"] == {
        "m151_authority_identity": M151_AUTHORITY_IDENTITY,
        "m151_authority_sha256": M151_SHA256,
        "m152_execution_sha256": M152_SHA256,
        "m152_manifest_sha256": MANIFEST_SHA256,
        "m153_forensics_identity": M153_FORENSICS_IDENTITY,
        "m153_forensics_sha256": M153_SHA256,
        "original_acquisition_script_sha256": ACQUISITION_SCRIPT_SHA256,
    }


def test_authority_binds_exact_retry_universe() -> None:
    d = _document()
    retry = d["retry_universe"]

    assert retry["selection_basis"] == (
        "M152_MANIFEST_STATUS_REJECTED_AND_"
        "M153_RETRY_POTENTIALLY_RECOVERABLE_REASON"
    )
    assert retry["retry_cell_count"] == 8907
    assert retry["retry_cell_ids"] == _retry_cell_ids()
    assert retry["retry_cell_ids"] == sorted(retry["retry_cell_ids"])
    assert len(set(retry["retry_cell_ids"])) == 8907
    assert retry["recoverable_reasons"] == list(RECOVERABLE_REASONS)


def test_preserved_predecessor_evidence_is_immutable() -> None:
    d = _document()
    preservation = d["preservation"]

    assert preservation == {
        "acquired_cell_count": 5230,
        "acquired_cells_may_be_retrieved_again": False,
        "acquired_raw_bytes_may_be_overwritten": False,
        "structurally_unavailable_cell_count": 263,
        "structurally_unavailable_cells_may_be_retried": False,
        "m152_manifest_may_be_overwritten": False,
        "m152_execution_result_may_be_overwritten": False,
        "m153_forensics_may_be_overwritten": False,
    }


def test_retry_scientific_boundary_is_fail_closed() -> None:
    d = _document()

    assert d["authorization"] == {
        "network_retry_authorized": True,
        "authorized_cell_scope": "EXACT_RETRY_UNIVERSE_ONLY",
        "retry_may_expand_cell_universe": False,
        "spread_values_may_influence_retry_selection": False,
        "profitability_may_influence_retry_selection": False,
        "representativeness_assessment_authorized": False,
        "spread_distribution_computation_authorized": False,
        "economic_evaluation_authorized": False,
    }

    assert d["execution_status"] == "NOT_YET_RUN"


def test_retry_does_not_silently_reclassify_structural_missingness() -> None:
    d = _document()

    assert d["terminal_handling"] == {
        "http_404_or_empty_object": "STRUCTURALLY_UNAVAILABLE",
        "successful_valid_payload": "ACQUIRED",
        "transport_or_5xx_after_fixed_retry_policy": "UNRESOLVED",
        "invalid_payload": "INVALID",
        "silent_substitution_authorized": False,
    }


def test_identity_is_deterministic_and_self_consistent() -> None:
    first = _document()
    second = _document()

    assert first == second

    identity = compute_generation3_spread_acquisition_controlled_retry_authority_identity(
        first
    )

    assert identity.startswith("sha256:")
    assert len(identity) == 71

    assert (
        first["spread_acquisition_controlled_retry_authority_identity"]
        == identity
    )


def test_verifier_accepts_exact_authority() -> None:
    verify_generation3_spread_acquisition_controlled_retry_authority(
        _document()
    )


@pytest.mark.parametrize(
    ("section", "field", "replacement"),
    [
        ("retry_universe", "retry_cell_count", 8906),
        (
            "authorization",
            "authorized_cell_scope",
            "ANY_FAILED_CELL",
        ),
        (
            "authorization",
            "economic_evaluation_authorized",
            True,
        ),
        (
            "preservation",
            "m152_manifest_may_be_overwritten",
            True,
        ),
        (
            "preservation",
            "acquired_cells_may_be_retrieved_again",
            True,
        ),
    ],
)
def test_verifier_rejects_semantic_tampering(
    section,
    field,
    replacement,
) -> None:
    d = _document()
    d[section][field] = replacement

    with pytest.raises(ValueError):
        verify_generation3_spread_acquisition_controlled_retry_authority(d)


def test_build_and_verify_perform_no_network_or_file_mutation(
    monkeypatch,
) -> None:
    import requests

    def forbidden(*args, **kwargs):
        raise AssertionError("network access forbidden")

    monkeypatch.setattr(requests.Session, "get", forbidden)

    before = {
        path: _sha256(path)
        for path in (
            M151,
            MANIFEST,
            M152,
            M153,
            ACQUISITION_SCRIPT,
        )
    }

    d = _document()
    verify_generation3_spread_acquisition_controlled_retry_authority(d)

    after = {
        path: _sha256(path)
        for path in before
    }

    assert after == before
