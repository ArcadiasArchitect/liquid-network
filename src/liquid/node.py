"""
Main node implementation combining all components
"""

import asyncio
import logging
import yaml
from pathlib import Path
from typing import Optional

from .block import Blockchain
from .network import NetworkNode
from .assets import AssetManager
from .crypto import Wallet

logger = logging.getLogger(__name__)


class LiquidNode:
    """
    Main Liquid Network node combining all functionality
    """

    def __init__(self, config_path: Optional[str] = None):
        # Load configuration
        self.config = self._load_config(config_path)

        # Initialize components
        self.blockchain = Blockchain()
        self.asset_manager = AssetManager(self.blockchain)
        self.network = NetworkNode(
            host=self.config["network"]["host"],
            port=self.config["network"]["port"],
            blockchain=self.blockchain
        )

        # Node wallet for mining rewards
        self.wallet: Optional[Wallet] = None
        self.running = False

        # Setup logging
        self._setup_logging()

    def _load_config(self, config_path: Optional[str]) -> dict:
        """Load configuration from file"""
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config.yaml"
        else:
            config_path = Path(config_path)

        if config_path.exists():
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        else:
            # Default configuration
            return {
                "network": {
                    "name": "liquid-testnet",
                    "host": "0.0.0.0",
                    "port": 8333,
                    "max_peers": 50
                },
                "node": {
                    "data_dir": "./node_data",
                    "log_level": "INFO"
                },
                "api": {
                    "host": "0.0.0.0",
                    "port": 8080
                }
            }

    def _setup_logging(self):
        """Setup logging configuration"""
        log_level = self.config.get("node", {}).get("log_level", "INFO")
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    async def start(self):
        """Start the liquid node"""
        logger.info("Starting Liquid Network node...")

        # Create wallet if not exists
        if self.wallet is None:
            self.wallet = Wallet()
            logger.info(f"Node address: {self.wallet.get_address()}")

        # Start network
        await self.network.start()

        self.running = True
        logger.info("Liquid Network node started successfully")

    async def stop(self):
        """Stop the liquid node"""
        logger.info("Stopping Liquid Network node...")
        self.running = False
        await self.network.stop()
        logger.info("Liquid Network node stopped")

    async def mine(self):
        """Mine a new block"""
        if not self.running:
            raise RuntimeError("Node is not running")

        logger.info("Mining new block...")
        block = self.blockchain.mine_pending_transactions(self.wallet.get_address())
        logger.info(f"Mined block #{block.index} with hash {block.hash}")

        # Broadcast to network
        await self.network.broadcast_block(block)

        return block

    async def connect_to_peer(self, host: str, port: int):
        """Connect to a peer node"""
        return await self.network.connect_to_peer(host, port)

    def get_balance(self, address: Optional[str] = None, asset_id: str = "LBTC") -> float:
        """Get balance for address"""
        if address is None:
            address = self.wallet.get_address()

        return self.blockchain.get_balance(address, asset_id)

    def get_status(self) -> dict:
        """Get node status"""
        return {
            "running": self.running,
            "network": self.config["network"]["name"],
            "address": self.wallet.get_address() if self.wallet else None,
            "blockchain": {
                "height": len(self.blockchain.chain),
                "difficulty": self.blockchain.difficulty,
                "pending_transactions": len(self.blockchain.pending_transactions)
            },
            "network": {
                "peers": self.network.get_peer_count(),
                "host": self.config["network"]["host"],
                "port": self.config["network"]["port"]
            }
        }

    async def run(self):
        """Run the node indefinitely"""
        await self.start()

        try:
            while self.running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
        finally:
            await self.stop()
