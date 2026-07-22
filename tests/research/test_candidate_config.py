from pathlib import Path

import pytest
import yaml

from src.research.candidate import CandidateDiscoveryConfigLoader


def test_load_candidate_discovery_config(tmp_path: Path):
    config_path = tmp_path / "candidate_discovery.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "candidate_discovery": {
                    "include_single_dimension": True,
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

    config = CandidateDiscoveryConfigLoader().load(config_path)

    assert config.include_single_dimension is True
    assert config.max_depth == 2
    assert config.dimensions == {
        "session": ["Asia", "London"],
        "weekday": ["Monday"],
    }


def test_load_candidate_discovery_config_without_wrapper(tmp_path: Path):
    config_path = tmp_path / "candidate_discovery.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "include_single_dimension": False,
                "max_depth": 3,
                "dimensions": {
                    "atr_regime": ["low", "mid", "high"],
                    "weekday": ["Monday"],
                },
            }
        ),
        encoding="utf-8",
    )

    config = CandidateDiscoveryConfigLoader().load(config_path)

    assert config.include_single_dimension is False
    assert config.max_depth == 3
    assert config.dimensions == {
        "atr_regime": ["low", "mid", "high"],
        "weekday": ["Monday"],
    }


def test_load_candidate_discovery_config_requires_dimensions(tmp_path: Path):
    config_path = tmp_path / "candidate_discovery.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "candidate_discovery": {
                    "include_single_dimension": True,
                    "max_depth": 2,
                }
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        CandidateDiscoveryConfigLoader().load(config_path)


def test_production_candidate_discovery_config_enables_hour_bucket():
    config = CandidateDiscoveryConfigLoader().load(
        Path("configs/research/candidate_discovery.yaml")
    )

    assert config.dimensions["hour_bucket"] == list(range(6))
