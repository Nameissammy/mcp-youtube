from __future__ import annotations

from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from yt_mcp_server.config import Settings, load_settings


class YouTubeAuth:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or load_settings()

    def status(self) -> dict[str, Any]:
        credentials = self.load_credentials(refresh=False)
        return {
            "ok": True,
            "client_secrets_file": str(self.settings.client_secrets_file),
            "client_secrets_exists": self.settings.client_secrets_exists,
            "token_file": str(self.settings.token_file),
            "token_exists": self.settings.token_exists,
            "scopes": list(self.settings.scopes),
            "authenticated": bool(credentials and credentials.valid),
            "expired": bool(credentials and credentials.expired),
            "has_refresh_token": bool(credentials and credentials.refresh_token),
        }

    def load_credentials(self, *, refresh: bool = True) -> Credentials | None:
        if not self.settings.token_exists:
            return None

        credentials = Credentials.from_authorized_user_file(
            str(self.settings.token_file),
            scopes=list(self.settings.scopes),
        )

        if refresh and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            self._save_credentials(credentials)

        return credentials

    def require_credentials(self) -> Credentials:
        credentials = self.load_credentials(refresh=True)
        if not credentials or not credentials.valid:
            raise RuntimeError("YouTube OAuth is not authenticated. Run youtube_auth_login first.")
        return credentials

    def login(self) -> dict[str, Any]:
        if not self.settings.client_secrets_exists:
            raise FileNotFoundError(
                f"OAuth client secrets file not found: {self.settings.client_secrets_file}"
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(self.settings.client_secrets_file),
            scopes=list(self.settings.scopes),
        )
        credentials = flow.run_local_server(
            port=0,
            prompt="consent",
            authorization_prompt_message="Open this URL to authorize YouTube MCP access: {url}",
        )
        self._save_credentials(credentials)
        return self.status()

    def _save_credentials(self, credentials: Credentials) -> None:
        token_file: Path = self.settings.token_file
        token_file.parent.mkdir(parents=True, exist_ok=True)
        token_file.write_text(credentials.to_json(), encoding="utf-8")

