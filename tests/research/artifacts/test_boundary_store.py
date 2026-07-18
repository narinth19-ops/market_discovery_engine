from __future__ import annotations

import json

import pytest

from src.research.artifacts.boundary_store import (
    BoundaryStore,
    FeatureBoundaryArtifact,
)


def test_boundary_store_saves_and_loads_artifact(tmp_path):
    path = tmp_path / "boundary.json"

    artifact = FeatureBoundaryArtifact(
        feature_name="parkinson_volatility_20",
        quantiles=(0.25, 0.50, 0.75),
        boundaries=(0.1, 0.2, 0.3),
        training_years=(2015, 2024),
    )

    store = BoundaryStore()

    store.save(
        artifact,
        path,
    )

    result = store.load(path)

    assert result == artifact


def test_boundary_store_creates_parent_directory(tmp_path):
    path = (
        tmp_path
        / "nested"
        / "boundary.json"
    )

    artifact = FeatureBoundaryArtifact(
        feature_name="test",
        quantiles=(0.5,),
        boundaries=(1.0,),
        training_years=(2024,),
    )

    BoundaryStore().save(
        artifact,
        path,
    )

    assert path.exists()


def test_boundary_store_writes_expected_json_fields(tmp_path):
    path = tmp_path / "boundary.json"

    artifact = FeatureBoundaryArtifact(
        feature_name="test",
        quantiles=(0.5,),
        boundaries=(1.0,),
        training_years=(2024,),
    )

    BoundaryStore().save(
        artifact,
        path,
    )

    data = json.loads(
        path.read_text()
    )

    assert data["feature_name"] == "test"
    assert data["quantiles"] == [0.5]
    assert data["boundaries"] == [1.0]
    assert data["training_years"] == [2024]


def test_boundary_store_requires_existing_file(tmp_path):
    path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        BoundaryStore().load(path)
