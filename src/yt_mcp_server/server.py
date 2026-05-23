from __future__ import annotations

from typing import Annotated, Literal

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from yt_mcp_server.auth import YouTubeAuth
from yt_mcp_server.youtube import YouTubeClient

mcp = FastMCP("youtube")


def _client() -> YouTubeClient:
    return YouTubeClient()


@mcp.tool()
def youtube_auth_status() -> dict:
    """Report OAuth client secret and token status."""
    return YouTubeAuth().status()


@mcp.tool()
def youtube_auth_login() -> dict:
    """Run the local browser OAuth flow for YouTube readonly access."""
    return YouTubeAuth().login()


@mcp.tool()
def youtube_get_my_channel() -> dict:
    """Get the authenticated user's YouTube channel metadata."""
    return _client().get_my_channel()


@mcp.tool()
def youtube_search(
    query: Annotated[str, Field(min_length=1, description="Search query.")],
    max_results: Annotated[int, Field(ge=1, le=50)] = 10,
    order: Literal["date", "rating", "relevance", "title", "videoCount", "viewCount"] = "relevance",
    result_type: Literal["video", "channel", "playlist"] | None = "video",
    published_after: Annotated[str | None, Field(description="RFC 3339 timestamp, e.g. 2026-01-01T00:00:00Z.")] = None,
    published_before: Annotated[str | None, Field(description="RFC 3339 timestamp, e.g. 2026-01-31T23:59:59Z.")] = None,
    page_token: str | None = None,
) -> dict:
    """Search YouTube videos, channels, or playlists."""
    return _client().search(
        query,
        max_results=max_results,
        order=order,
        result_type=result_type,
        published_after=published_after,
        published_before=published_before,
        page_token=page_token,
    )


@mcp.tool()
def youtube_get_video(
    video_id: Annotated[str, Field(min_length=1, description="YouTube video ID.")],
) -> dict:
    """Fetch video metadata, statistics, and status by video ID."""
    return _client().get_video(video_id)


@mcp.tool()
def youtube_get_channel(
    channel_id: Annotated[str | None, Field(description="YouTube channel ID.")] = None,
    handle: Annotated[str | None, Field(description="YouTube handle, with or without @.")] = None,
) -> dict:
    """Fetch channel metadata by channel ID or handle."""
    return _client().get_channel(channel_id=channel_id, handle=handle)


@mcp.tool()
def youtube_list_my_playlists(
    max_results: Annotated[int, Field(ge=1, le=50)] = 25,
    page_token: str | None = None,
) -> dict:
    """List authenticated user's playlists, including private playlists."""
    return _client().list_my_playlists(max_results=max_results, page_token=page_token)


@mcp.tool()
def youtube_list_playlist_items(
    playlist_id: Annotated[str, Field(min_length=1, description="YouTube playlist ID.")],
    max_results: Annotated[int, Field(ge=1, le=50)] = 25,
    page_token: str | None = None,
) -> dict:
    """List videos in a playlist."""
    return _client().list_playlist_items(
        playlist_id,
        max_results=max_results,
        page_token=page_token,
    )


@mcp.tool()
def youtube_list_my_subscriptions(
    max_results: Annotated[int, Field(ge=1, le=50)] = 25,
    page_token: str | None = None,
) -> dict:
    """List authenticated user's subscriptions."""
    return _client().list_my_subscriptions(max_results=max_results, page_token=page_token)


@mcp.tool()
def youtube_list_video_comments(
    video_id: Annotated[str, Field(min_length=1, description="YouTube video ID.")],
    max_results: Annotated[int, Field(ge=1, le=50)] = 20,
    page_token: str | None = None,
    order: Literal["time", "relevance"] = "relevance",
) -> dict:
    """Read top-level comment threads for a video."""
    return _client().list_video_comments(
        video_id,
        max_results=max_results,
        page_token=page_token,
        order=order,
    )


@mcp.tool()
def youtube_list_captions(
    video_id: Annotated[str, Field(min_length=1, description="YouTube video ID.")],
) -> dict:
    """List caption tracks for a video when the authenticated account is permitted."""
    return _client().list_captions(video_id)


@mcp.tool()
def youtube_get_related_activity(
    max_results: Annotated[int, Field(ge=1, le=50)] = 25,
    page_token: str | None = None,
) -> dict:
    """Read available activity for the authenticated user's channel."""
    return _client().get_related_activity(max_results=max_results, page_token=page_token)


def main() -> None:
    mcp.run()

