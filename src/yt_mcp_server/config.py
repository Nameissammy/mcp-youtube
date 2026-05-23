from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_SCOPE = "https://www.googleapis.com/auth/youtube.readonly"


@dataclass(frozen=True)
class Settings:
    client_secrets_file: Path
    token_file: Path
    scopes: tuple[str, ...]

    @property
    def client_secrets_exists(self) -> bool:
        return self.client_secrets_file.exists()

    @property
    def token_exists(self) -> bool:
        return self.token_file.exists()


def _expand_path(value: str) -> Path:
    return Path(value).expanduser().resolve()


def load_settings() -> Settings:
    load_dotenv()

    client_secrets = os.getenv("YT_MCP_CLIENT_SECRETS_FILE", "./client_secret.json")
    token_file = os.getenv("YT_MCP_TOKEN_FILE", "~/.config/yt-mcp-server/token.json")
    raw_scopes = os.getenv("YT_MCP_SCOPES", DEFAULT_SCOPE)
    scopes = tuple(scope for scope in raw_scopes.split() if scope)

    return Settings(
        client_secrets_file=_expand_path(client_secrets),
        token_file=_expand_path(token_file),
        scopes=scopes or (DEFAULT_SCOPE,),
    )

