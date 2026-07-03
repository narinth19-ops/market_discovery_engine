from __future__ import annotations

from src.features.base import Feature
from src.features.registry import create_feature, list_features


class FeatureCatalog:
    def list_features(self) -> list[str]:
        return list_features()

    def get(self, name: str) -> Feature:
        return create_feature(name)

    def inputs(self, name: str) -> list[str]:
        return self.get(name).inputs

    def outputs(self, name: str) -> list[str]:
        return self.get(name).outputs

    def description(self, name: str) -> str:
        return self.get(name).description

    def metadata(self, name: str) -> dict:
        feature = self.get(name)

        return {
            "name": feature.name,
            "inputs": feature.inputs,
            "outputs": feature.outputs,
            "description": feature.description,
        }

    def describe_all(self) -> list[dict]:
        return [
            self.metadata(name)
            for name in self.list_features()
        ]
