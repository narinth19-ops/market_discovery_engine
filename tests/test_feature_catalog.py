from src.features.catalog import FeatureCatalog


def test_feature_catalog_list_features():
    catalog = FeatureCatalog()

    features = catalog.list_features()

    assert "returns" in features
    assert "true_range" in features
    assert "atr" in features


def test_feature_catalog_metadata():
    catalog = FeatureCatalog()

    metadata = catalog.metadata("returns")

    assert metadata["name"] == "returns"
    assert metadata["inputs"] == ["close"]
    assert metadata["outputs"] == ["return", "log_return"]


def test_feature_catalog_inputs_outputs():
    catalog = FeatureCatalog()

    assert catalog.inputs("atr") == ["high", "low", "close"]
    assert catalog.outputs("atr") == ["atr_14"]


def test_feature_catalog_describe_all():
    catalog = FeatureCatalog()

    all_metadata = catalog.describe_all()

    assert len(all_metadata) >= 3
    assert all("name" in item for item in all_metadata)
