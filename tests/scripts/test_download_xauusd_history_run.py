from datetime import datetime, timezone

import scripts.download_xauusd_history as runner


def test_run_executes_downloader(
    monkeypatch,
):
    received = {}

    class FakeDownloader:
        def run(
            self,
            *,
            provider,
            writer,
            request,
        ):
            received["provider"] = provider
            received["writer"] = writer
            received["request"] = request

            return "result"

    monkeypatch.setattr(
        runner,
        "build_downloader",
        lambda: FakeDownloader(),
    )

    result = runner.run(
        api_key="test-key",
    )

    assert result == "result"

    assert (
        received["request"].symbol
        == "XAUUSD"
    )
