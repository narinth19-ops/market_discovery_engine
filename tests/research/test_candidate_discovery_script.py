from pathlib import Path

import yaml

from scripts.research_candidate_discovery import build_candidate_source


def test_candidate_discovery_script_loads_candidates(tmp_path: Path):
    config_path = tmp_path / "candidate_discovery.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "candidate_discovery": {
                    "include_single_dimension": False,
                    "max_depth": 2,
                    "dimensions": {
                        "session": ["Asia", "London"],
                        "weekday": ["Monday"],
                    },
                }
            }
        ),
        encoding="utf-8",
    )

    candidate_source = build_candidate_source(config_path)
    candidates = candidate_source.get_candidates()

    assert len(candidates) > 0
    assert candidates[0].name == "session=Asia__weekday=Monday"
