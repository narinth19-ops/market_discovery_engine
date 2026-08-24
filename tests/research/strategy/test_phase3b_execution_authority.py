from __future__ import annotations

import hashlib
import json

import pytest


RUN_MANIFEST_IDENTITY = (
    "sha256:f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7"
)
PROTOCOL_IDENTITY = (
    "sha256:4f3222f3f3b0cd4dc50082d47f1ff2b49eaf0db020196612ff5047615ae2834f"
)
COST_GRID_IDENTITY = (
    "sha256:88c6fb943a11f8c2b0565b99f74c26a8ed2a6140cc8b88452b4d9f7c39a2425c"
)
METRIC_IDENTITY = (
    "sha256:a7e35be2bdfdb8992489819de72bf4942274676722eef2a9f419dc4634d871b2"
)
SEGMENTATION_IDENTITY = (
    "sha256:e4fb074fe65a9d5bd7c52de3e736ae8850e73215e1a260f83b1a773d6763e908"
)
CLASSIFICATION_IDENTITY = (
    "sha256:9d050595683df1b6de980c193c40408d931f9013041067f1ee4abd61972fb5cd"
)

CODE_AUTHORITY = "f734b94300ac911aaa599ceed0c70c32619f8c58"
LAUNCHER_IDENTITY = (
    "sha256:ce0afe8984466eb1100d372c6ab8621d91f7f9d8cb6f871dfe0c29be22befcbe"
)
RUNNER_IDENTITY = (
    "sha256:48149c7be7306af512db95f742c76b5584bf0354c05ddf0989d28ee52eb78952"
)


def _canonical_identity(preimage: dict[str, object]) -> str:
    encoded = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_invocation_authority_is_reproducible_from_explicit_preimage() -> None:
    from src.research.strategy.phase3b_execution_authority import (
        issue_phase3b_invocation_authority,
    )

    authority = issue_phase3b_invocation_authority(
        repository_authority_commit=CODE_AUTHORITY,
        launcher_identity=LAUNCHER_IDENTITY,
        runner_identity=RUNNER_IDENTITY,
        phase_3_run_manifest_identity=RUN_MANIFEST_IDENTITY,
    )

    assert authority.preimage == {
        "authority_version": 2,
        "launcher_identity": LAUNCHER_IDENTITY,
        "phase_3_run_manifest_identity": RUN_MANIFEST_IDENTITY,
        "repository_authority_commit": CODE_AUTHORITY,
        "runner_identity": RUNNER_IDENTITY,
    }
    assert authority.identity == _canonical_identity(authority.preimage)


def test_execution_attempt_is_reproducible_and_binds_all_frozen_authorities() -> None:
    from src.research.strategy.phase3b_execution_authority import (
        issue_phase3b_execution_attempt,
        issue_phase3b_invocation_authority,
    )

    invocation = issue_phase3b_invocation_authority(
        repository_authority_commit=CODE_AUTHORITY,
        launcher_identity=LAUNCHER_IDENTITY,
        runner_identity=RUNNER_IDENTITY,
        phase_3_run_manifest_identity=RUN_MANIFEST_IDENTITY,
    )

    attempt = issue_phase3b_execution_attempt(
        invocation_authority_identity=invocation.identity,
        repository_authority_commit=CODE_AUTHORITY,
        phase_3_run_manifest_identity=RUN_MANIFEST_IDENTITY,
        phase_3_protocol_identity=PROTOCOL_IDENTITY,
        cost_grid_identity=COST_GRID_IDENTITY,
        robustness_metric_contract_identity=METRIC_IDENTITY,
        segmentation_contract_identity=SEGMENTATION_IDENTITY,
        classification_contract_identity=CLASSIFICATION_IDENTITY,
    )

    assert attempt.preimage == {
        "attempt_version": 2,
        "classification_contract_identity": CLASSIFICATION_IDENTITY,
        "cost_grid_identity": COST_GRID_IDENTITY,
        "invocation_authority_identity": invocation.identity,
        "phase_3_protocol_identity": PROTOCOL_IDENTITY,
        "phase_3_run_manifest_identity": RUN_MANIFEST_IDENTITY,
        "repository_authority_commit": CODE_AUTHORITY,
        "robustness_metric_contract_identity": METRIC_IDENTITY,
        "segmentation_contract_identity": SEGMENTATION_IDENTITY,
    }
    assert attempt.identity == _canonical_identity(attempt.preimage)


@pytest.mark.parametrize(
    "bad_identity",
    [
        "",
        "sha256:" + ("A" * 64),
        "sha256:" + ("0" * 63),
        "not-an-identity",
    ],
)
def test_authority_issuance_fails_closed_on_noncanonical_identity(
    bad_identity: str,
) -> None:
    from src.research.strategy.phase3b_execution_authority import (
        issue_phase3b_invocation_authority,
    )

    with pytest.raises(ValueError):
        issue_phase3b_invocation_authority(
            repository_authority_commit=CODE_AUTHORITY,
            launcher_identity=bad_identity,
            runner_identity=RUNNER_IDENTITY,
            phase_3_run_manifest_identity=RUN_MANIFEST_IDENTITY,
        )


def test_authority_issuance_rejects_noncanonical_repository_commit() -> None:
    from src.research.strategy.phase3b_execution_authority import (
        issue_phase3b_invocation_authority,
    )

    with pytest.raises(ValueError):
        issue_phase3b_invocation_authority(
            repository_authority_commit="f734b94",
            launcher_identity=LAUNCHER_IDENTITY,
            runner_identity=RUNNER_IDENTITY,
            phase_3_run_manifest_identity=RUN_MANIFEST_IDENTITY,
        )
