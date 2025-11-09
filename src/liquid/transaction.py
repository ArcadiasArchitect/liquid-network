"""
Transaction model for Liquid Network
"""

import time
import json
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from .crypto import hash_data, Wallet


@dataclass
class TransactionInput:
    """Transaction input referencing previous output"""
    tx_id: str  # Previous transaction ID
    output_index: int  # Index of output in previous transaction
    signature: str  # Signature proving ownership
    public_key: str  # Public key of sender

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TransactionOutput:
    """Transaction output defining recipient and amount"""
    recipient: str  # Address of recipient
    amount: float  # Amount to transfer
    asset_id: str = "LBTC"  # Asset identifier (default: Liquid BTC)

    def to_dict(self) -> dict:
        return asdict(self)


class Transaction:
    """
    Represents a transaction in the Liquid Network
    """

    def __init__(
        self,
        inputs: List[TransactionInput],
        outputs: List[TransactionOutput],
        timestamp: Optional[int] = None,
        tx_id: Optional[str] = None
    ):
        self.inputs = inputs
        self.outputs = outputs
        self.timestamp = timestamp or int(time.time())
        self.tx_id = tx_id or self.calculate_hash()

    def calculate_hash(self) -> str:
        """Calculate transaction hash"""
        tx_data = {
            "inputs": [inp.to_dict() for inp in self.inputs],
            "outputs": [out.to_dict() for out in self.outputs],
            "timestamp": self.timestamp
        }
        return hash_data(tx_data)

    def to_dict(self) -> dict:
        """Convert transaction to dictionary"""
        return {
            "tx_id": self.tx_id,
            "inputs": [inp.to_dict() for inp in self.inputs],
            "outputs": [out.to_dict() for out in self.outputs],
            "timestamp": self.timestamp
        }

    def to_json(self) -> str:
        """Convert transaction to JSON"""
        return json.dumps(self.to_dict(), sort_keys=True)

    @classmethod
    def from_dict(cls, data: dict) -> 'Transaction':
        """Create transaction from dictionary"""
        inputs = [TransactionInput(**inp) for inp in data.get("inputs", [])]
        outputs = [TransactionOutput(**out) for out in data.get("outputs", [])]
        return cls(
            inputs=inputs,
            outputs=outputs,
            timestamp=data.get("timestamp"),
            tx_id=data.get("tx_id")
        )

    def verify(self) -> bool:
        """Verify transaction signatures"""
        for inp in self.inputs:
            # Create data that was signed
            sign_data = {
                "tx_id": inp.tx_id,
                "output_index": inp.output_index,
                "outputs": [out.to_dict() for out in self.outputs],
                "timestamp": self.timestamp
            }
            data_bytes = json.dumps(sign_data, sort_keys=True).encode('utf-8')

            # Verify signature
            if not Wallet.verify_signature(inp.public_key, inp.signature, data_bytes):
                return False

        return True

    @staticmethod
    def create_coinbase(recipient: str, amount: float, block_height: int) -> 'Transaction':
        """Create coinbase transaction for mining reward"""
        output = TransactionOutput(recipient=recipient, amount=amount)
        tx = Transaction(
            inputs=[],  # Coinbase has no inputs
            outputs=[output]
        )
        tx.tx_id = hash_data(f"coinbase_{block_height}_{tx.timestamp}")
        return tx

    def sign_input(self, input_index: int, wallet: Wallet):
        """Sign a transaction input with wallet"""
        if input_index >= len(self.inputs):
            raise ValueError("Input index out of range")

        inp = self.inputs[input_index]

        # Create data to sign
        sign_data = {
            "tx_id": inp.tx_id,
            "output_index": inp.output_index,
            "outputs": [out.to_dict() for out in self.outputs],
            "timestamp": self.timestamp
        }
        data_bytes = json.dumps(sign_data, sort_keys=True).encode('utf-8')

        # Sign and update input
        inp.signature = wallet.sign(data_bytes)
        inp.public_key = wallet.export_public_key()


class AssetIssuance(Transaction):
    """
    Special transaction for issuing new liquid assets
    """

    def __init__(
        self,
        asset_name: str,
        total_supply: float,
        issuer_address: str,
        metadata: Optional[Dict] = None,
        timestamp: Optional[int] = None
    ):
        self.asset_name = asset_name
        self.total_supply = total_supply
        self.issuer_address = issuer_address
        self.metadata = metadata or {}

        # Create asset ID from hash
        asset_data = f"{asset_name}_{issuer_address}_{timestamp or int(time.time())}"
        self.asset_id = hash_data(asset_data)

        # Create output to issuer
        output = TransactionOutput(
            recipient=issuer_address,
            amount=total_supply,
            asset_id=self.asset_id
        )

        super().__init__(
            inputs=[],  # Asset issuance has no inputs
            outputs=[output],
            timestamp=timestamp
        )

    def to_dict(self) -> dict:
        """Convert to dictionary including asset metadata"""
        base_dict = super().to_dict()
        base_dict.update({
            "asset_name": self.asset_name,
            "total_supply": self.total_supply,
            "issuer_address": self.issuer_address,
            "asset_id": self.asset_id,
            "metadata": self.metadata,
            "type": "asset_issuance"
        })
        return base_dict
