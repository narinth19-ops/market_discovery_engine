from datetime import datetime, timezone

import scripts.download_xauusd_history as runner


def test_build_download_components(
    monkeypatch,
):
    received = {}

    class FakeDownloader:
        def __init__(self, **kwargs):
            received.update(kwargs)

        def run(self, **kwargs):
            received["run_kwargs"] = kwargs

    monkeypatch.setattr(
        runner,
        "ResumableHistoricalDownload",
        FakeDownloader,
    )

    result = runner.build_downloader()

    assert isinstance(
        result,
        FakeDownloader,
    )

    assert (
        "checkpoint_store"
        in received
    )

    assert (
        "pipeline"
        in received
    )
