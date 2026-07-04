from src.research.candidate import (
    CandidateDimension,
    StaticCandidateDimensionProvider,
)


def test_candidate_dimension():
    dimension = CandidateDimension(
        name="session",
        values=["Asia", "London"],
    )

    assert dimension.name == "session"
    assert dimension.values == ["Asia", "London"]


def test_static_dimension_provider_returns_dimensions():
    provider = StaticCandidateDimensionProvider(
        {
            "session": ["Asia", "London"],
            "weekday": ["Monday"],
        }
    )

    assert provider.get_dimensions() == {
        "session": ["Asia", "London"],
        "weekday": ["Monday"],
    }


def test_static_dimension_provider_returns_copy():
    dimensions = {
        "session": ["Asia"],
    }

    provider = StaticCandidateDimensionProvider(dimensions)

    result = provider.get_dimensions()
    result["session"].append("London")

    assert provider.get_dimensions() == {
        "session": ["Asia"],
    }
