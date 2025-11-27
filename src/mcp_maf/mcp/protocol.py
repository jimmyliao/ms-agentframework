"""
MCP Protocol Handler - JSON-RPC 2.0 Implementation

Implements the Model Context Protocol (MCP) using JSON-RPC 2.0 format.
Protocol Version: 2024-11-05
"""

from typing import Dict, Any, Optional, List
from datetime import datetime


class MCPProtocol:
    """
    MCP Protocol Handler

    Handles JSON-RPC 2.0 requests and responses for MCP protocol:
    - initialize: Client initialization
    - tools/list: List available tools
    - tools/call: Execute a tool
    - resources/list: List available resources (optional)
    """

    PROTOCOL_VERSION = "2024-11-05"
    SERVER_NAME = "mcp-maf"
    SERVER_VERSION = "1.0.0"

    def __init__(self):
        self.initialized = False
        self.capabilities = {
            "tools": {},
            "prompts": {},  # Future expansion
            "resources": {}  # Future expansion
        }

    def handle_initialize(self, request_id: Any) -> Dict[str, Any]:
        """
        Handle initialize request

        The client sends this request to initialize the connection and
        exchange capabilities.

        Args:
            request_id: JSON-RPC request ID

        Returns:
            JSON-RPC response with server capabilities
        """
        self.initialized = True

        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": self.PROTOCOL_VERSION,
                "capabilities": self.capabilities,
                "serverInfo": {
                    "name": self.SERVER_NAME,
                    "version": self.SERVER_VERSION
                }
            }
        }

    def handle_tools_list(self, request_id: Any, tools: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Handle tools/list request

        Returns the list of available tools that the client can call.

        Args:
            request_id: JSON-RPC request ID
            tools: List of tool definitions

        Returns:
            JSON-RPC response with tools list
        """
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": tools
            }
        }

    def handle_tools_call(
        self,
        request_id: Any,
        result: Any = None,
        error: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Handle tools/call request

        Executes a tool and returns the result.

        Args:
            request_id: JSON-RPC request ID
            result: Tool execution result
            error: Error message if execution failed

        Returns:
            JSON-RPC response with tool result or error
        """
        if error:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": self.ERROR_INTERNAL_ERROR,
                    "message": error
                }
            }

        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": str(result) if result is not None else ""
                    }
                ]
            }
        }

    def handle_resources_list(self, request_id: Any) -> Dict[str, Any]:
        """
        Handle resources/list request

        Returns the list of available resources.

        Args:
            request_id: JSON-RPC request ID

        Returns:
            JSON-RPC response with resources list
        """
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "resources": []  # Currently no resources provided
            }
        }

    def handle_error(
        self,
        request_id: Any,
        code: int,
        message: str,
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create an error response

        Args:
            request_id: JSON-RPC request ID
            code: Error code
            message: Error message
            data: Additional error data

        Returns:
            JSON-RPC error response
        """
        error_response = {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": code,
                "message": message
            }
        }

        if data:
            error_response["error"]["data"] = data

        return error_response

    # JSON-RPC 2.0 Error Codes
    ERROR_PARSE_ERROR = -32700
    ERROR_INVALID_REQUEST = -32600
    ERROR_METHOD_NOT_FOUND = -32601
    ERROR_INVALID_PARAMS = -32602
    ERROR_INTERNAL_ERROR = -32603

    @staticmethod
    def validate_request(data: Dict[str, Any]) -> Optional[str]:
        """
        Validate JSON-RPC 2.0 request format

        Args:
            data: Request data

        Returns:
            Error message if invalid, None if valid
        """
        # Check required fields
        if "jsonrpc" not in data:
            return "Missing 'jsonrpc' field"

        if data["jsonrpc"] != "2.0":
            return "Invalid 'jsonrpc' version, must be '2.0'"

        if "method" not in data:
            return "Missing 'method' field"

        # ID is optional for notifications
        # params is optional

        return None

    @staticmethod
    def create_notification(method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a JSON-RPC 2.0 notification (no response expected)

        Args:
            method: Method name
            params: Optional parameters

        Returns:
            JSON-RPC notification
        """
        notification = {
            "jsonrpc": "2.0",
            "method": method
        }

        if params:
            notification["params"] = params

        return notification

    @staticmethod
    def create_request(
        request_id: Any,
        method: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a JSON-RPC 2.0 request

        Args:
            request_id: Request ID
            method: Method name
            params: Optional parameters

        Returns:
            JSON-RPC request
        """
        request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method
        }

        if params:
            request["params"] = params

        return request
