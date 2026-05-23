from __future__ import annotations

from typing import Any, Literal

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from yt_mcp_server.auth import YouTubeAuth
from yt_mcp_server.errors import format_http_error

SearchType = Literal["video", "channel", "playlist"]
SearchOrder = Literal["date", "rating", "relevance", "title", "videoCount", "viewCount"]


class YouTubeClient:
    def __init__(self, auth: YouTubeAuth | None = None, service: Any | None = None) -> None:
        self.auth = auth or YouTubeAuth()
        self._service = service

    @property
    def service(self) -> Any:
        if self._service is None:
            credentials = self.auth.require_credentials()
            self._service = build("youtube", "v3", credentials=credentials, cache_discovery=False)
        return self._service

    def get_my_channel(self) -> dict[str, Any]:
        return self._execute(
            self.service.channels().list(
                part="id,snippet,contentDetails,statistics,status,brandingSettings",
                mine=True,
            )
        )

    def search(
        self,
        query: str,
        *,
        max_results: int = 10,
        order: SearchOrder = "relevance",
        result_type: SearchType | None = "video",
        published_after: str | None = None,
        published_before: str | None = None,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "part": "id,snippet",
            "q": query,
            "maxResults": _bounded_page_size(max_results),
            "order": order,
        }
        if result_type:
            params["type"] = result_type
        if published_after:
            params["publishedAfter"] = published_after
        if published_before:
            params["publishedBefore"] = published_before
        if page_token:
            params["pageToken"] = page_token
        return self._execute(self.service.search().list(**params))

    def get_video(self, video_id: str) -> dict[str, Any]:
        return self._execute(
            self.service.videos().list(
                part="id,snippet,contentDetails,statistics,status,topicDetails,recordingDetails,liveStreamingDetails",
                id=video_id,
            )
        )

    def get_channel(self, channel_id: str | None = None, handle: str | None = None) -> dict[str, Any]:
        if not channel_id and not handle:
            raise ValueError("Provide either channel_id or handle.")

        params: dict[str, Any] = {
            "part": "id,snippet,contentDetails,statistics,status,brandingSettings",
        }
        if channel_id:
            params["id"] = channel_id
        else:
            params["forHandle"] = handle[1:] if handle and handle.startswith("@") else handle
        return self._execute(self.service.channels().list(**params))

    def list_my_playlists(self, *, max_results: int = 25, page_token: str | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {
            "part": "id,snippet,contentDetails,status",
            "mine": True,
            "maxResults": _bounded_page_size(max_results),
        }
        if page_token:
            params["pageToken"] = page_token
        return self._execute(self.service.playlists().list(**params))

    def list_playlist_items(
        self,
        playlist_id: str,
        *,
        max_results: int = 25,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "part": "id,snippet,contentDetails,status",
            "playlistId": playlist_id,
            "maxResults": _bounded_page_size(max_results),
        }
        if page_token:
            params["pageToken"] = page_token
        return self._execute(self.service.playlistItems().list(**params))

    def list_my_subscriptions(
        self,
        *,
        max_results: int = 25,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "part": "id,snippet,contentDetails,subscriberSnippet",
            "mine": True,
            "maxResults": _bounded_page_size(max_results),
        }
        if page_token:
            params["pageToken"] = page_token
        return self._execute(self.service.subscriptions().list(**params))

    def list_video_comments(
        self,
        video_id: str,
        *,
        max_results: int = 20,
        page_token: str | None = None,
        order: Literal["time", "relevance"] = "relevance",
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "part": "id,snippet,replies",
            "videoId": video_id,
            "maxResults": _bounded_page_size(max_results),
            "order": order,
            "textFormat": "plainText",
        }
        if page_token:
            params["pageToken"] = page_token
        return self._execute(self.service.commentThreads().list(**params))

    def list_captions(self, video_id: str) -> dict[str, Any]:
        return self._execute(
            self.service.captions().list(
                part="id,snippet",
                videoId=video_id,
            )
        )

    def get_related_activity(
        self,
        *,
        max_results: int = 25,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "part": "id,snippet,contentDetails",
            "mine": True,
            "maxResults": _bounded_page_size(max_results),
        }
        if page_token:
            params["pageToken"] = page_token
        return self._execute(self.service.activities().list(**params))

    @staticmethod
    def _execute(request: Any) -> dict[str, Any]:
        try:
            response = request.execute()
        except HttpError as error:
            return format_http_error(error)
        return {"ok": True, "data": response}


def _bounded_page_size(value: int) -> int:
    if value < 1:
        raise ValueError("max_results must be at least 1.")
    if value > 50:
        raise ValueError("max_results must be 50 or less.")
    return value

