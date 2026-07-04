from src.research.candidate import Candidate
from src.research.candidate.defaults import (
    create_discovery_candidate_source,
    create_static_candidate_source,
)


def test_create_static_candidate_source():
    source = create_static_candidate_source(
        [
            Candidate(
                name="session=Asia",
                filters={"session": "Asia"},
            )
        ]
    )

    assert len(source.get_candidates()) == 1


def test_create_discovery_candidate_source():
    source = create_discovery_candidate_source(
        {
            "session": ["Asia"],
            "weekday": ["Monday"],
        }
    )

    candidates = source.get_candidates()

    assert len(candidates) == 1
