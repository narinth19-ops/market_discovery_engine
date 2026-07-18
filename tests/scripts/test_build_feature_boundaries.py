from pathlib import Path

import pandas as pd
import pytest


def test_build_feature_boundaries_script_imports():
    from scripts.build_feature_boundaries import (
        build_boundaries,
    )

    assert callable(
        build_boundaries
    )


def test_build_boundary_builder_returns_feature_boundary_builder():

    from scripts.build_feature_boundaries import (
        build_boundary_builder,
    )

    from src.research.artifacts.boundary_builder import (
        FeatureBoundaryBuilder,
    )

    builder = build_boundary_builder()

    assert isinstance(
        builder,
        FeatureBoundaryBuilder,
    )


def test_build_feature_pipeline_returns_pipeline():

    from scripts.build_feature_boundaries import (
        build_feature_pipeline,
    )

    from src.features.pipeline import (
        FeaturePipeline,
    )

    pipeline = build_feature_pipeline()

    assert isinstance(
        pipeline,
        FeaturePipeline,
    )


def test_build_boundary_store_returns_store():

    from scripts.build_feature_boundaries import (
        build_boundary_store,
    )

    from src.research.artifacts.boundary_store import (
        BoundaryStore,
    )

    store = build_boundary_store()

    assert isinstance(
        store,
        BoundaryStore,
    )


def test_build_boundaries_creates_artifact(
    tmp_path,
    monkeypatch,
):

    import scripts.build_feature_boundaries as module

    data_root = tmp_path / "data"

    year_dir = (
        data_root
        / "xauusd_2024"
    )

    year_dir.mkdir(
        parents=True,
    )

    csv_path = (
        year_dir
        / "DAT_ASCII_XAUUSD_M1_2024.csv"
    )

    rows = "\n".join(
        [
            (
                f"20240101 0001{i:02d};"
                f"2000;2001;1999;2000;0"
            )
            for i in range(30)
        ]
    )

    csv_path.write_text(rows)

    output_dir = (
        tmp_path
        / "boundaries"
    )

    monkeypatch.setattr(
        module,
        "DATA_ROOT",
        data_root,
    )

    monkeypatch.setattr(
        module,
        "BOUNDARY_DIR",
        output_dir,
    )

    monkeypatch.setattr(
        module,
        "TRAINING_YEARS",
        (2024,),
    )

    artifact = module.build_boundaries()

    assert (
        artifact.feature_name
        == "parkinson_volatility_20"
    )

    assert artifact.training_years == (
        2024,
    )

    assert (
        output_dir
        / "parkinson_volatility_20.json"
    ).exists()
