import hashlib
import json
from pathlib import Path


ARTIFACT = Path("results/strategy_research/generation_3/153-generation-3-spread-acquisition-missingness-forensics-v1.json")
MANIFEST = Path("data/external/generation3/empirical_spread/multiperiod_v1/acquisition_manifest.jsonl")
ACQUISITION = Path("results/strategy_research/generation_3/152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json")
M151 = Path("docs/strategy-research/generation-3/151-generation-3-multiperiod-empirical-spread-acquisition-authority-v1.json")


def _load():
    return json.loads(ARTIFACT.read_text())


def test_forensics_has_valid_canonical_identity() -> None:
    document = _load()
    identity = document.pop("spread_acquisition_missingness_forensics_identity")
    encoded = json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    assert identity == "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_exact_frozen_evidence_is_bound() -> None:
    evidence = _load()["frozen_acquisition_evidence"]
    assert evidence["authority_identity"] == "sha256:0ada10f38853f9cb7b3d2868d75eb93311f514f0255d9cc959b8e5a312887b46"
    assert evidence["authority_file_sha256"] == hashlib.sha256(M151.read_bytes()).hexdigest()
    assert evidence["acquisition_result_sha256"] == hashlib.sha256(ACQUISITION.read_bytes()).hexdigest()
    assert evidence["manifest_sha256"] == hashlib.sha256(MANIFEST.read_bytes()).hexdigest()


def test_universes_are_unique_disjoint_and_complete() -> None:
    document = _load()
    assert document["planned_cells"] == 14400
    assert document["acquired_cells"] == 5230
    assert document["non_acquired_cells"] == 9170
    assert document["planned_equals_acquired_plus_non_acquired"] is True
    assert document["cell_identity_unique"] is True
    assert document["acquired_non_acquired_disjoint"] is True


def test_every_non_acquired_cell_has_one_evidence_disposition() -> None:
    dispositions = _load()["disposition_counts"]
    assert dispositions == {
        "EMPTY_SOURCE_OBJECT": 263,
        "TRANSPORT_ConnectionError": 41,
        "TRANSPORT_ConnectTimeout": 20,
        "TRANSPORT_HTTPError": 8838,
        "TRANSPORT_ReadTimeout": 8,
    }
    assert sum(dispositions.values()) == 9170


def test_all_required_matrices_are_complete_and_conservative() -> None:
    matrices = _load()["missingness_matrices"]
    assert len(matrices["year"]) == 10
    assert len(matrices["month"]) == 12
    assert len(matrices["weekday"]) == 5
    assert len(matrices["utc_hour"]) == 24
    assert len(matrices["year_month"]) == 120
    assert len(matrices["year_utc_hour"]) == 240
    for matrix in matrices.values():
        for row in matrix:
            assert row["planned_count"] == row["acquired_count"] + row["non_acquired_count"]
            assert row["completion_rate"] == row["acquired_count"] / row["planned_count"]


def test_recoverability_and_gate_attainability_are_mechanical() -> None:
    document = _load()
    assert document["recoverability_counts"] == {
        "RETRY_POTENTIALLY_RECOVERABLE": 8907,
        "STRUCTURALLY_UNAVAILABLE": 263,
        "RECOVERABILITY_UNKNOWN": 0,
    }
    assert document["theoretical_maximum_acquired_cells"] == 14137
    assert document["theoretical_maximum_completion_rate"] == 14137 / 14400
    assert document["current_authority_90_percent_gate_attainable"] == "YES"
    assert document["retry_authorized_by_this_artifact"] is False


def test_scientific_boundary_remains_closed() -> None:
    boundary = _load()["scientific_claim_boundary"]
    assert boundary == {
        "coverage_gate": "INSUFFICIENT",
        "representativeness": "NOT_ASSESSED",
        "spread_cost_estimate_authorized": False,
        "economic_evaluation_authorized": False,
        "acquired_empirical_observations_preserved_as_evidence": True,
    }
