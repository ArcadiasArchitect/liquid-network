"""
Tests for cryptographic utilities
"""

import pytest
from src.liquid.crypto import Wallet, hash_data, merkle_root


def test_wallet_creation():
    """Test wallet creation"""
    wallet = Wallet()
    assert wallet.private_key is not None
    assert wallet.public_key is not None


def test_wallet_address():
    """Test address generation"""
    wallet = Wallet()
    address = wallet.get_address()
    assert isinstance(address, str)
    assert len(address) > 0


def test_wallet_signing():
    """Test message signing and verification"""
    wallet = Wallet()
    data = b"test message"

    # Sign data
    signature = wallet.sign(data)
    assert isinstance(signature, str)

    # Verify signature
    public_key = wallet.export_public_key()
    assert Wallet.verify_signature(public_key, signature, data)


def test_invalid_signature():
    """Test invalid signature rejection"""
    wallet1 = Wallet()
    wallet2 = Wallet()
    data = b"test message"

    # Sign with wallet1
    signature = wallet1.sign(data)

    # Try to verify with wallet2's public key
    public_key2 = wallet2.export_public_key()
    assert not Wallet.verify_signature(public_key2, signature, data)


def test_hash_data():
    """Test data hashing"""
    data1 = "test"
    data2 = "test"
    data3 = "different"

    hash1 = hash_data(data1)
    hash2 = hash_data(data2)
    hash3 = hash_data(data3)

    assert hash1 == hash2
    assert hash1 != hash3


def test_merkle_root():
    """Test merkle root calculation"""
    transactions = ["tx1", "tx2", "tx3", "tx4"]
    root = merkle_root(transactions)
    assert isinstance(root, str)
    assert len(root) == 64  # SHA-256 hex length


def test_merkle_root_empty():
    """Test merkle root with empty list"""
    root = merkle_root([])
    assert isinstance(root, str)


def test_merkle_root_single():
    """Test merkle root with single transaction"""
    root = merkle_root(["tx1"])
    assert isinstance(root, str)
