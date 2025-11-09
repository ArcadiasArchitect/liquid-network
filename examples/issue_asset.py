"""
Example of issuing a custom liquid asset
"""

import asyncio
from src.liquid.node import LiquidNode


async def main():
    # Create and start node
    node = LiquidNode()
    await node.start()

    print(f"Node address: {node.wallet.get_address()}")

    # Issue a custom asset
    print("\nIssuing custom asset...")
    issuance = node.asset_manager.issue_asset(
        asset_name="MyToken",
        total_supply=1000000.0,
        issuer_wallet=node.wallet,
        metadata={
            "description": "My custom token",
            "website": "https://example.com",
            "symbol": "MTK"
        }
    )

    print(f"Asset issued!")
    print(f"  Name: {issuance.asset_name}")
    print(f"  Asset ID: {issuance.asset_id}")
    print(f"  Supply: {issuance.total_supply}")

    # Mine block to confirm
    print("\nMining block to confirm issuance...")
    block = await node.mine()
    print(f"Block mined: #{block.index}")

    # Check balance
    balance = node.asset_manager.get_asset_balance(
        node.wallet.get_address(),
        issuance.asset_id
    )
    print(f"\nAsset balance: {balance} {issuance.asset_name}")

    await node.stop()


if __name__ == "__main__":
    asyncio.run(main())
