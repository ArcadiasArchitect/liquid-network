"""
Example of transferring assets between wallets
"""

import asyncio
from src.liquid.node import LiquidNode
from src.liquid.crypto import Wallet


async def main():
    # Create node
    node = LiquidNode()
    await node.start()

    # Create two wallets
    wallet1 = node.wallet
    wallet2 = Wallet()

    print(f"Wallet 1: {wallet1.get_address()}")
    print(f"Wallet 2: {wallet2.get_address()}")

    # Mine some blocks to wallet 1
    print("\nMining blocks to wallet 1...")
    for i in range(3):
        await node.mine()

    balance1 = node.get_balance()
    print(f"Wallet 1 balance: {balance1} LBTC")

    # Transfer to wallet 2
    print(f"\nTransferring 50 LBTC to wallet 2...")
    tx = node.asset_manager.transfer_asset(
        sender_wallet=wallet1,
        recipient_address=wallet2.get_address(),
        amount=50.0,
        asset_id="LBTC"
    )
    print(f"Transaction created: {tx.tx_id}")

    # Mine block to confirm
    print("\nMining block to confirm transfer...")
    await node.mine()

    # Check balances
    balance1 = node.get_balance(wallet1.get_address())
    balance2 = node.get_balance(wallet2.get_address())

    print(f"\nFinal balances:")
    print(f"  Wallet 1: {balance1} LBTC")
    print(f"  Wallet 2: {balance2} LBTC")

    await node.stop()


if __name__ == "__main__":
    asyncio.run(main())
