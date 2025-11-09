"""
Block and Blockchain implementation for Liquid Network
"""

import time
import json
from typing import List, Optional
from .transaction import Transaction
from .crypto import hash_data, merkle_root


class Block:
    """
    Represents a block in the blockchain
    """

    def __init__(
        self,
        index: int,
        transactions: List[Transaction],
        previous_hash: str,
        timestamp: Optional[int] = None,
        nonce: int = 0,
        difficulty: int = 1
    ):
        self.index = index
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.timestamp = timestamp or int(time.time())
        self.nonce = nonce
        self.difficulty = difficulty
        self.merkle_root = merkle_root([tx.to_dict() for tx in transactions])
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        """Calculate block hash"""
        block_data = {
            "index": self.index,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "merkle_root": self.merkle_root,
            "nonce": self.nonce,
            "difficulty": self.difficulty
        }
        return hash_data(block_data)

    def mine_block(self, difficulty: Optional[int] = None):
        """
        Mine block by finding valid nonce
        """
        if difficulty is not None:
            self.difficulty = difficulty

        target = "0" * self.difficulty

        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

    def to_dict(self) -> dict:
        """Convert block to dictionary"""
        return {
            "index": self.index,
            "hash": self.hash,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
            "difficulty": self.difficulty,
            "merkle_root": self.merkle_root,
            "transactions": [tx.to_dict() for tx in self.transactions]
        }

    def to_json(self) -> str:
        """Convert block to JSON"""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: dict) -> 'Block':
        """Create block from dictionary"""
        transactions = [Transaction.from_dict(tx) for tx in data.get("transactions", [])]
        block = cls(
            index=data["index"],
            transactions=transactions,
            previous_hash=data["previous_hash"],
            timestamp=data.get("timestamp"),
            nonce=data.get("nonce", 0),
            difficulty=data.get("difficulty", 1)
        )
        block.hash = data.get("hash", block.hash)
        return block

    def verify(self) -> bool:
        """Verify block integrity"""
        # Verify hash
        if self.hash != self.calculate_hash():
            return False

        # Verify proof of work
        target = "0" * self.difficulty
        if not self.hash.startswith(target):
            return False

        # Verify merkle root
        if self.merkle_root != merkle_root([tx.to_dict() for tx in self.transactions]):
            return False

        # Verify all transactions
        for tx in self.transactions:
            if len(tx.inputs) > 0 and not tx.verify():  # Skip coinbase
                return False

        return True


class Blockchain:
    """
    Manages the blockchain and provides validation
    """

    def __init__(self):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.difficulty = 2
        self.mining_reward = 50.0
        self.utxo_set: dict = {}  # Unspent transaction outputs

        # Create genesis block
        self.create_genesis_block()

    def create_genesis_block(self):
        """Create the first block in the chain"""
        genesis_tx = Transaction.create_coinbase(
            recipient="genesis",
            amount=0,
            block_height=0
        )
        genesis_block = Block(
            index=0,
            transactions=[genesis_tx],
            previous_hash="0",
            difficulty=self.difficulty
        )
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)

    def get_latest_block(self) -> Block:
        """Get the most recent block"""
        return self.chain[-1]

    def add_transaction(self, transaction: Transaction) -> bool:
        """Add transaction to pending pool"""
        # Verify transaction
        if not transaction.verify():
            return False

        # Verify sender has sufficient balance (for non-coinbase)
        if len(transaction.inputs) > 0:
            for inp in transaction.inputs:
                utxo_key = f"{inp.tx_id}:{inp.output_index}"
                if utxo_key not in self.utxo_set:
                    return False

        self.pending_transactions.append(transaction)
        return True

    def mine_pending_transactions(self, miner_address: str) -> Block:
        """
        Mine pending transactions and create new block
        """
        # Create coinbase transaction
        coinbase = Transaction.create_coinbase(
            recipient=miner_address,
            amount=self.mining_reward,
            block_height=len(self.chain)
        )

        # Include pending transactions
        transactions = [coinbase] + self.pending_transactions

        # Create new block
        block = Block(
            index=len(self.chain),
            transactions=transactions,
            previous_hash=self.get_latest_block().hash,
            difficulty=self.difficulty
        )

        # Mine the block
        block.mine_block(self.difficulty)

        # Add to chain
        self.chain.append(block)

        # Update UTXO set
        self._update_utxo(block)

        # Clear pending transactions
        self.pending_transactions = []

        return block

    def _update_utxo(self, block: Block):
        """Update unspent transaction output set"""
        for tx in block.transactions:
            # Remove spent outputs
            for inp in tx.inputs:
                utxo_key = f"{inp.tx_id}:{inp.output_index}"
                if utxo_key in self.utxo_set:
                    del self.utxo_set[utxo_key]

            # Add new outputs
            for idx, output in enumerate(tx.outputs):
                utxo_key = f"{tx.tx_id}:{idx}"
                self.utxo_set[utxo_key] = {
                    "tx_id": tx.tx_id,
                    "output_index": idx,
                    "recipient": output.recipient,
                    "amount": output.amount,
                    "asset_id": output.asset_id
                }

    def get_balance(self, address: str, asset_id: str = "LBTC") -> float:
        """Get balance for an address"""
        balance = 0.0
        for utxo in self.utxo_set.values():
            if utxo["recipient"] == address and utxo["asset_id"] == asset_id:
                balance += utxo["amount"]
        return balance

    def get_utxos_for_address(self, address: str, asset_id: str = "LBTC") -> list:
        """Get all UTXOs for an address"""
        utxos = []
        for utxo_key, utxo in self.utxo_set.items():
            if utxo["recipient"] == address and utxo["asset_id"] == asset_id:
                utxos.append({
                    "utxo_key": utxo_key,
                    **utxo
                })
        return utxos

    def is_valid(self) -> bool:
        """Validate entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Verify block integrity
            if not current_block.verify():
                return False

            # Verify chain linkage
            if current_block.previous_hash != previous_block.hash:
                return False

        return True

    def to_dict(self) -> dict:
        """Convert blockchain to dictionary"""
        return {
            "chain": [block.to_dict() for block in self.chain],
            "difficulty": self.difficulty,
            "mining_reward": self.mining_reward,
            "pending_transactions": [tx.to_dict() for tx in self.pending_transactions]
        }

    def to_json(self) -> str:
        """Convert blockchain to JSON"""
        return json.dumps(self.to_dict(), indent=2)
