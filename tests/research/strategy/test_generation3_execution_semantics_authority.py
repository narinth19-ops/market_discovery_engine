from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "07-generation-3-execution-semantics-authority-contract.md"
)


def _text() -> str:
    return PATH.read_text()


def test_execution_authority_contract_exists() -> None:
    assert PATH.exists()


def test_execution_authority_remains_unassigned() -> None:
    text = _text()

    assert "GENERATION_3_EXECUTION_AUTHORITY = FROZEN" in text
    assert "GENERATION_3_EXECUTION_ASSIGNMENTS = UNRESOLVED" in text
    assert "GENERATION_3_HISTORICAL_EVALUATION = NOT_AUTHORIZED" in text


def test_generation1_execution_is_reference_only() -> None:
    text = _text()

    assert "GENERATION_1_EXECUTION_INHERITANCE = PROHIBITED" in text
    assert "GENERATION_1_OUTCOME_BASED_SELECTION = PROHIBITED" in text


def test_required_execution_dimensions_are_explicit() -> None:
    text = _text()

    for item in (
        "decision timestamp",
        "entry timestamp",
        "entry price",
        "position direction",
        "take-profit semantics",
        "stop-loss semantics",
        "timeout / maximum holding horizon",
        "same-bar barrier ordering",
        "gap-through-barrier handling",
        "repeated-signal policy",
        "overlap policy",
        "position sizing",
        "cost accounting",
    ):
        assert item in text


def test_direction_must_precede_direction_dependent_execution() -> None:
    text = _text()

    assert "DIRECTION_DEPENDENT_EXECUTION_REQUIRES_RESOLVED_DIRECTION" in text
    assert "UNRESOLVED_DIRECTION_FAILS_CLOSED" in text


def test_no_execution_parameter_search_is_authorized() -> None:
    text = _text()

    for forbidden in (
        "choose the best holding period",
        "choose the best stop",
        "choose the best target",
        "choose the best entry delay",
        "compare long and short PnL",
    ):
        assert forbidden not in text
