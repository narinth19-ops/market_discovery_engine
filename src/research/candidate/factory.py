from __future__ import annotations

from pathlib import Path

from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.config import CandidateDiscoveryConfigLoader
from src.research.candidate.evaluator import CandidateEvaluator
from src.research.candidate.generator import CandidateGenerator
from src.research.candidate.ranking import CandidateRanker
from src.research.candidate.registry import CandidateDimensionRegistry
from src.research.candidate.runner import CandidateDiscoveryRunner


class CandidateDiscoveryFactory:
    def create_from_config(
        self,
        path: str | Path,
    ) -> CandidateDiscoveryRunner:
        config = CandidateDiscoveryConfigLoader().load(path)

        registry = CandidateDimensionRegistry()

        for name, values in config.dimensions.items():
            registry.register(name, values)

        return CandidateDiscoveryRunner(
            builder=CandidateBuilder(
                registry=registry,
                generator=CandidateGenerator(),
            ),
            evaluator=CandidateEvaluator(),
            ranker=CandidateRanker(),
        )
