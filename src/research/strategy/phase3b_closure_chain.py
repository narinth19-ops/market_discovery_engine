from __future__ import annotations

from .phase3b_canonical_pattern_analysis_identity import (
    compute_phase3b_canonical_pattern_analysis_identity,
)
from .phase3b_cluster_analysis_identity import (
    compute_phase3b_cluster_analysis_identity,
)
from .phase3b_stability_analysis_identity import (
    compute_phase3b_stability_analysis_identity,
)
from .phase3b_survival_analysis_identity import (
    compute_phase3b_survival_analysis_identity,
)
from .phase3b_evidence_assembly_identity import (
    compute_phase3b_evidence_assembly_identity,
)
from .phase3b_evidence_package_identity import (
    compute_phase3b_evidence_package_identity,
)
from .phase3b_release_identity import (
    compute_phase3b_release_identity,
)
from .phase3b_release_package_identity import (
    compute_phase3b_release_package_identity,
)
from .phase3b_release_chain_identity import (
    compute_phase3b_release_chain_identity,
)
from .phase3b_publication_identity import (
    compute_phase3b_publication_identity,
)
from .phase3b_publication_package_identity import (
    compute_phase3b_publication_package_identity,
)
from .phase3b_publication_attestation_identity import (
    compute_phase3b_publication_attestation_identity,
)
from .phase3b_release_verification_identity import (
    compute_phase3b_release_verification_identity,
)
from .phase3b_attestation_closure_identity import (
    compute_phase3b_attestation_closure_identity,
)
from .phase3b_identity import (
    compute_phase3b_identity,
)
from .phase3b_closure_manifest_identity import (
    compute_phase3b_closure_manifest_identity,
)


def assemble_phase3b_closure_chain(
    *,
    phase3_batch_result_identity: str,
    pattern_identity: str,
    cluster_identity: str,
) -> dict[str, str]:
    canonical_analysis_identity = (
        compute_phase3b_canonical_pattern_analysis_identity(
            phase3_batch_result_identity=phase3_batch_result_identity,
            pattern_identity=pattern_identity,
            cluster_identity=cluster_identity,
        )
    )

    cluster_analysis_identity = (
        compute_phase3b_cluster_analysis_identity(
            pattern_analysis_identity=canonical_analysis_identity,
        )
    )

    stability_analysis_identity = (
        compute_phase3b_stability_analysis_identity(
            cluster_analysis_identity=cluster_analysis_identity,
        )
    )

    survival_analysis_identity = (
        compute_phase3b_survival_analysis_identity(
            stability_analysis_identity=stability_analysis_identity,
        )
    )

    evidence_assembly_identity = (
        compute_phase3b_evidence_assembly_identity(
            execution_identity=phase3_batch_result_identity,
            canonical_pattern_identity=canonical_analysis_identity,
            cluster_identity=cluster_analysis_identity,
            stability_identity=stability_analysis_identity,
            survival_identity=survival_analysis_identity,
        )
    )

    evidence_package_identity = (
        compute_phase3b_evidence_package_identity(
            evidence_assembly_identity=evidence_assembly_identity,
        )
    )

    release_identity = compute_phase3b_release_identity(
        evidence_package_identity=evidence_package_identity,
    )

    release_package_identity = (
        compute_phase3b_release_package_identity(
            release_identity=release_identity,
        )
    )

    release_chain_identity = (
        compute_phase3b_release_chain_identity(
            release_package_identity=release_package_identity,
        )
    )

    publication_identity = compute_phase3b_publication_identity(
        release_chain_identity=release_chain_identity,
    )

    publication_package_identity = (
        compute_phase3b_publication_package_identity(
            publication_identity=publication_identity,
        )
    )

    publication_attestation_identity = (
        compute_phase3b_publication_attestation_identity(
            publication_package_identity=publication_package_identity,
        )
    )

    release_verification_identity = (
        compute_phase3b_release_verification_identity(
            publication_attestation_identity=(
                publication_attestation_identity
            ),
        )
    )

    attestation_closure_identity = (
        compute_phase3b_attestation_closure_identity(
            release_verification_identity=(
                release_verification_identity
            ),
        )
    )

    phase3b_identity = compute_phase3b_identity(
        attestation_closure_identity=attestation_closure_identity,
    )

    closure_manifest_identity = (
        compute_phase3b_closure_manifest_identity(
            phase3b_identity=phase3b_identity,
        )
    )

    return {
        "phase3_batch_result_identity": phase3_batch_result_identity,
        "pattern_identity": pattern_identity,
        "cluster_identity": cluster_identity,
        "canonical_analysis_identity": canonical_analysis_identity,
        "cluster_analysis_identity": cluster_analysis_identity,
        "stability_analysis_identity": stability_analysis_identity,
        "survival_analysis_identity": survival_analysis_identity,
        "evidence_assembly_identity": evidence_assembly_identity,
        "evidence_package_identity": evidence_package_identity,
        "release_identity": release_identity,
        "release_package_identity": release_package_identity,
        "release_chain_identity": release_chain_identity,
        "publication_identity": publication_identity,
        "publication_package_identity": publication_package_identity,
        "publication_attestation_identity": (
            publication_attestation_identity
        ),
        "release_verification_identity": release_verification_identity,
        "attestation_closure_identity": attestation_closure_identity,
        "phase3b_identity": phase3b_identity,
        "closure_manifest_identity": closure_manifest_identity,
    }
