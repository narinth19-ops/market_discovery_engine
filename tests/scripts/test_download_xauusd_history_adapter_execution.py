import scripts.download_xauusd_history as runner


class SpyAdapter:
    def __init__(self):
        self.called = False


class SpyDownloader:
    def __init__(self):
        self.provider = None

    def run(
        self,
        *,
        provider,
        writer,
        request,
    ):
        self.provider = provider
        return None


def test_run_uses_adapter():
    adapter = SpyAdapter()
    downloader = SpyDownloader()

    try:
        runner.run(
            api_key="test-key",
            adapter=adapter,
            downloader=downloader,
        )
    except Exception:
        pass

    assert downloader.provider is adapter
