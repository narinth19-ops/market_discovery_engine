from datetime import datetime

from src.datasource.validation.gap_classifier import (
    GapCategory,
    GapClassification,
    GapClassifier,
)


def test_classifier_marks_multi_hour_weekend_gap_as_expected() -> None:
    classifier = GapClassifier()

    result = classifier.classify(
        start=datetime(2026, 1, 3, 13, 0),
        end=datetime(2026, 1, 4, 12, 0),
    )

    assert result == GapClassification(
        start=datetime(2026, 1, 3, 13, 0),
        end=datetime(2026, 1, 4, 12, 0),
        category=GapCategory.WEEKEND,
        expected=True,
    )


def test_classifier_marks_single_saturday_interval_as_expected_market_close() -> None:
    classifier = GapClassifier()

    result = classifier.classify(
        start=datetime(2026, 4, 4, 15, 0),
        end=datetime(2026, 4, 4, 15, 0),
    )

    assert result == GapClassification(
        start=datetime(2026, 4, 4, 15, 0),
        end=datetime(2026, 4, 4, 15, 0),
        category=GapCategory.MARKET_CLOSE,
        expected=True,
    )


def test_classifier_marks_weekday_gap_as_unexpected() -> None:
    classifier = GapClassifier()

    result = classifier.classify(
        start=datetime(2026, 2, 10, 10, 0),
        end=datetime(2026, 2, 10, 14, 0),
    )

    assert result == GapClassification(
        start=datetime(2026, 2, 10, 10, 0),
        end=datetime(2026, 2, 10, 14, 0),
        category=GapCategory.UNEXPECTED,
        expected=False,
    )


def test_classification_exposes_interval_duration() -> None:
    classification = GapClassification(
        start=datetime(2026, 2, 10, 10, 0),
        end=datetime(2026, 2, 10, 14, 0),
        category=GapCategory.UNEXPECTED,
        expected=False,
    )

    assert classification.duration_hours == 5


def test_classifier_rejects_interval_ending_before_start() -> None:
    classifier = GapClassifier()

    try:
        classifier.classify(
            start=datetime(2026, 2, 10, 14, 0),
            end=datetime(2026, 2, 10, 10, 0),
        )
    except ValueError as error:
        assert str(error) == "gap end must not be earlier than gap start"
    else:
        raise AssertionError("expected ValueError")
