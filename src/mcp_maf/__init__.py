"""
MCP-MAF: Microsoft Agent Framework with MCP Protocol

A production-ready implementation of Microsoft Agent Framework integrated
with the Model Context Protocol (MCP), providing SSE/HTTP streamable transport.
"""

__version__ = "1.0.0"
__author__ = "Jimmy Liao"
__license__ = "MIT"

from .agent import MCPMAFAgent

__all__ = ["MCPMAFAgent", "__version__"]
