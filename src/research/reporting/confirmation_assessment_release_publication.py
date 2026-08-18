from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_RELEASE_PUBLICATION_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_assessment_release_publication_identity(
    *,
    promotion: str,
    execution: str,
    authority: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_release_publication_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_RELEASE_PUBLICATION_IDENTITY_CONTRACT_VERSION
            ),
            "promotion": promotion,
            "execution": execution,
            "authority": authority,
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublication:
    promotion: str
    execution: str
    authority: str
    publication_identity: str

    def __init__(
        self,
        *,
        promotion: str,
        execution: str,
        authority: str,
        publication_identity: str | None = None,
    ) -> None:
        if not isinstance(promotion, str):
            raise TypeError(
                "promotion must be str"
            )

        if not isinstance(execution, str):
            raise TypeError(
                "execution must be str"
            )

        if not isinstance(authority, str):
            raise TypeError(
                "authority must be str"
            )

        object.__setattr__(
            self,
            "promotion",
            promotion,
        )

        object.__setattr__(
            self,
            "execution",
            execution,
        )

        object.__setattr__(
            self,
            "authority",
            authority,
        )

        if publication_identity is not None:
            object.__setattr__(
                self,
                "publication_identity",
                publication_identity,
            )
        else:
            object.__setattr__(
                self,
                "publication_identity",
                compute_confirmation_assessment_release_publication_identity(
                    promotion=promotion,
                    execution=execution,
                    authority=authority,
                ),
            )
