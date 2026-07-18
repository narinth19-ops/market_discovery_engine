import pytest

from src.research.candidate.parser import (
    CandidateParser,
)


def test_parse_candidate_string_into_filters():
    parser = CandidateParser()

    result = parser.parse(
        "session=London__weekday=Wednesday"
    )

    assert result == {
        "session": "London",
        "weekday": "Wednesday",
    }


def test_parse_candidate_rejects_empty_candidate():
    parser = CandidateParser()

    with pytest.raises(ValueError):
        parser.parse("")


def test_parse_candidate_rejects_invalid_component():
    parser = CandidateParser()

    with pytest.raises(ValueError):
        parser.parse(
            "session"
        )


def test_parse_candidate_rejects_duplicate_dimension():
    parser = CandidateParser()

    with pytest.raises(ValueError):
        parser.parse(
            "session=London__session=Asia"
        )
