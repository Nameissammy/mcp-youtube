from pathlib import Path

from yt_mcp_server.config import DEFAULT_SCOPE, load_settings


def test_load_settings_defaults(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("YT_MCP_CLIENT_SECRETS_FILE", raising=False)
    monkeypatch.delenv("YT_MCP_TOKEN_FILE", raising=False)
    monkeypatch.delenv("YT_MCP_SCOPES", raising=False)

    settings = load_settings()

    assert settings.client_secrets_file == (tmp_path / "client_secret.json").resolve()
    assert settings.token_file.name == "token.json"
    assert settings.scopes == (DEFAULT_SCOPE,)


def test_load_settings_from_env(monkeypatch, tmp_path):
    client_secret = tmp_path / "oauth.json"
    token = tmp_path / "token.json"
    monkeypatch.setenv("YT_MCP_CLIENT_SECRETS_FILE", str(client_secret))
    monkeypatch.setenv("YT_MCP_TOKEN_FILE", str(token))
    monkeypatch.setenv("YT_MCP_SCOPES", "scope-a scope-b")

    settings = load_settings()

    assert settings.client_secrets_file == client_secret.resolve()
    assert settings.token_file == token.resolve()
    assert settings.scopes == ("scope-a", "scope-b")

