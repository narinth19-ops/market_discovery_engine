import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_verifier"
)


def _assessment(module):
    candidate_identity = "candidate-001"

    confirmation_result_identity = (
        "sha256:"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    )

    confirmation_execution_identity = (
        "sha256:"
        "cccccccccccccccccccccccccccccccc"
        "cccccccccccccccccccccccccccccccc"
    )

    future_input_identity = (
        "sha256:"
        "dddddddddddddddddddddddddddddddd"
        "dddddddddddddddddddddddddddddddd"
    )

    disposition = "CONFIRMED"

    return module.ConfirmationAssessmentRecord(
        candidate_identity=candidate_identity,
        confirmation_result_identity=(
            confirmation_result_identity
        ),
        confirmation_execution_identity=(
            confirmation_execution_identity
        ),
        future_input_identity=(
            future_input_identity
        ),
        disposition=disposition,
        assessment_identity=(
            module.compute_confirmation_assessment_identity(
                candidate_identity=candidate_identity,
                confirmation_result_identity=(
                    confirmation_result_identity
                ),
                confirmation_execution_identity=(
                    confirmation_execution_identity
                ),
                future_input_identity=(
                    future_input_identity
                ),
                disposition=disposition,
            )
        ),
    )


def test_confirmation_assessment_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment",
    )


def test_confirmation_assessment_verifier_accepts_valid_assessment() -> None:
    module = importlib.import_module(MODULE)

    assessment = _assessment(module)

    assert (
        module.verify_confirmation_assessment(
            assessment
        )
        is assessment
    )


def test_confirmation_assessment_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)

    assessment = _assessment(module)

    object.__setattr__(
        assessment,
        "assessment_identity",
        (
            "sha256:"
            "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
            "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
        ),
    )

    try:
        module.verify_confirmation_assessment(
            assessment
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated assessment identity must be rejected"
    )
