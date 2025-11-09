"""
Simple example of running a Liquid Network node
"""

import asyncio
from src.liquid.node import LiquidNode


async def main():
    # Create and start node
    node = LiquidNode()
    await node.start()

    print(f"Node started!")
    print(f"Address: {node.wallet.get_address()}")
    print(f"Network: {node.config['network']['name']}")
    print(f"Port: {node.config['network']['port']}")

    # Mine a few blocks
    print("\nMining 3 blocks...")
    for i in range(3):
        block = await node.mine()
        print(f"Mined block #{block.index}: {block.hash}")

    # Check balance
    balance = node.get_balance()
    print(f"\nCurrent balance: {balance} LBTC")

    # Get status
    status = node.get_status()
    print(f"\nNode status:")
    print(f"  Blockchain height: {status['blockchain']['height']}")
    print(f"  Difficulty: {status['blockchain']['difficulty']}")

    # Keep running
    await node.run()


if __name__ == "__main__":
    asyncio.run(main())
