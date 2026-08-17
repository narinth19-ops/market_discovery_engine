from __future__ import annotations

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_REGISTRY_IDENTITY_CONTRACT_VERSION = 1


def _ordered_unique(
    values: tuple[str, ...],
) -> list[str]:
    if len(set(values)) != len(values):
        raise ValueError(
            "duplicate assessment identity"
        )

    return sorted(
        values,
        key=lambda value: value.encode("utf-8"),
    )


def compute_confirmation_assessment_registry_identity(
    assessment_identities: tuple[str, ...],
) -> str:
    ordered = _ordered_unique(
        assessment_identities
    )

    return compute_research_run_id(
        {
            "confirmation_assessment_registry_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_REGISTRY_IDENTITY_CONTRACT_VERSION
            ),
            "assessment_identities": ordered,
        }
    )


class ConfirmationAssessmentRegistry:
    def __init__(
        self,
        *,
        assessment_identities: tuple[str, ...],
    ) -> None:
        self.assessment_identities = (
            tuple(
                _ordered_unique(
                    assessment_identities
                )
            )
        )

        self.registry_identity = (
            compute_confirmation_assessment_registry_identity(
                self.assessment_identities
            )
        )


def verify_confirmation_assessment_registry(
    registry: ConfirmationAssessmentRegistry,
) -> ConfirmationAssessmentRegistry:
    if not isinstance(
        registry,
        ConfirmationAssessmentRegistry,
    ):
        raise ValueError(
            "invalid confirmation assessment registry"
        )

    expected = (
        compute_confirmation_assessment_registry_identity(
            registry.assessment_identities
        )
    )

    if expected != registry.registry_identity:
        raise ValueError(
            "confirmation assessment registry identity mismatch"
        )

    return registry
