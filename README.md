# YouTube MCP Server

A read-first Python MCP server for YouTube. It exposes safe tools for agents to search YouTube, inspect videos/channels/playlists, and access personal/private YouTube data such as private playlists through local OAuth consent.

## What It Can Access

Public YouTube data can be accessed with ordinary YouTube Data API calls. Private account data, including private playlists and authenticated channel information, requires OAuth 2.0 user consent. This server uses a local desktop OAuth flow and stores refresh tokens locally.

This project does not use service accounts. The YouTube Data API does not support service accounts for ordinary personal YouTube channel access.

## Setup

1. Create a Google Cloud project.
2. Enable the **YouTube Data API v3**.
3. Configure an OAuth consent screen.
4. Create an OAuth Client ID of type **Desktop app**.
5. Download the client JSON as `client_secret.json` into this project directory, or set `YT_MCP_CLIENT_SECRETS_FILE`.
6. Install dependencies:

```bash
uv sync
```

7. Run the server:

```bash
uv run yt-mcp-server
```

For MCP clients, configure the command as:

```bash
uv
```

with args:

```bash
run yt-mcp-server
```

## OAuth Configuration

Copy `.env.example` to `.env` if you want local environment configuration.

Supported environment variables:

- `YT_MCP_CLIENT_SECRETS_FILE`: path to the Google OAuth Desktop Client JSON.
- `YT_MCP_TOKEN_FILE`: path where the OAuth token should be stored. Defaults to `~/.config/yt-mcp-server/token.json`.
- `YT_MCP_SCOPES`: space-separated OAuth scopes. Defaults to `https://www.googleapis.com/auth/youtube.readonly`.

The first call to `youtube_auth_login` opens a browser for Google consent. After approval, a refresh token is saved locally so future calls can refresh access without another login.

## Tools

- `youtube_auth_status`: reports client secret and token status.
- `youtube_auth_login`: runs local OAuth login.
- `youtube_get_my_channel`: gets the authenticated user's channel.
- `youtube_search`: searches videos, channels, and playlists.
- `youtube_get_video`: fetches video metadata/statistics/status.
- `youtube_get_channel`: fetches channel metadata by channel ID or handle.
- `youtube_list_my_playlists`: lists authenticated user's playlists, including private playlists.
- `youtube_list_playlist_items`: lists videos in a playlist.
- `youtube_list_my_subscriptions`: lists authenticated user's subscriptions.
- `youtube_list_video_comments`: reads top-level video comments.
- `youtube_list_captions`: lists caption tracks when permitted.
- `youtube_get_related_activity`: reads authenticated channel activity where supported.

## Safety

Version 1 is read-first. It does not upload, delete, update, comment, edit playlists, moderate comments, rate videos, or mutate subscriptions.

## Quota Notes

YouTube Data API quota costs vary by method. Common list/read calls usually cost 1 unit, while `search.list` is much more expensive, commonly 100 units per call. Keep searches deliberate and prefer ID-based reads when possible. Check the official YouTube Data API quota documentation for current values.

## Development

Run tests:

```bash
uv run pytest
```

## Client Setup

The examples below assume this project lives at:

```text
/Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server
```

They also assume dependencies were installed into the local virtual environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
```

If you move the project, update the absolute paths in the client configs.

### Claude Desktop

Claude Desktop can run this server as a local stdio MCP server.

On macOS, open or create:

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

Add this entry:

```json
{
  "mcpServers": {
    "youtube": {
      "type": "stdio",
      "command": "/Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server/.venv/bin/yt-mcp-server",
      "args": [],
      "env": {
        "YT_MCP_CLIENT_SECRETS_FILE": "/Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server/client_secret.json"
      }
    }
  }
}
```

Restart Claude Desktop after editing the config. In a new chat, ask Claude to check the YouTube auth status, then run the `youtube_auth_login` tool the first time you need private account access.

### opencode CLI

opencode supports local MCP servers from its config under `mcp`.

Add this to your `opencode.json` or `opencode.jsonc`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "youtube": {
      "type": "local",
      "command": [
        "/Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server/.venv/bin/yt-mcp-server"
      ],
      "enabled": true,
      "environment": {
        "YT_MCP_CLIENT_SECRETS_FILE": "/Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server/client_secret.json"
      }
    }
  }
}
```

Then verify:

```bash
opencode mcp list
```

Prompt opencode with something like:

```text
Use the youtube MCP tools to check my YouTube auth status.
```

### Gemini CLI

Gemini CLI can use stdio MCP servers through `mcpServers` in `settings.json`.

For a project-local config, create or edit:

```text
.gemini/settings.json
```

For a user-level config, create or edit:

```text
~/.gemini/settings.json
```

Add:

```json
{
  "mcpServers": {
    "youtube": {
      "command": "/Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server/.venv/bin/yt-mcp-server",
      "args": [],
      "env": {
        "YT_MCP_CLIENT_SECRETS_FILE": "/Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server/client_secret.json"
      }
    }
  }
}
```

Gemini CLI only marks stdio MCP servers as connected from trusted folders. If needed, run:

```bash
gemini trust
```

You can also add it through the CLI:

```bash
gemini mcp add youtube /Users/shubhranshumohanty/Developer/mcp-servers-custom/yt-mcp-server/.venv/bin/yt-mcp-server
```

### ChatGPT

This server is currently a local stdio MCP server. ChatGPT custom apps/connectors use remote MCP/App integrations, so ChatGPT cannot directly launch this local `.venv/bin/yt-mcp-server` command as-is.

To use this project with ChatGPT, add a future HTTP/remote transport wrapper around the same YouTube tool layer, host it at a reachable HTTPS URL, and package it as a ChatGPT custom app/connector through ChatGPT developer mode or your workspace app settings.

For now, use this v1 server with local MCP clients such as Claude Desktop, opencode CLI, Gemini CLI, or any other client that supports local stdio MCP servers.
