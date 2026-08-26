from src.research.strategy.phase3b_closure_chain import (
    assemble_phase3b_closure_chain,
)


RESULT = (
    "sha256:"
    "cba99d0dd707cc1be5bcec177ee649fbb88984ffb390a02d558a67bac5e1be7f"
)

PATTERN = (
    "sha256:"
    "7e9c4c55bd555c1469cb996db852fe9e83d84f564f02d4cc03b752bc8205c785"
)

CLUSTER = (
    "sha256:"
    "2226165d68e15f2daaf2a9b70c9c47a8c781d20eef6ac865d9c21c45c65d09d4"
)


def test_closure_chain_is_deterministic() -> None:
    first = assemble_phase3b_closure_chain(
        phase3_batch_result_identity=RESULT,
        pattern_identity=PATTERN,
        cluster_identity=CLUSTER,
    )
    second = assemble_phase3b_closure_chain(
        phase3_batch_result_identity=RESULT,
        pattern_identity=PATTERN,
        cluster_identity=CLUSTER,
    )

    assert first == second
    assert first["phase3b_identity"].startswith("sha256:")
    assert first["closure_manifest_identity"].startswith("sha256:")


def test_closure_chain_binds_real_source_lineage() -> None:
    chain = assemble_phase3b_closure_chain(
        phase3_batch_result_identity=RESULT,
        pattern_identity=PATTERN,
        cluster_identity=CLUSTER,
    )

    assert chain["phase3_batch_result_identity"] == RESULT
    assert chain["pattern_identity"] == PATTERN
    assert chain["cluster_identity"] == CLUSTER


def test_pattern_mutation_changes_terminal_identity() -> None:
    first = assemble_phase3b_closure_chain(
        phase3_batch_result_identity=RESULT,
        pattern_identity=PATTERN,
        cluster_identity=CLUSTER,
    )
    second = assemble_phase3b_closure_chain(
        phase3_batch_result_identity=RESULT,
        pattern_identity="sha256:" + "a" * 64,
        cluster_identity=CLUSTER,
    )

    assert first["phase3b_identity"] != second["phase3b_identity"]
    assert (
        first["closure_manifest_identity"]
        != second["closure_manifest_identity"]
    )
