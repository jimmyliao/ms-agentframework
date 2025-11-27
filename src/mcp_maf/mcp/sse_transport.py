"""
SSE (Server-Sent Events) Transport Layer

Implements Server-Sent Events transport for MCP protocol.
Provides real-time streaming communication between server and clients.
"""

from fastapi import Request
from typing import AsyncGenerator, Dict, Any
import asyncio
import json
from datetime import datetime
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class SSETransport:
    """
    Server-Sent Events Transport Layer

    Manages SSE connections for MCP protocol:
    - Maintains client connections
    - Handles message queues
    - Formats SSE events
    - Implements heartbeat mechanism
    """

    def __init__(self, protocol_handler):
        """
        Initialize SSE transport

        Args:
            protocol_handler: MCPProtocol instance
        """
        self.protocol = protocol_handler
        self.clients = {}  # {client_id: asyncio.Queue}

    async def stream_events(
        self,
        request: Request
    ) -> AsyncGenerator[str, None]:
        """
        SSE event stream generator

        This generator:
        1. Creates client connection
        2. Sends connection confirmation
        3. Continuously monitors message queue
        4. Formats and sends SSE events
        5. Implements heartbeat (30s timeout)

        Args:
            request: FastAPI Request object

        Yields:
            Formatted SSE event strings
        """
        # Generate unique client ID
        client_id = id(request)
        message_queue = asyncio.Queue()
        self.clients[client_id] = message_queue

        logger.info(f"📡 New SSE connection: client_id={client_id}")

        try:
            # Send connection confirmation
            yield self._format_sse({
                "type": "connected",
                "client_id": client_id,
                "timestamp": datetime.now().isoformat(),
                "message": "MCP-MAF SSE connection established",
                "server": {
                    "name": self.protocol.SERVER_NAME,
                    "version": self.protocol.SERVER_VERSION
                }
            })

            # Main event loop
            while True:
                # Wait for message with timeout (for heartbeat)
                try:
                    message = await asyncio.wait_for(
                        message_queue.get(),
                        timeout=30.0  # 30 second timeout
                    )
                except asyncio.TimeoutError:
                    # Send heartbeat ping
                    yield self._format_sse({
                        "type": "ping",
                        "timestamp": datetime.now().isoformat()
                    })
                    continue

                # Check for close signal
                if message is None:
                    logger.info(f"🔌 Client disconnect signal: client_id={client_id}")
                    break

                # Send message
                yield self._format_sse(message)

        except asyncio.CancelledError:
            # Client disconnected
            logger.info(f"❌ Client cancelled: client_id={client_id}")

        except Exception as e:
            # Unexpected error
            logger.error(f"❌ SSE stream error: client_id={client_id}, error={str(e)}")

        finally:
            # Cleanup client
            if client_id in self.clients:
                del self.clients[client_id]
                logger.info(f"🧹 Client cleaned up: client_id={client_id}")

            # Send disconnect message
            yield self._format_sse({
                "type": "disconnected",
                "client_id": client_id,
                "timestamp": datetime.now().isoformat(),
                "message": "Connection closed"
            })

    def _format_sse(self, data: Dict[str, Any]) -> str:
        """
        Format SSE message

        SSE format specification:
        data: {json}\n\n

        Args:
            data: Data dictionary to send

        Returns:
            Formatted SSE string
        """
        return f"data: {json.dumps(data)}\n\n"

    async def send_to_client(self, client_id: int, message: Dict[str, Any]) -> bool:
        """
        Send message to specific client

        Args:
            client_id: Client ID
            message: Message dictionary

        Returns:
            True if sent successfully, False if client not found
        """
        if client_id in self.clients:
            try:
                await self.clients[client_id].put(message)
                logger.debug(f"📤 Message sent to client: client_id={client_id}")
                return True
            except Exception as e:
                logger.error(f"❌ Failed to send message: client_id={client_id}, error={str(e)}")
                return False
        else:
            logger.warning(f"⚠️  Client not found: client_id={client_id}")
            return False

    async def broadcast(self, message: Dict[str, Any]):
        """
        Broadcast message to all connected clients

        Args:
            message: Message dictionary
        """
        logger.info(f"📢 Broadcasting to {len(self.clients)} clients")

        for client_id, queue in list(self.clients.items()):
            try:
                await queue.put(message)
            except Exception as e:
                logger.error(f"❌ Failed to broadcast to client: client_id={client_id}, error={str(e)}")

    def get_connected_clients(self) -> int:
        """
        Get number of connected clients

        Returns:
            Number of connected clients
        """
        return len(self.clients)

    def get_client_ids(self) -> list:
        """
        Get list of connected client IDs

        Returns:
            List of client IDs
        """
        return list(self.clients.keys())

    async def disconnect_client(self, client_id: int):
        """
        Disconnect a specific client

        Args:
            client_id: Client ID to disconnect
        """
        if client_id in self.clients:
            try:
                # Send close signal
                await self.clients[client_id].put(None)
                logger.info(f"🔌 Disconnect signal sent: client_id={client_id}")
            except Exception as e:
                logger.error(f"❌ Failed to disconnect client: client_id={client_id}, error={str(e)}")

    async def disconnect_all(self):
        """
        Disconnect all clients
        """
        logger.info(f"🔌 Disconnecting all {len(self.clients)} clients")

        for client_id in list(self.clients.keys()):
            await self.disconnect_client(client_id)

    def __len__(self) -> int:
        """Get number of connected clients"""
        return len(self.clients)

    def __contains__(self, client_id: int) -> bool:
        """Check if client is connected"""
        return client_id in self.clients
