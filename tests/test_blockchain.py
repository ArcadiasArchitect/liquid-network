"""
Tests for blockchain functionality
"""

import pytest
from src.liquid.block import Block, Blockchain
from src.liquid.transaction import Transaction, TransactionInput, TransactionOutput
from src.liquid.crypto import Wallet


def test_block_creation():
    """Test block creation"""
    tx = Transaction.create_coinbase("addr", 50.0, 0)
    block = Block(
        index=0,
        transactions=[tx],
        previous_hash="0",
        difficulty=1
    )

    assert block.index == 0
    assert len(block.transactions) == 1
    assert block.hash is not None


def test_block_mining():
    """Test block mining"""
    tx = Transaction.create_coinbase("addr", 50.0, 0)
    block = Block(
        index=0,
        transactions=[tx],
        previous_hash="0",
        difficulty=2
    )

    block.mine_block(2)
    assert block.hash.startswith("00")


def test_block_verification():
    """Test block verification"""
    tx = Transaction.create_coinbase("addr", 50.0, 0)
    block = Block(
        index=0,
        transactions=[tx],
        previous_hash="0",
        difficulty=1
    )

    block.mine_block(1)
    assert block.verify()


def test_blockchain_creation():
    """Test blockchain initialization"""
    blockchain = Blockchain()

    assert len(blockchain.chain) == 1  # Genesis block
    assert blockchain.chain[0].index == 0


def test_blockchain_add_transaction():
    """Test adding transaction to blockchain"""
    blockchain = Blockchain()
    wallet = Wallet()

    # Mine a block to get some coins
    blockchain.mine_pending_transactions(wallet.get_address())

    # Now we have coins in UTXO set
    balance = blockchain.get_balance(wallet.get_address())
    assert balance > 0


def test_blockchain_mining():
    """Test mining blocks"""
    blockchain = Blockchain()
    wallet = Wallet()

    initial_length = len(blockchain.chain)
    blockchain.mine_pending_transactions(wallet.get_address())

    assert len(blockchain.chain) == initial_length + 1
    assert blockchain.get_balance(wallet.get_address()) > 0


def test_blockchain_validation():
    """Test blockchain validation"""
    blockchain = Blockchain()

    assert blockchain.is_valid()

    # Mine some blocks
    wallet = Wallet()
    blockchain.mine_pending_transactions(wallet.get_address())
    blockchain.mine_pending_transactions(wallet.get_address())

    assert blockchain.is_valid()


def test_utxo_tracking():
    """Test UTXO set management"""
    blockchain = Blockchain()
    wallet = Wallet()

    # Mine block
    blockchain.mine_pending_transactions(wallet.get_address())

    # Check UTXO set
    utxos = blockchain.get_utxos_for_address(wallet.get_address())
    assert len(utxos) > 0
    assert utxos[0]["amount"] == blockchain.mining_reward
