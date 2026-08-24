from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import TypeAlias

ParameterValue: TypeAlias = (
    str
    | int
    | float
    | bool
    | None
    | tuple[float, ...]
)
Parameters: TypeAlias = tuple[
    tuple[str, ParameterValue],
    ...,
]

PROTOCOL_VERSION = "ADR0005_D37_V1"
HOLM_THRESHOLD_COUNT = 374
MINIMUM_REPLICATIONS_PER_DESIGN = 74_800_000
_NULL_TARGET = "conditional_supported_month_mean_zero"
_CALENDAR_LENGTH = 36


@dataclass(frozen=True)
class MandatoryDesign:
    design_id: str
    protocol_version: str
    dgp_family: str
    dgp_parameter_set: str
    dgp_parameters: Parameters
    support_family: str
    support_parameters: Parameters
    supported_month_count: int
    dependence_model: str
    dependence_parameters: Parameters
    heteroskedasticity_model: str
    seasonality_model: str
    null_target: str
    calendar_length: int
    mandatory_status: str
    replication_rule: str
    design_identity: str

    def scientific_facts(self) -> tuple[object, ...]:
        return (
            self.protocol_version,
            self.dgp_family,
            self.dgp_parameter_set,
            self.dgp_parameters,
            self.support_family,
            self.support_parameters,
            self.supported_month_count,
            self.dependence_model,
            self.dependence_parameters,
            self.heteroskedasticity_model,
            self.seasonality_model,
            self.null_target,
            self.calendar_length,
            self.mandatory_status,
            self.replication_rule,
        )


@dataclass(frozen=True)
class _DgpVariant:
    family: str
    variant: int
    parameters: Parameters
    dependence_model: str
    dependence_parameters: Parameters = ()
    heteroskedasticity_model: str = "NONE"
    seasonality_model: str = "NONE"


@dataclass(frozen=True)
class _SupportVariant:
    family: str
    variant: int
    supported_month_count: int
    parameters: Parameters


def _parameters(
    **values: ParameterValue,
) -> Parameters:
    return tuple(sorted(values.items()))


