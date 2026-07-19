from __future__ import annotations

from src.research.candidate.builtin import (
    create_default_provider_registry,
)
from pathlib import Path

from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.readiness.cache_check import (
    ObservationCacheReadinessCheck,
)
from src.research.readiness.walk_forward_check import (
    WalkForwardReadinessCheck,
)
from src.research.readiness.statistical_validation_check import (
    StatisticalValidationReadinessCheck,
)
from src.research.readiness.discovery_check import (
    DiscoveryExecutionReadinessCheck,
)
from src.research.statistics.p_value import (
    OneSampleEdgeTest,
)
from src.research.statistics.effect_size import (
    OneSampleEffectSize,
)
from src.research.statistics.statistical_power import (
    StatisticalPowerMethod,
)
from src.research.statistics.benjamini_hochberg import (
    BenjaminiHochbergCorrection,
)
from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)
from src.research.walk_forward.quantile_state import (
    WalkForwardQuantileState,
)
from src.research.readiness.factory import (
    build_run_config_readiness_check,
)
from src.research.readiness.config_check import (
    DiscoveryConfigReadinessCheck,
)
from src.research.readiness.candidate_check import (
    CandidateRegistryReadinessCheck,
)
from src.research.market_properties.loader import (
    load_market_property_registry,
)
from src.research.readiness.market_property_check import (
    MarketPropertyRegistryReadinessCheck,
)
from src.research.readiness.runner import (
    DiscoveryReadinessRunner,
)
from src.research.readiness.static_check import (
    StaticReadinessCheck,
)

from src.research.readiness.edge_stability_check import (
    EdgeStabilityReadinessCheck,
)
from src.research.robustness.edge_stability import (
    EdgeStabilityValidator,
)
from src.research.reporting.edge_stability_report import (
    EdgeStabilityReport,
)


CONFIG_PATH = (
    "configs/research/candidate_discovery.yaml"
)


def run_discovery_readiness():
    config = CandidateDiscoveryConfigLoader().load(
        CONFIG_PATH,
    )

    registry = create_default_provider_registry()

    config_result = (
        DiscoveryConfigReadinessCheck()
        .validate(
            config=config,
            available_dimensions=(
                registry.get_dimensions()
            ),
        )
    )

    candidate_result = (
        CandidateRegistryReadinessCheck()
        .validate(
            provider_registry=registry,
            required_dimensions=tuple(
                config.dimensions
            ),
        )
    )

    cache_repository = ObservationCacheRepository(
        Path(
            "data/cache/observations"
        ),
    )

    cache_result = (
        ObservationCacheReadinessCheck()
        .validate(
            repository=cache_repository,
            required_years=tuple(
                range(2015, 2027)
            ),
            required_columns=(
                "timestamp",
                "outcome_value",
            ),
        )
    )

    walk_forward_result = (
        WalkForwardReadinessCheck()
        .validate(
            available_columns=(
                "timestamp",
                "outcome_value",
                "atr",
            ),
            walk_forward_class=IncrementalWalkForward,
            quantile_state_class=WalkForwardQuantileState,
        )
    )

    statistical_validation_result = (
        StatisticalValidationReadinessCheck()
        .validate(
            available_columns={
                "candidate",
                "mean_r",
                "p_value",
            },
            edge_test_class=OneSampleEdgeTest,
            effect_size_class=OneSampleEffectSize,
            statistical_power_class=StatisticalPowerMethod,
            fdr_class=BenjaminiHochbergCorrection,
        )
    )

    market_property_registry = (
        load_market_property_registry(
            Path(
                "results/validated_market_properties_registry.csv"
            ),
        )
    )

    market_property_result = (
        MarketPropertyRegistryReadinessCheck()
        .validate(
            registry=market_property_registry,
        )
    )

    edge_stability_result = (
        EdgeStabilityReadinessCheck()
        .validate(
            validator_class=(
                EdgeStabilityValidator
            ),
            report_class=(
                EdgeStabilityReport
            ),
        )
    )

    discovery_execution_check = (
        DiscoveryExecutionReadinessCheck(
            discovery_script_path=Path(
                "scripts/run_candidate_discovery.py"
            ),
            config_path=Path(
                "configs/research/candidate_discovery.yaml"
            ),
        )
    )

    run_config_check = (
        build_run_config_readiness_check(
            CONFIG_PATH,
            partial_forward_years={
                2026,
            },
        )
    )

    return DiscoveryReadinessRunner(
        checks=[
            StaticReadinessCheck(
                config_result,
            ),
            StaticReadinessCheck(
                candidate_result,
            ),
            StaticReadinessCheck(
                cache_result,
            ),
            StaticReadinessCheck(
                walk_forward_result,
            ),
            StaticReadinessCheck(
                statistical_validation_result,
            ),
            StaticReadinessCheck(
                market_property_result,
            ),
            StaticReadinessCheck(
                edge_stability_result,
            ),
            discovery_execution_check,
            run_config_check,
        ]
    ).run()
