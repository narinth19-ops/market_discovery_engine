from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.builtin import (
    create_default_provider_registry,
)
from src.research.candidate.config import (
    CandidateDiscoveryConfig,
    CandidateDiscoveryConfigLoader,
)
from src.research.candidate.defaults import (
    create_discovery_candidate_source,
    create_static_candidate_source,
)
from src.research.candidate.dimension_provider import (
    CandidateDimension,
    CandidateDimensionProvider,
    StaticCandidateDimensionProvider,
)
from src.research.candidate.evaluator import (
    CandidateEvaluator,
    CandidateResult,
)
from src.research.candidate.factory import CandidateDiscoveryFactory
from src.research.candidate.filters import CandidateFilter
from src.research.candidate.generator import (
    Candidate,
    CandidateGenerator,
)
from src.research.candidate.ranking import CandidateRanker
from src.research.candidate.provider_registry import (
    CandidateDimensionProviderRegistry,
)
from src.research.candidate.provider_registry_bridge import (
    build_candidate_dimension_registry_from_providers,
)
from src.research.candidate.registry import CandidateDimensionRegistry
from src.research.candidate.runner import CandidateDiscoveryRunner
from src.research.candidate.source import (
    CandidateSource,
    DiscoveryCandidateSource,
    StaticCandidateSource,
)

__all__ = [
    "Candidate",
    "CandidateBuilder",
    "CandidateDimension",
    "CandidateDimensionProvider",
    "CandidateDimensionProviderRegistry",
    "StaticCandidateDimensionProvider",
    "CandidateDiscoveryConfig",
    "CandidateDiscoveryConfigLoader",
    "CandidateDiscoveryFactory",
    "CandidateDiscoveryRunner",
    "CandidateDimensionRegistry",
    "CandidateEvaluator",
    "CandidateFilter",
    "CandidateGenerator",
    "CandidateRanker",
    "CandidateResult",
    "CandidateSource",
    "DiscoveryCandidateSource",
    "StaticCandidateSource",
    "build_candidate_dimension_registry_from_providers",
    "create_default_provider_registry",
    "create_discovery_candidate_source",
    "create_static_candidate_source",
]
