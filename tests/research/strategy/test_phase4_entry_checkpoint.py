from pathlib import Path
import csv
import json


def _checkpoint() -> dict:
    return json.loads(
        Path(
            "docs/strategy-research/phase-4/"
            "00-phase-4-entry-checkpoint.json"
        ).read_text()
    )


def test_phase4_checkpoint_is_infrastructure_only() -> None:
    d = _checkpoint()

    assert d["status"] == "PHASE_4_INFRASTRUCTURE_HANDOFF_ONLY"
    assert d["phase4_entry_authorized"] is False
    assert d["phase4_optimization_eligible_count"] == 0
    assert d["phase4_optimization_family_size"] == 9
    assert d["phase4_research_execution_authorized"] is False


def test_phase4_checkpoint_preserves_structural_identity() -> None:
    d = _checkpoint()

    assert d["phase3b_closure_manifest_identity"] == (
        "sha256:"
        "cf0620c0da6c29422ec03b52ebd56fa667c7326d2a6d422f5d55bf718cdb3b52"
    )

    assert d["phase4_entry_identity"] == (
        "sha256:"
        "ef97bf185540a3abfd700f5f0d643f8bbc66760f766b955a88c59a760129cc2b"
    )


def test_actual_phase3b_result_has_no_r1_strategy() -> None:
    p = Path(
        "results/strategy_research/phase_3b/"
        "f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7/"
        "classification.csv"
    )

    rows = list(csv.DictReader(p.open()))
    classifications = [row["classification"] for row in rows]

    assert len(rows) == 9
    assert classifications.count("R1") == 0
    assert classifications.count("R3") == 1
    assert classifications.count("R4") == 8


def test_checkpoint_does_not_override_generation1_disposition() -> None:
    text = Path(
        "docs/strategy-research/generation-1-closure/"
        "00-strategy-research-disposition.md"
    ).read_text()

    assert "PHASE_4_OPTIMIZATION_ELIGIBLE = 0 / 9" in text
    assert "PHASE_4_ENTRY_AUTHORIZED = FALSE" in text


def test_future_confirmation_remains_isolated() -> None:
    d = json.loads(
        Path(
            "docs/strategy-research/generation-2d/"
            "55-prospective-clock-start-checkpoint.json"
        ).read_text()
    )

    assert d["prospective_clock_status"] == "STARTED"
    assert d["admitted_evidence_identities"] == []
    assert d["p3_calibration_execution"] == "NOT_AUTHORIZED"
    assert d["generation_2d_evaluation"] == "NOT_AUTHORIZED"
