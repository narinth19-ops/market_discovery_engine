from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.research.candidate import (
    CandidateBuilder,
    CandidateDiscoveryConfigLoader,
    CandidateGenerator,
    DiscoveryCandidateSource,
    StaticCandidateDimensionProvider,
)

CONFIG_PATH = PROJECT_ROOT / "configs/research/candidate_discovery.yaml"


def build_candidate_source(config_path: Path = CONFIG_PATH) -> DiscoveryCandidateSource:
    config = CandidateDiscoveryConfigLoader().load(config_path)

    provider = StaticCandidateDimensionProvider(config.dimensions)

    builder = CandidateBuilder(
        registry=provider,
        generator=CandidateGenerator(),
    )

    return DiscoveryCandidateSource(
        builder=builder,
        include_single_dimension=config.include_single_dimension,
        max_depth=config.max_depth,
    )


def main() -> None:
    candidate_source = build_candidate_source()
    candidates = candidate_source.get_candidates()

    print(f"Loaded {len(candidates)} candidates")
    print()

    for candidate in candidates:
        print(candidate.name)


if __name__ == "__main__":
    main()
