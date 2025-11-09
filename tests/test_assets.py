"""
Tests for asset management
"""

import pytest
from src.liquid.block import Blockchain
from src.liquid.assets import AssetManager
from src.liquid.crypto import Wallet


def test_asset_issuance():
    """Test issuing new asset"""
    blockchain = Blockchain()
    asset_manager = AssetManager(blockchain)
    wallet = Wallet()

    issuance = asset_manager.issue_asset(
        asset_name="TestCoin",
        total_supply=1000.0,
        issuer_wallet=wallet,
        metadata={"description": "Test asset"}
    )

    assert issuance.asset_name == "TestCoin"
    assert issuance.total_supply == 1000.0


def test_asset_invalid_name():
    """Test asset issuance with invalid name"""
    blockchain = Blockchain()
    asset_manager = AssetManager(blockchain)
    wallet = Wallet()

    with pytest.raises(ValueError):
        asset_manager.issue_asset(
            asset_name="A" * 100,  # Too long
            total_supply=1000.0,
            issuer_wallet=wallet
        )


def test_asset_invalid_supply():
    """Test asset issuance with invalid supply"""
    blockchain = Blockchain()
    asset_manager = AssetManager(blockchain)
    wallet = Wallet()

    with pytest.raises(ValueError):
        asset_manager.issue_asset(
            asset_name="TestCoin",
            total_supply=-100.0,  # Negative
            issuer_wallet=wallet
        )


def test_asset_transfer():
    """Test transferring assets"""
    blockchain = Blockchain()
    asset_manager = AssetManager(blockchain)
    wallet1 = Wallet()
    wallet2 = Wallet()

    # Issue asset
    issuance = asset_manager.issue_asset(
        asset_name="TestCoin",
        total_supply=1000.0,
        issuer_wallet=wallet1
    )

    # Mine to confirm issuance
    blockchain.mine_pending_transactions(wallet1.get_address())

    # Transfer asset
    asset_id = issuance.asset_id
    tx = asset_manager.transfer_asset(
        sender_wallet=wallet1,
        recipient_address=wallet2.get_address(),
        amount=100.0,
        asset_id=asset_id
    )

    assert tx is not None
    assert len(tx.outputs) >= 1


def test_insufficient_balance():
    """Test transfer with insufficient balance"""
    blockchain = Blockchain()
    asset_manager = AssetManager(blockchain)
    wallet1 = Wallet()
    wallet2 = Wallet()

    with pytest.raises(ValueError):
        asset_manager.transfer_asset(
            sender_wallet=wallet1,
            recipient_address=wallet2.get_address(),
            amount=100.0,
            asset_id="LBTC"
        )


def test_get_all_assets():
    """Test listing all assets"""
    blockchain = Blockchain()
    asset_manager = AssetManager(blockchain)
    wallet = Wallet()

    # Issue multiple assets
    asset_manager.issue_asset("Coin1", 1000.0, wallet)
    blockchain.mine_pending_transactions(wallet.get_address())

    asset_manager.issue_asset("Coin2", 2000.0, wallet)
    blockchain.mine_pending_transactions(wallet.get_address())

    # Reload assets
    asset_manager._load_assets()

    assets = asset_manager.get_all_assets()
    assert len(assets) >= 2


def test_search_assets():
    """Test searching assets"""
    blockchain = Blockchain()
    asset_manager = AssetManager(blockchain)
    wallet = Wallet()

    # Issue assets
    asset_manager.issue_asset("TestCoin", 1000.0, wallet)
    blockchain.mine_pending_transactions(wallet.get_address())

    # Reload and search
    asset_manager._load_assets()
    results = asset_manager.search_assets("Test")

    assert len(results) >= 1
    assert results[0]["asset_name"] == "TestCoin"
