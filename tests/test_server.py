from yt_mcp_server import __version__
from yt_mcp_server.server import mcp


def test_package_imports():
    assert __version__ == "0.1.0"


def test_mcp_server_imports():
    assert mcp.name == "youtube"

