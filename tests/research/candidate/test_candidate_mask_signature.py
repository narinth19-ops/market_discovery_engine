from __future__ import annotations

import pandas as pd

from src.research.candidate.candidate_mask_signature import (
    CandidateMaskSignature,
    CandidateMaskSignatureBuilder,
)


def _mask(values: list[bool]) -> pd.Series:
    return pd.Series(
        values,
        index=pd.RangeIndex(len(values)),
        dtype=bool,
    )


def test_builds_deterministic_signature_from_yearly_masks() -> None:
    first = CandidateMaskSignatureBuilder()
    first.update(
        year=2021,
        mask=_mask([True, False, True, False]),
    )
    first.update(
        year=2022,
        mask=_mask([False, True, True]),
    )

    second = CandidateMaskSignatureBuilder()
    second.update(
        year=2021,
        mask=_mask([True, False, True, False]),
    )
    second.update(
        year=2022,
        mask=_mask([False, True, True]),
    )

    assert first.finalize() == second.finalize()


def test_signature_records_observation_and_match_counts() -> None:
    builder = CandidateMaskSignatureBuilder()

    builder.update(
        year=2021,
        mask=_mask([True, False, True, False]),
    )
    builder.update(
        year=2022,
        mask=_mask([False, True, True]),
    )

    result = builder.finalize()

    assert result.observation_count == 7
    assert result.matched_count == 4
    assert isinstance(result.digest, str)
    assert result.digest


def test_different_masks_with_same_match_count_have_different_digest() -> None:
    first = CandidateMaskSignatureBuilder()
    first.update(
        year=2021,
        mask=_mask([True, True, False, False]),
    )

    second = CandidateMaskSignatureBuilder()
    second.update(
        year=2021,
        mask=_mask([True, False, True, False]),
    )

    first_signature = first.finalize()
    second_signature = second.finalize()

    assert first_signature.matched_count == (
        second_signature.matched_count
    )
    assert first_signature.digest != second_signature.digest


def test_signature_includes_year_boundaries() -> None:
    first = CandidateMaskSignatureBuilder()
    first.update(
        year=2021,
        mask=_mask([True, False]),
    )
    first.update(
        year=2022,
        mask=_mask([False, True]),
    )

    second = CandidateMaskSignatureBuilder()
    second.update(
        year=2021,
        mask=_mask([True, False, False, True]),
    )

    first_signature = first.finalize()
    second_signature = second.finalize()

    assert first_signature.observation_count == (
        second_signature.observation_count
    )
    assert first_signature.matched_count == (
        second_signature.matched_count
    )
    assert first_signature.digest != second_signature.digest


def test_update_does_not_retain_mask_series() -> None:
    builder = CandidateMaskSignatureBuilder()
    mask = _mask([True, False, True])

    builder.update(
        year=2021,
        mask=mask,
    )

    assert all(
        value is not mask
        for value in vars(builder).values()
    )


def test_finalize_returns_immutable_signature_value() -> None:
    builder = CandidateMaskSignatureBuilder()
    builder.update(
        year=2021,
        mask=_mask([True, False]),
    )

    result = builder.finalize()

    assert isinstance(
        result,
        CandidateMaskSignature,
    )

    try:
        result.matched_count = 99
    except (AttributeError, TypeError):
        pass
    else:
        raise AssertionError(
            "CandidateMaskSignature must be immutable"
        )


def test_update_rejects_non_boolean_mask() -> None:
    builder = CandidateMaskSignatureBuilder()
    mask = pd.Series(
        [1, 0, 1],
        dtype="int64",
    )

    try:
        builder.update(
            year=2021,
            mask=mask,
        )
    except TypeError as exc:
        assert "boolean" in str(exc).lower()
    else:
        raise AssertionError(
            "Expected non-boolean mask to raise TypeError"
        )


def test_finalize_without_updates_returns_empty_signature() -> None:
    result = CandidateMaskSignatureBuilder().finalize()

    assert result.observation_count == 0
    assert result.matched_count == 0
    assert isinstance(result.digest, str)
    assert result.digest