_DGP_VARIANTS = (
    _DgpVariant(
        "N1", 1,
        _parameters(distribution="standard_gaussian"),
        "INDEPENDENT",
    ),
    _DgpVariant(
        "N2", 1,
        _parameters(
            distribution="centered_standardized_lognormal",
            gaussian_mean=0.0,
            gaussian_std=1.0,
        ),
        "INDEPENDENT",
    ),
    _DgpVariant(
        "N3", 1,
        _parameters(
            distribution="centered_standardized_student_t",
            degrees_of_freedom=5,
        ),
        "INDEPENDENT",
    ),
    *(
        _DgpVariant(
            "N4", index,
            _parameters(distribution="gaussian_ar1"),
            "AR1",
            _parameters(rho=rho),
        )
        for index, rho in enumerate(
            (0.25, 0.5, 0.7),
            start=1,
        )
    ),
    *(
        _DgpVariant(
            "N5", index,
            _parameters(distribution="gaussian_ar1"),
            "AR1",
            _parameters(rho=rho),
        )
        for index, rho in enumerate(
            (-0.5, -0.25),
            start=1,
        )
    ),
    _DgpVariant(
        "N6", 1,
        _parameters(
            distribution="gaussian_ma2",
            coefficients=(0.5, 0.25),
        ),
        "MA2",
        _parameters(coefficients=(0.5, 0.25)),
    ),
    _DgpVariant(
        "N6", 2,
        _parameters(
            distribution="gaussian_ma2",
            coefficients=(-0.5, 0.25),
        ),
        "MA2",
        _parameters(coefficients=(-0.5, 0.25)),
    ),
    _DgpVariant(
        "N7", 1,
        _parameters(
            distribution="gaussian",
            alternating_standard_deviations=(0.75, 1.25),
        ),
        "INDEPENDENT",
        heteroskedasticity_model="ALTERNATING_0_75_1_25",
    ),
    _DgpVariant(
        "N8", 1,
        _parameters(
            distribution="gaussian_innovation_garch11",
            omega=0.05,
            alpha=0.10,
            beta=0.85,
        ),
        "GARCH11",
        _parameters(
            omega=0.05,
            alpha=0.10,
            beta=0.85,
        ),
        heteroskedasticity_model="GARCH11_0_05_0_10_0_85",
    ),
    _DgpVariant(
        "N9", 1,
        _parameters(
            distribution="gaussian",
            standard_deviation_cycle=(
                0.75, 0.90, 1.10, 1.25,
                1.15, 0.95, 0.80, 0.85,
                1.05, 1.20, 1.10, 0.90,
            ),
        ),
        "INDEPENDENT",
        heteroskedasticity_model="DETERMINISTIC_SEASONAL_VARIANCE",
        seasonality_model="FROZEN_12_MONTH_STD_CYCLE",
    ),
    _DgpVariant(
        "N10", 1,
        _parameters(
            distribution="latent_state_conditional_gaussian",
            latent_rho=0.5,
            variance_link="exp(0.5*state)",
        ),
        "LATENT_AR1",
        _parameters(latent_rho=0.5),
        heteroskedasticity_model="LATENT_STATE_VARIANCE",
    ),
    _DgpVariant(
        "N11", 1,
        _parameters(
            distribution="scaled_standard_gaussian",
            scale=1e-6,
        ),
        "INDEPENDENT",
        heteroskedasticity_model="NEAR_DEGENERATE_POSITIVE_VARIANCE",
    ),
    _DgpVariant(
        "N12", 1,
        _parameters(
            distribution="centered_gaussian_mixture",
            weights=(0.95, 0.05),
            standard_deviations=(1.0, 5.0),
        ),
        "INDEPENDENT",
    ),
    _DgpVariant(
        "N13", 1,
        _parameters(
            distribution="centered_exponential_ma1",
            coefficient=0.5,
        ),
        "MA1",
        _parameters(coefficient=0.5),
    ),
    _DgpVariant(
        "N14", 1,
        _parameters(
            distribution="gaussian",
            standard_deviation_start=0.5,
            standard_deviation_end=1.5,
            variance_schedule="linear_over_36_months",
        ),
        "INDEPENDENT",
        heteroskedasticity_model="LINEAR_STD_0_5_TO_1_5",
    ),
)


def _support_variants() -> tuple[_SupportVariant, ...]:
    variants = [
        _SupportVariant(
            "S1", 1, 36,
            _parameters(layout="all_months"),
        )
    ]

    for count in range(24, 36):
        variants.extend(
            (
                _SupportVariant(
                    "S2", 1, count,
                    _parameters(
                        layout="regular",
                        index_rule="1+floor(j*36/n)",
                    ),
                ),
                _SupportVariant(
                    "S3", 1, count,
                    _parameters(
                        layout="split_beginning_end_clusters",
                        beginning_count=(count + 1) // 2,
                        ending_count=count // 2,
                    ),
                ),
                *(
                    _SupportVariant(
                        "S4", index, count,
                        _parameters(
                            layout="exact_count_markov",
                            persistence=persistence,
                        ),
                    )
                    for index, persistence in enumerate(
                        (0.25, 0.5, 0.75),
                        start=1,
                    )
                ),
                _SupportVariant(
                    "S5", 1, count,
                    _parameters(
                        layout="seasonal_weighted_exact_count",
                        month_weights=(
                            2.0, 1.0, 1.0, 2.0,
                            1.0, 1.0, 2.0, 1.0,
                            1.0, 2.0, 1.0, 1.0,
                        ),
                    ),
                ),
                _SupportVariant(
                    "S6", 1, count,
                    _parameters(
                        layout="latent_ar_state_exact_count",
                        latent_rho=0.5,
                        selection="largest_state_values",
                    ),
                ),
                _SupportVariant(
                    "S7", 1, count,
                    _parameters(
                        layout="variance_correlated_exact_count",
                        selection="largest_absolute_latent_state",
                    ),
                ),
                _SupportVariant(
                    "S8", 1, count,
                    _parameters(
                        layout="centered_consecutive_cluster",
                    ),
                ),
            )
        )

    variants.extend(
        (
            _SupportVariant(
                "S9", 1, 24,
                _parameters(layout="beginning_24"),
            ),
            _SupportVariant(
                "S9", 2, 24,
                _parameters(layout="ending_24"),
            ),
            _SupportVariant(
                "S9", 3, 24,
                _parameters(
                    layout="split_12_beginning_12_end",
                ),
            ),
        )
    )

    return tuple(
        sorted(
            variants,
            key=lambda item: (
                int(item.family[1:]),
                item.supported_month_count,
                item.variant,
            ),
        )
    )


