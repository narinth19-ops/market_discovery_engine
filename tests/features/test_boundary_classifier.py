import pytest

from src.features.boundary_classifier import (
    BoundaryClassifier,
)


def test_boundary_classifier_returns_low():

    classifier = BoundaryClassifier(
        boundaries=(
            10.0,
            20.0,
        )
    )

    assert (
        classifier.classify(5.0)
        == "low"
    )


def test_boundary_classifier_returns_mid():

    classifier = BoundaryClassifier(
        boundaries=(
            10.0,
            20.0,
        )
    )

    assert (
        classifier.classify(15.0)
        == "mid"
    )


def test_boundary_classifier_returns_high():

    classifier = BoundaryClassifier(
        boundaries=(
            10.0,
            20.0,
        )
    )

    assert (
        classifier.classify(25.0)
        == "high"
    )


def test_boundary_classifier_rejects_invalid_boundaries():

    with pytest.raises(ValueError):
        BoundaryClassifier(
            boundaries=(
                20.0,
                10.0,
            )
        )


def test_boundary_classifier_classifies_lower_boundary_as_low():

    classifier = BoundaryClassifier(
        boundaries=(
            10.0,
            20.0,
        )
    )

    assert classifier.classify(10.0) == "low"


def test_boundary_classifier_classifies_upper_boundary_as_high():

    classifier = BoundaryClassifier(
        boundaries=(
            10.0,
            20.0,
        )
    )

    assert classifier.classify(20.0) == "high"


def test_boundary_classifier_rejects_empty_boundaries():

    with pytest.raises(ValueError):
        BoundaryClassifier(
            boundaries=(),
        )
