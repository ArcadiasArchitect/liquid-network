"""
Tests for transaction functionality
"""

import pytest
from src.liquid.transaction import Transaction, TransactionInput, TransactionOutput, AssetIssuance
from src.liquid.crypto import Wallet


def test_transaction_creation():
    """Test transaction creation"""
    inputs = [TransactionInput(tx_id="prev_tx", output_index=0, signature="sig", public_key="pub")]
    outputs = [TransactionOutput(recipient="addr", amount=10.0)]

    tx = Transaction(inputs=inputs, outputs=outputs)

    assert tx.inputs == inputs
    assert tx.outputs == outputs
    assert tx.tx_id is not None


def test_transaction_hash():
    """Test transaction hash calculation"""
    inputs = [TransactionInput(tx_id="prev_tx", output_index=0, signature="sig", public_key="pub")]
    outputs = [TransactionOutput(recipient="addr", amount=10.0)]

    tx1 = Transaction(inputs=inputs, outputs=outputs, timestamp=1000)
    tx2 = Transaction(inputs=inputs, outputs=outputs, timestamp=1000)

    assert tx1.tx_id == tx2.tx_id


def test_transaction_to_dict():
    """Test transaction serialization"""
    inputs = [TransactionInput(tx_id="prev_tx", output_index=0, signature="sig", public_key="pub")]
    outputs = [TransactionOutput(recipient="addr", amount=10.0)]

    tx = Transaction(inputs=inputs, outputs=outputs)
    tx_dict = tx.to_dict()

    assert "tx_id" in tx_dict
    assert "inputs" in tx_dict
    assert "outputs" in tx_dict


def test_transaction_from_dict():
    """Test transaction deserialization"""
    data = {
        "tx_id": "test_id",
        "inputs": [{"tx_id": "prev", "output_index": 0, "signature": "sig", "public_key": "pub"}],
        "outputs": [{"recipient": "addr", "amount": 10.0, "asset_id": "LBTC"}],
        "timestamp": 1000
    }

    tx = Transaction.from_dict(data)
    assert tx.tx_id == "test_id"
    assert len(tx.inputs) == 1
    assert len(tx.outputs) == 1


def test_coinbase_transaction():
    """Test coinbase transaction creation"""
    tx = Transaction.create_coinbase("miner_addr", 50.0, 1)

    assert len(tx.inputs) == 0
    assert len(tx.outputs) == 1
    assert tx.outputs[0].recipient == "miner_addr"
    assert tx.outputs[0].amount == 50.0


def test_asset_issuance():
    """Test asset issuance"""
    wallet = Wallet()
    issuance = AssetIssuance(
        asset_name="TestCoin",
        total_supply=1000.0,
        issuer_address=wallet.get_address(),
        metadata={"description": "Test asset"}
    )

    assert issuance.asset_name == "TestCoin"
    assert issuance.total_supply == 1000.0
    assert issuance.asset_id is not None
    assert len(issuance.outputs) == 1
    assert issuance.outputs[0].amount == 1000.0
