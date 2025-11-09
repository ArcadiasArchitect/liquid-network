"""
Peer-to-peer networking layer for Liquid Network
"""

import asyncio
import json
import logging
from typing import Dict, List, Set, Optional
from dataclasses import dataclass
import websockets
from websockets.server import serve
from websockets.client import connect

from .block import Block, Blockchain
from .transaction import Transaction

logger = logging.getLogger(__name__)


@dataclass
class Peer:
    """Represents a network peer"""
    host: str
    port: int
    websocket: Optional[object] = None

    def address(self) -> str:
        return f"{self.host}:{self.port}"


class NetworkNode:
    """
    Manages peer-to-peer networking for the Liquid Network
    """

    def __init__(self, host: str = "0.0.0.0", port: int = 8333, blockchain: Optional[Blockchain] = None):
        self.host = host
        self.port = port
        self.blockchain = blockchain or Blockchain()
        self.peers: Dict[str, Peer] = {}
        self.active_connections: Set = set()
        self.server = None
        self.running = False

    async def start(self):
        """Start the network node"""
        self.running = True
        logger.info(f"Starting network node on {self.host}:{self.port}")

        # Start WebSocket server
        self.server = await serve(
            self.handle_connection,
            self.host,
            self.port
        )

        logger.info(f"Network node started on ws://{self.host}:{self.port}")

    async def stop(self):
        """Stop the network node"""
        self.running = False
        if self.server:
            self.server.close()
            await self.server.wait_closed()

        # Close all peer connections
        for websocket in self.active_connections:
            await websocket.close()

        logger.info("Network node stopped")

    async def handle_connection(self, websocket, path):
        """Handle incoming WebSocket connections"""
        self.active_connections.add(websocket)
        try:
            logger.info(f"New connection from {websocket.remote_address}")

            async for message in websocket:
                await self.handle_message(websocket, message)

        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Connection closed: {websocket.remote_address}")
        finally:
            self.active_connections.discard(websocket)

    async def handle_message(self, websocket, message: str):
        """Process incoming messages"""
        try:
            data = json.loads(message)
            msg_type = data.get("type")

            if msg_type == "get_blockchain":
                await self.send_blockchain(websocket)

            elif msg_type == "new_block":
                await self.handle_new_block(data.get("block"))

            elif msg_type == "new_transaction":
                await self.handle_new_transaction(data.get("transaction"))

            elif msg_type == "get_peers":
                await self.send_peers(websocket)

            elif msg_type == "peer_info":
                await self.handle_peer_info(data.get("peer"))

            else:
                logger.warning(f"Unknown message type: {msg_type}")

        except json.JSONDecodeError:
            logger.error("Invalid JSON message received")
        except Exception as e:
            logger.error(f"Error handling message: {e}")

    async def send_blockchain(self, websocket):
        """Send blockchain to peer"""
        message = {
            "type": "blockchain",
            "data": self.blockchain.to_dict()
        }
        await websocket.send(json.dumps(message))

    async def handle_new_block(self, block_data: dict):
        """Handle new block from network"""
        try:
            block = Block.from_dict(block_data)

            # Verify block
            if not block.verify():
                logger.warning("Received invalid block")
                return

            # Check if block extends our chain
            if block.previous_hash == self.blockchain.get_latest_block().hash:
                self.blockchain.chain.append(block)
                self.blockchain._update_utxo(block)
                logger.info(f"Added new block #{block.index}")

                # Broadcast to other peers
                await self.broadcast_block(block)

        except Exception as e:
            logger.error(f"Error handling new block: {e}")

    async def handle_new_transaction(self, tx_data: dict):
        """Handle new transaction from network"""
        try:
            transaction = Transaction.from_dict(tx_data)

            # Add to pending transactions
            if self.blockchain.add_transaction(transaction):
                logger.info(f"Added new transaction {transaction.tx_id}")

                # Broadcast to other peers
                await self.broadcast_transaction(transaction)

        except Exception as e:
            logger.error(f"Error handling new transaction: {e}")

    async def send_peers(self, websocket):
        """Send peer list to requesting peer"""
        peers_data = [
            {"host": peer.host, "port": peer.port}
            for peer in self.peers.values()
        ]

        message = {
            "type": "peers",
            "data": peers_data
        }
        await websocket.send(json.dumps(message))

    async def handle_peer_info(self, peer_data: dict):
        """Handle peer information"""
        peer = Peer(
            host=peer_data.get("host"),
            port=peer_data.get("port")
        )

        if peer.address() not in self.peers:
            self.peers[peer.address()] = peer
            logger.info(f"Added new peer: {peer.address()}")

    async def connect_to_peer(self, host: str, port: int) -> bool:
        """Connect to a peer"""
        try:
            uri = f"ws://{host}:{port}"
            websocket = await connect(uri)

            peer = Peer(host=host, port=port, websocket=websocket)
            self.peers[peer.address()] = peer
            self.active_connections.add(websocket)

            logger.info(f"Connected to peer: {peer.address()}")

            # Start listening to peer messages
            asyncio.create_task(self.listen_to_peer(websocket))

            # Request blockchain
            await self.request_blockchain(websocket)

            return True

        except Exception as e:
            logger.error(f"Failed to connect to peer {host}:{port}: {e}")
            return False

    async def listen_to_peer(self, websocket):
        """Listen to messages from a specific peer"""
        try:
            async for message in websocket:
                await self.handle_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Peer connection closed")
            self.active_connections.discard(websocket)

    async def request_blockchain(self, websocket):
        """Request blockchain from peer"""
        message = {"type": "get_blockchain"}
        await websocket.send(json.dumps(message))

    async def broadcast_block(self, block: Block):
        """Broadcast new block to all peers"""
        message = {
            "type": "new_block",
            "block": block.to_dict()
        }
        await self.broadcast(message)

    async def broadcast_transaction(self, transaction: Transaction):
        """Broadcast new transaction to all peers"""
        message = {
            "type": "new_transaction",
            "transaction": transaction.to_dict()
        }
        await self.broadcast(message)

    async def broadcast(self, message: dict):
        """Broadcast message to all connected peers"""
        if not self.active_connections:
            return

        message_json = json.dumps(message)
        websockets_to_remove = set()

        for websocket in self.active_connections:
            try:
                await websocket.send(message_json)
            except websockets.exceptions.ConnectionClosed:
                websockets_to_remove.add(websocket)

        # Remove closed connections
        self.active_connections -= websockets_to_remove

    def get_peer_count(self) -> int:
        """Get number of connected peers"""
        return len(self.active_connections)

    def get_blockchain_info(self) -> dict:
        """Get blockchain information"""
        return {
            "chain_length": len(self.blockchain.chain),
            "difficulty": self.blockchain.difficulty,
            "pending_transactions": len(self.blockchain.pending_transactions),
            "latest_block": self.blockchain.get_latest_block().to_dict()
        }
