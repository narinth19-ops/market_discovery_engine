from pathlib import Path

import pandas as pd
import yaml

from src.research.candidate import CandidateDiscoveryFactory


def test_factory_creates_runner_from_config(tmp_path: Path):
    config_path = tmp_path / "candidate_discovery.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "candidate_discovery": {
                    "dimensions": {
                        "session": ["Asia", "London"],
                        "weekday": ["Monday"],
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    runner = CandidateDiscoveryFactory().create_from_config(config_path)

    observations = pd.DataFrame(
        {
            "session": ["Asia", "Asia", "London"],
            "weekday": ["Monday", "Monday", "Monday"],
            "r_multiple": [1.0, 1.0, -1.0],
        }
    )

    ranked = runner.run(observations)

    assert [result.candidate.name for result in ranked] == [
        "session=Asia__weekday=Monday",
        "session=London__weekday=Monday",
    ]
