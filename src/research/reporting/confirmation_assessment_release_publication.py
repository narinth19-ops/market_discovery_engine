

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

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)

from .confirmation_assessment_release_publication_artifact_release import (
    ConfirmationAssessmentReleasePublicationArtifactRelease,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublication:

    artifact_release: ConfirmationAssessmentReleasePublicationArtifactRelease

    def __post_init__(self) -> None:
        if not isinstance(
            self.artifact_release,
            ConfirmationAssessmentReleasePublicationArtifactRelease,
        ):
            raise TypeError(
                "artifact_release must be ConfirmationAssessmentReleasePublicationArtifactRelease"
            )

        object.__setattr__(
            self,
            "artifact_release",
            self.artifact_release,
        )
