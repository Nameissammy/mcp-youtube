from pathlib import Path

from yt_mcp_server.auth import YouTubeAuth
from yt_mcp_server.config import Settings


def test_auth_status_without_files(tmp_path):
    settings = Settings(
        client_secrets_file=tmp_path / "missing-client.json",
        token_file=tmp_path / "missing-token.json",
        scopes=("scope",),
    )

    status = YouTubeAuth(settings).status()

    assert status["ok"] is True
    assert status["client_secrets_exists"] is False
    assert status["token_exists"] is False
    assert status["authenticated"] is False
    assert status["has_refresh_token"] is False


def test_login_requires_client_secret_file(tmp_path):
    settings = Settings(
        client_secrets_file=tmp_path / "missing-client.json",
        token_file=tmp_path / "token.json",
        scopes=("scope",),
    )

    try:
        YouTubeAuth(settings).login()
    except FileNotFoundError as exc:
        assert "missing-client.json" in str(exc)
    else:
        raise AssertionError("login should require a client secret file")

