"""Drift guard for the ``mcp`` SDK API surface ``server.py`` relies on.

The server is built on the mcp 2.x high-level ``MCPServer`` API (the
successor of the 1.x ``FastMCP`` class, whose ``mcp.server.fastmcp``
module was removed in 2.x). Tools are registered with ``@mcp.tool()``
decorators on the module-level ``MCPServer`` singleton; the dependency
is pinned ``mcp>=2.0,<3`` in ``pyproject.toml``. These tests fail loudly
if the resolved SDK drifts out of that range or if the API surface the
server relies on (import path, tool registry, ``call_tool`` result
contract) disappears within it.
"""

from __future__ import annotations

import asyncio
import importlib
from importlib.metadata import PackageNotFoundError, version

import pytest


def test_mcp_pinned_to_major_2() -> None:
    """The installed SDK must resolve to mcp 2.x (MCPServer era)."""
    assert int(version("mcp").split(".")[0]) == 2


def test_fastmcp_module_is_gone_in_mcp_2x() -> None:
    """``mcp.server.fastmcp`` was removed in 2.x — importing must fail."""
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("mcp.server.fastmcp")


def test_mcpserver_import_path_exists() -> None:
    """The 2.x replacement module must be importable."""
    importlib.import_module("mcp.server.mcpserver")


def test_server_module_imports_on_pinned_mcp() -> None:
    """``a2a_orchestrator.server`` imports cleanly against mcp 2.x."""
    import a2a_orchestrator.server  # noqa: F401 — import is the assertion


TOOL_NAMES = [
    "send_a2a",
    "load_context",
    "get_chain_status",
    "get_metrics",
    "get_saga_status",
    "create_saga",
    "search_messages",
    "create_registration_challenge",
    "register_agent",
    "unregister_agent",
    "list_tenants",
]


def _list_tool_names() -> list[str]:
    from a2a_orchestrator.server import mcp

    tools = asyncio.run(mcp.list_tools())
    return [t.name for t in tools]


def test_mcp_singleton_registers_all_tools() -> None:
    """The module-level ``MCPServer`` registers all 11 protocol tools."""
    assert sorted(_list_tool_names()) == sorted(TOOL_NAMES)


def test_call_tool_returns_call_tool_result() -> None:
    """``MCPServer.call_tool`` must return the 2.x ``CallToolResult``.

    ``get_metrics`` is fully offline (thread-safe counters, no network),
    so the invocation runs without any external service.
    """
    from a2a_orchestrator.server import mcp
    from mcp.types import CallToolResult

    result = asyncio.run(mcp.call_tool("get_metrics", {}))
    assert isinstance(result, CallToolResult)
    assert result.is_error is False
    assert result.content, "expected non-empty content block"
    assert result.content[0].text != ""


def test_mcp_server_name_is_the_protocol_name() -> None:
    """The server reports itself as ``a2a-orchestrator`` (serverInfo name)."""
    from a2a_orchestrator.server import mcp

    assert mcp.name == "a2a-orchestrator"


def test_serverinfo_version_tracks_package_metadata() -> None:
    """``serverInfo.version`` must track the installed distribution.

    1.x FastMCP reported the SDK's own version; mcp 2.x reports an empty
    string for unversioned servers — both are stale/wrong for operators.
    The server now resolves the version from distribution metadata with
    an honest cold-clone fallback, and the guard fails loudly if that
    linkage drifts (stale serverInfo versions lived three releases in a
    sibling product — jira-tempo-mcp 0.8.x).
    """
    try:
        expected = version("a2a-orchestrator")
    except PackageNotFoundError:
        expected = "0.0.0+unknown"
    from a2a_orchestrator.server import mcp

    assert mcp.version == expected
