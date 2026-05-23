from __future__ import annotations

import json
from typing import Any

from googleapiclient.errors import HttpError


class YouTubeMcpError(RuntimeError):
    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.details = details or {}


def format_http_error(error: HttpError) -> dict[str, Any]:
    status = getattr(error.resp, "status", None)
    reason = getattr(error.resp, "reason", None)
    payload: dict[str, Any] = {}

    try:
        content = error.content.decode("utf-8") if isinstance(error.content, bytes) else error.content
        parsed = json.loads(content)
        payload = parsed.get("error", parsed)
    except Exception:
        payload = {"message": str(error)}

    api_errors = payload.get("errors") or []
    first_error = api_errors[0] if api_errors else {}
    api_reason = first_error.get("reason") or payload.get("status") or reason
    message = payload.get("message") or str(error)

    return {
        "ok": False,
        "error": {
            "status": status,
            "reason": api_reason,
            "message": message,
            "hint": _hint_for_reason(str(api_reason or "")),
        },
    }


def _hint_for_reason(reason: str) -> str:
    if reason in {"quotaExceeded", "dailyLimitExceeded"}:
        return "YouTube API quota was exceeded. Wait for quota reset or reduce expensive calls such as search."
    if reason in {"forbidden", "insufficientPermissions", "accessNotConfigured"}:
        return "Check OAuth scopes, YouTube Data API enablement, and whether the signed-in account can access this resource."
    if reason in {"notFound", "videoNotFound", "playlistNotFound", "channelNotFound"}:
        return "Verify the provided YouTube ID or handle."
    if reason in {"authError", "unauthorized", "invalidCredentials"}:
        return "Run youtube_auth_login again and confirm the token file is readable."
    return "Check the request parameters and YouTube Data API permissions."

