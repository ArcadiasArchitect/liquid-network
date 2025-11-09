"""
Asset management for Liquid Network
"""

import json
import logging
from typing import Dict, List, Optional
from .transaction import AssetIssuance, Transaction, TransactionInput, TransactionOutput
from .crypto import Wallet

logger = logging.getLogger(__name__)


class AssetManager:
    """
    Manages liquid assets on the network
    """

    def __init__(self, blockchain):
        self.blockchain = blockchain
        self.assets: Dict[str, dict] = {}
        self._load_assets()

    def _load_assets(self):
        """Load all issued assets from blockchain"""
        for block in self.blockchain.chain:
            for tx in block.transactions:
                if hasattr(tx, 'asset_id') and hasattr(tx, 'asset_name'):
                    # This is an asset issuance
                    self.assets[tx.asset_id] = {
                        "asset_id": tx.asset_id,
                        "asset_name": tx.asset_name,
                        "total_supply": tx.total_supply,
                        "issuer_address": tx.issuer_address,
                        "metadata": getattr(tx, 'metadata', {}),
                        "block_height": block.index,
                        "timestamp": tx.timestamp
                    }

    def issue_asset(
        self,
        asset_name: str,
        total_supply: float,
        issuer_wallet: Wallet,
        metadata: Optional[Dict] = None
    ) -> AssetIssuance:
        """
        Issue a new liquid asset
        """
        # Validate asset name
        if len(asset_name) > 32:
            raise ValueError("Asset name too long (max 32 characters)")

        if total_supply <= 0:
            raise ValueError("Total supply must be positive")

        # Create issuance transaction
        issuer_address = issuer_wallet.get_address()
        issuance = AssetIssuance(
            asset_name=asset_name,
            total_supply=total_supply,
            issuer_address=issuer_address,
            metadata=metadata
        )

        # Add to blockchain
        if self.blockchain.add_transaction(issuance):
            logger.info(f"Issued new asset: {asset_name} ({issuance.asset_id})")
            return issuance
        else:
            raise RuntimeError("Failed to add asset issuance to blockchain")

    def transfer_asset(
        self,
        sender_wallet: Wallet,
        recipient_address: str,
        amount: float,
        asset_id: str = "LBTC"
    ) -> Transaction:
        """
        Transfer assets from sender to recipient
        """
        sender_address = sender_wallet.get_address()

        # Get sender's UTXOs for this asset
        utxos = self.blockchain.get_utxos_for_address(sender_address, asset_id)

        # Calculate total available
        total_available = sum(utxo["amount"] for utxo in utxos)

        if total_available < amount:
            raise ValueError(f"Insufficient balance. Available: {total_available}, Required: {amount}")

        # Select UTXOs to spend
        inputs = []
        input_total = 0.0
        for utxo in utxos:
            if input_total >= amount:
                break

            # Create input
            tx_input = TransactionInput(
                tx_id=utxo["tx_id"],
                output_index=utxo["output_index"],
                signature="",  # Will be signed later
                public_key=""
            )
            inputs.append(tx_input)
            input_total += utxo["amount"]

        # Create outputs
        outputs = [
            TransactionOutput(
                recipient=recipient_address,
                amount=amount,
                asset_id=asset_id
            )
        ]

        # Add change output if necessary
        if input_total > amount:
            change = input_total - amount
            outputs.append(
                TransactionOutput(
                    recipient=sender_address,
                    amount=change,
                    asset_id=asset_id
                )
            )

        # Create transaction
        transaction = Transaction(inputs=inputs, outputs=outputs)

        # Sign all inputs
        for i in range(len(inputs)):
            transaction.sign_input(i, sender_wallet)

        # Add to blockchain
        if self.blockchain.add_transaction(transaction):
            logger.info(f"Created transfer transaction: {transaction.tx_id}")
            return transaction
        else:
            raise RuntimeError("Failed to add transaction to blockchain")

    def get_asset_info(self, asset_id: str) -> Optional[dict]:
        """Get information about an asset"""
        return self.assets.get(asset_id)

    def get_all_assets(self) -> List[dict]:
        """Get list of all issued assets"""
        return list(self.assets.values())

    def get_asset_balance(self, address: str, asset_id: str) -> float:
        """Get balance of specific asset for address"""
        return self.blockchain.get_balance(address, asset_id)

    def get_all_balances(self, address: str) -> Dict[str, float]:
        """Get all asset balances for address"""
        balances = {}

        # Check LBTC
        lbtc_balance = self.blockchain.get_balance(address, "LBTC")
        if lbtc_balance > 0:
            balances["LBTC"] = lbtc_balance

        # Check all other assets
        for asset_id in self.assets:
            balance = self.blockchain.get_balance(address, asset_id)
            if balance > 0:
                balances[asset_id] = balance

        return balances

    def search_assets(self, query: str) -> List[dict]:
        """Search assets by name"""
        results = []
        query_lower = query.lower()

        for asset in self.assets.values():
            if query_lower in asset["asset_name"].lower():
                results.append(asset)

        return results
