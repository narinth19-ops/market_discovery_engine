import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment"
)


def test_confirmation_assessment_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentRecord",
    )


def test_confirmation_assessment_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_identity(
        candidate_identity="candidate_a",
        confirmation_result_identity="sha256:" + "a" * 64,
        confirmation_execution_identity="sha256:" + "b" * 64,
        future_input_identity="sha256:" + "c" * 64,
        disposition="CONFIRMED",
    )

    second = module.compute_confirmation_assessment_identity(
        candidate_identity="candidate_a",
        confirmation_result_identity="sha256:" + "a" * 64,
        confirmation_execution_identity="sha256:" + "b" * 64,
        future_input_identity="sha256:" + "c" * 64,
        disposition="CONFIRMED",
    )

    assert first == second


def test_confirmation_assessment_identity_changes_when_result_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_identity(
        candidate_identity="candidate_a",
        confirmation_result_identity="sha256:" + "a" * 64,
        confirmation_execution_identity="sha256:" + "b" * 64,
        future_input_identity="sha256:" + "c" * 64,
        disposition="CONFIRMED",
    )

    changed = module.compute_confirmation_assessment_identity(
        candidate_identity="candidate_a",
        confirmation_result_identity="sha256:" + "d" * 64,
        confirmation_execution_identity="sha256:" + "b" * 64,
        future_input_identity="sha256:" + "c" * 64,
        disposition="CONFIRMED",
    )

    assert first != changed
