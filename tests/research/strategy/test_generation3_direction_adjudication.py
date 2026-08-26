import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "06-generation-3-direction-adjudication.json"
)

REGISTRY = Path(
    "docs/strategy-research/generation-3/"
    "04-generation-3-hypothesis-registry.json"
)


def _load(path: Path):
    return json.loads(path.read_text())


def test_direction_adjudication_exists() -> None:
    assert PATH.exists()


def test_direction_adjudication_covers_exact_frozen_family() -> None:
    adjudication = _load(PATH)
    registry = _load(REGISTRY)

    expected = {
        r["generation3_candidate_id"]
        for r in registry["records"]
    }
    observed = {
        r["generation3_candidate_id"]
        for r in adjudication["records"]
    }

    assert observed == expected
    assert len(observed) == 11


def test_direction_adjudication_uses_only_frozen_authority_classes() -> None:
    d = _load(PATH)

    assert d["authority_status"] == "FROZEN"
    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False

    allowed = {
        "CONTINUATION",
        "REVERSION",
        "UNRESOLVED",
    }

    for record in d["records"]:
        assert record["mechanism_class"] in allowed
        assert record["economic_direction"] in {
            "LONG",
            "SHORT",
            "UNRESOLVED",
        }


def test_direction_mapping_is_mechanistic() -> None:
    d = _load(PATH)

    for record in d["records"]:
        mechanism = record["mechanism_class"]
        direction = record["economic_direction"]

        if mechanism == "CONTINUATION":
            assert direction == "LONG"
        elif mechanism == "REVERSION":
            assert direction == "SHORT"
        else:
            assert direction == "UNRESOLVED"


def test_evaluation_remains_unauthorized() -> None:
    d = _load(PATH)

    assert d["historical_evaluation_authorized"] is False
    assert d["execution_semantics_authorized"] is False
