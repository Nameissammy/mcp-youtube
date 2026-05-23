from yt_mcp_server.youtube import YouTubeClient, _bounded_page_size


class FakeRequest:
    def __init__(self, response):
        self.response = response

    def execute(self):
        return self.response


class FakeResource:
    def __init__(self):
        self.calls = []

    def list(self, **kwargs):
        self.calls.append(kwargs)
        return FakeRequest({"items": [], "nextPageToken": "next"})


class FakeService:
    def __init__(self):
        self.search_resource = FakeResource()
        self.playlists_resource = FakeResource()

    def search(self):
        return self.search_resource

    def playlists(self):
        return self.playlists_resource


def test_bounded_page_size_rejects_invalid_values():
    for value in (0, 51):
        try:
            _bounded_page_size(value)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid page size should raise")


def test_search_passes_expected_params():
    service = FakeService()
    client = YouTubeClient(service=service)

    result = client.search("python", max_results=5, result_type="video", page_token="abc")

    assert result["ok"] is True
    assert service.search_resource.calls[0]["q"] == "python"
    assert service.search_resource.calls[0]["maxResults"] == 5
    assert service.search_resource.calls[0]["pageToken"] == "abc"


def test_list_my_playlists_uses_mine_true():
    service = FakeService()
    client = YouTubeClient(service=service)

    result = client.list_my_playlists(max_results=10)

    assert result["ok"] is True
    assert service.playlists_resource.calls[0]["mine"] is True
    assert service.playlists_resource.calls[0]["maxResults"] == 10

