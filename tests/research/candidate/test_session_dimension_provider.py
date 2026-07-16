from src.research.candidate.session_dimension_provider import (
    SessionDimensionProvider,
)


def test_session_dimension_provider_returns_candidate_sessions() -> None:
    provider = SessionDimensionProvider()

    dimensions = provider.get_dimensions()

    assert dimensions == {
        "session": [
            "Asia",
            "London",
            "NewYork",
        ],
    }
