"""
MCP (Model Context Protocol) implementation

This module contains the core MCP protocol handling:
- JSON-RPC 2.0 protocol
- SSE (Server-Sent Events) transport
- STDIO transport (optional)
"""

from .protocol import MCPProtocol
from .sse_transport import SSETransport

__all__ = ["MCPProtocol", "SSETransport"]
