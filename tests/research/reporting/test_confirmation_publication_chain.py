import importlib


MODULE = (
    "src.research.reporting.confirmation_publication_chain"
)


def test_confirmation_publication_chain_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationPublicationChain",
    )


def test_confirmation_publication_chain_binds_publication_inputs() -> None:
    module = importlib.import_module(MODULE)

    chain = module.ConfirmationPublicationChain(
        publication_bridge_identity="sha256:" + "1" * 64,
        release_package_identity="sha256:" + "2" * 64,
        release_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert chain.publication_bridge_identity == (
        "sha256:" + "1" * 64
    )

    assert chain.release_package_identity == (
        "sha256:" + "2" * 64
    )

    assert chain.release_chain_identity == (
        "sha256:" + "3" * 64
    )

    assert chain.release_identity == (
        "sha256:" + "4" * 64
    )

    assert chain.publication_identity == (
        "sha256:" + "5" * 64
    )

    assert chain.result_identity == (
        "sha256:" + "6" * 64
    )


def test_confirmation_publication_chain_identity_changes_when_publication_bridge_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationChain(
        publication_bridge_identity="sha256:" + "1" * 64,
        release_package_identity="sha256:" + "2" * 64,
        release_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    changed = module.ConfirmationPublicationChain(
        publication_bridge_identity="sha256:" + "9" * 64,
        release_package_identity="sha256:" + "2" * 64,
        release_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert (
        first.chain_identity
        != changed.chain_identity
    )


def test_confirmation_publication_chain_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationChain(
        publication_bridge_identity="sha256:" + "1" * 64,
        release_package_identity="sha256:" + "2" * 64,
        release_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    second = module.ConfirmationPublicationChain(
        publication_bridge_identity="sha256:" + "1" * 64,
        release_package_identity="sha256:" + "2" * 64,
        release_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert (
        first.chain_identity
        == second.chain_identity
    )


def test_confirmation_publication_chain_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    import pytest

    with pytest.raises(ValueError):
        module.ConfirmationPublicationChain(
            publication_bridge_identity="invalid",
            release_package_identity="sha256:" + "2" * 64,
            release_chain_identity="sha256:" + "3" * 64,
            release_identity="sha256:" + "4" * 64,
            publication_identity="sha256:" + "5" * 64,
            result_identity="sha256:" + "6" * 64,
        )
