from pathlib import Path
import json

from src.research.strategy.phase4_entry_identity import (
    compute_phase4_entry_identity,
)


CLOSURE = (
    "sha256:"
    "cf0620c0da6c29422ec03b52ebd56fa667c7326d2a6d422f5d55bf718cdb3b52"
)

ENTRY = (
    "sha256:"
    "ef97bf185540a3abfd700f5f0d643f8bbc66760f766b955a88c59a760129cc2b"
)


def test_real_phase4_entry_identity_is_exact() -> None:
    observed = compute_phase4_entry_identity(
        phase3b_closure_manifest_identity=CLOSURE,
    )
    assert observed == ENTRY


def test_phase3b_closure_record_is_exact() -> None:
    p = Path(
        "docs/strategy-research/phase-3b-r2/"
        "01-phase-3b-closure-record.json"
    )
    d = json.loads(p.read_text())

    assert d["closure_manifest_identity"] == CLOSURE
    assert d["phase4_entry_authorized_by_this_record"] is False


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