_SUPPORT_VARIANTS = _support_variants()


def compute_design_identity(
    design: MandatoryDesign,
) -> str:
    encoded = json.dumps(
        design.scientific_facts(),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _build_design(
    dgp: _DgpVariant,
    support: _SupportVariant,
) -> MandatoryDesign:
    design_id = (
        "d37v1-"
        f"n{int(dgp.family[1:]):02d}-"
        f"p{dgp.variant:02d}-"
        f"s{int(support.family[1:]):02d}-"
        f"c{support.supported_month_count:02d}-"
        f"v{support.variant:02d}"
    )
    provisional = MandatoryDesign(
        design_id=design_id,
        protocol_version=PROTOCOL_VERSION,
        dgp_family=dgp.family,
        dgp_parameter_set=(
            f"{dgp.family}-P{dgp.variant:02d}"
        ),
        dgp_parameters=dgp.parameters,
        support_family=support.family,
        support_parameters=support.parameters,
        supported_month_count=support.supported_month_count,
        dependence_model=dgp.dependence_model,
        dependence_parameters=dgp.dependence_parameters,
        heteroskedasticity_model=dgp.heteroskedasticity_model,
        seasonality_model=dgp.seasonality_model,
        null_target=_NULL_TARGET,
        calendar_length=_CALENDAR_LENGTH,
        mandatory_status="MANDATORY",
        replication_rule="MINIMUM_74800000",
        design_identity="",
    )
    return MandatoryDesign(
        **{
            **vars(provisional),
            "design_identity": compute_design_identity(
                provisional
            ),
        }
    )


def _mandatory_designs() -> tuple[MandatoryDesign, ...]:
    designs: list[MandatoryDesign] = []
    for dgp in _DGP_VARIANTS:
        compatible_supports = (
            tuple(
                support
                for support in _SUPPORT_VARIANTS
                if support.family == "S6"
            )
            if dgp.family == "N10"
            else _SUPPORT_VARIANTS
        )
        designs.extend(
            _build_design(dgp, support)
            for support in compatible_supports
        )

    return tuple(
        sorted(
            designs,
            key=lambda design: design.design_id,
        )
    )


MANDATORY_DESIGNS = _mandatory_designs()
MANDATORY_CELL_COUNT = (
    len(MANDATORY_DESIGNS)
    * HOLM_THRESHOLD_COUNT
)
SIMULTANEOUS_CONFIDENCE_LEVEL = (
    1.0 - 0.01 / MANDATORY_CELL_COUNT
)


def _sentinel_id(
    *,
    dgp_family: str,
    support_family: str,
    supported_count: int,
    dgp_variant: int = 1,
    support_variant: int = 1,
) -> str:
    for design in MANDATORY_DESIGNS:
        if (
            design.dgp_family == dgp_family
            and design.dgp_parameter_set
            == f"{dgp_family}-P{dgp_variant:02d}"
            and design.support_family == support_family
            and design.supported_month_count == supported_count
            and design.design_id.endswith(
                f"v{support_variant:02d}"
            )
        ):
            return design.design_id
    raise RuntimeError(
        "sentinel design is absent from mandatory manifest"
    )


SENTINEL_DESIGN_IDS = (
    _sentinel_id(
        dgp_family="N1",
        support_family="S1",
        supported_count=36,
    ),
    _sentinel_id(
        dgp_family="N4",
        dgp_variant=3,
        support_family="S2",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N5",
        dgp_variant=1,
        support_family="S2",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N3",
        support_family="S2",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N7",
        support_family="S2",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N8",
        support_family="S2",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N1",
        support_family="S3",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N1",
        support_family="S9",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N10",
        support_family="S6",
        supported_count=24,
    ),
    _sentinel_id(
        dgp_family="N11",
        support_family="S2",
        supported_count=24,
    ),
)
