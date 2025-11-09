"""
Command-line interface for Liquid Network
"""

import asyncio
import argparse
import sys
import json
from pathlib import Path

from .node import LiquidNode
from .crypto import Wallet
from .api import run_api


def create_parser():
    """Create CLI argument parser"""
    parser = argparse.ArgumentParser(
        description="Liquid Network - Peer-to-peer liquid asset network"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Node commands
    node_parser = subparsers.add_parser("node", help="Node operations")
    node_subparsers = node_parser.add_subparsers(dest="node_command")

    # Start node
    start_parser = node_subparsers.add_parser("start", help="Start node")
    start_parser.add_argument("--config", help="Config file path")
    start_parser.add_argument("--api", action="store_true", help="Start API server")

    # Node status
    node_subparsers.add_parser("status", help="Get node status")

    # Wallet commands
    wallet_parser = subparsers.add_parser("wallet", help="Wallet operations")
    wallet_subparsers = wallet_parser.add_subparsers(dest="wallet_command")

    # Create wallet
    wallet_subparsers.add_parser("create", help="Create new wallet")

    # Get address
    wallet_subparsers.add_parser("address", help="Get wallet address")

    # Get balance
    balance_parser = wallet_subparsers.add_parser("balance", help="Get wallet balance")
    balance_parser.add_argument("--asset", default="LBTC", help="Asset ID")

    # Export wallet
    wallet_subparsers.add_parser("export", help="Export private key")

    # Import wallet
    import_parser = wallet_subparsers.add_parser("import", help="Import private key")
    import_parser.add_argument("private_key", help="Private key (base64)")

    # Blockchain commands
    blockchain_parser = subparsers.add_parser("blockchain", help="Blockchain operations")
    blockchain_subparsers = blockchain_parser.add_subparsers(dest="blockchain_command")

    # Get blockchain info
    blockchain_subparsers.add_parser("info", help="Get blockchain information")

    # List blocks
    list_parser = blockchain_subparsers.add_parser("list", help="List blocks")
    list_parser.add_argument("--limit", type=int, default=10, help="Number of blocks")

    # Get specific block
    block_parser = blockchain_subparsers.add_parser("block", help="Get block details")
    block_parser.add_argument("index", type=int, help="Block index")

    # Validate blockchain
    blockchain_subparsers.add_parser("validate", help="Validate blockchain")

    # Transaction commands
    tx_parser = subparsers.add_parser("transaction", help="Transaction operations")
    tx_subparsers = tx_parser.add_subparsers(dest="tx_command")

    # Send transaction
    send_parser = tx_subparsers.add_parser("send", help="Send transaction")
    send_parser.add_argument("recipient", help="Recipient address")
    send_parser.add_argument("amount", type=float, help="Amount to send")
    send_parser.add_argument("--asset", default="LBTC", help="Asset ID")

    # List pending
    tx_subparsers.add_parser("pending", help="List pending transactions")

    # Asset commands
    asset_parser = subparsers.add_parser("asset", help="Asset operations")
    asset_subparsers = asset_parser.add_subparsers(dest="asset_command")

    # Issue asset
    issue_parser = asset_subparsers.add_parser("issue", help="Issue new asset")
    issue_parser.add_argument("name", help="Asset name")
    issue_parser.add_argument("supply", type=float, help="Total supply")
    issue_parser.add_argument("--metadata", help="Metadata (JSON)")

    # List assets
    asset_subparsers.add_parser("list", help="List all assets")

    # Get asset info
    info_parser = asset_subparsers.add_parser("info", help="Get asset information")
    info_parser.add_argument("asset_id", help="Asset ID")

    # Search assets
    search_parser = asset_subparsers.add_parser("search", help="Search assets")
    search_parser.add_argument("query", help="Search query")

    # Mining commands
    mine_parser = subparsers.add_parser("mine", help="Mine a new block")

    # Network commands
    network_parser = subparsers.add_parser("network", help="Network operations")
    network_subparsers = network_parser.add_subparsers(dest="network_command")

    # List peers
    network_subparsers.add_parser("peers", help="List connected peers")

    # Connect to peer
    connect_parser = network_subparsers.add_parser("connect", help="Connect to peer")
    connect_parser.add_argument("host", help="Peer host")
    connect_parser.add_argument("port", type=int, help="Peer port")

    # API commands
    api_parser = subparsers.add_parser("api", help="API server operations")
    api_parser.add_argument("--host", default="0.0.0.0", help="API host")
    api_parser.add_argument("--port", type=int, default=8080, help="API port")

    return parser


async def handle_command(args):
    """Handle CLI commands"""
    # Initialize node for most commands
    if args.command in ["node", "wallet", "blockchain", "transaction", "asset", "mine", "network"]:
        node = LiquidNode(config_path=getattr(args, "config", None))

        if args.command == "node":
            await handle_node_command(node, args)
        elif args.command == "wallet":
            await handle_wallet_command(node, args)
        elif args.command == "blockchain":
            await handle_blockchain_command(node, args)
        elif args.command == "transaction":
            await handle_transaction_command(node, args)
        elif args.command == "asset":
            await handle_asset_command(node, args)
        elif args.command == "mine":
            await handle_mine_command(node, args)
        elif args.command == "network":
            await handle_network_command(node, args)

    elif args.command == "api":
        run_api(host=args.host, port=args.port)


async def handle_node_command(node, args):
    """Handle node commands"""
    if args.node_command == "start":
        await node.start()
        print(f"Node started on port {node.config['network']['port']}")

        if args.api:
            print(f"API server starting on port {node.config['api']['port']}")
            run_api(
                host=node.config["api"]["host"],
                port=node.config["api"]["port"]
            )
        else:
            await node.run()

    elif args.node_command == "status":
        status = node.get_status()
        print(json.dumps(status, indent=2))


async def handle_wallet_command(node, args):
    """Handle wallet commands"""
    if args.wallet_command == "create":
        wallet = Wallet()
        print(f"Address: {wallet.get_address()}")
        print(f"Private Key: {wallet.export_private_key()}")
        print("⚠️  Save your private key securely!")

    elif args.wallet_command == "address":
        if not node.wallet:
            node.wallet = Wallet()
        print(f"Address: {node.wallet.get_address()}")

    elif args.wallet_command == "balance":
        if not node.wallet:
            print("Error: No wallet configured")
            return

        balance = node.get_balance(asset_id=args.asset)
        print(f"Balance ({args.asset}): {balance}")

    elif args.wallet_command == "export":
        if not node.wallet:
            print("Error: No wallet configured")
            return

        print(f"Private Key: {node.wallet.export_private_key()}")
        print("⚠️  Keep this key secure!")

    elif args.wallet_command == "import":
        import base64
        try:
            private_key = base64.b64decode(args.private_key)
            node.wallet = Wallet(private_key=private_key)
            print(f"Wallet imported successfully")
            print(f"Address: {node.wallet.get_address()}")
        except Exception as e:
            print(f"Error importing wallet: {e}")


async def handle_blockchain_command(node, args):
    """Handle blockchain commands"""
    if args.blockchain_command == "info":
        info = {
            "height": len(node.blockchain.chain),
            "difficulty": node.blockchain.difficulty,
            "pending_transactions": len(node.blockchain.pending_transactions)
        }
        print(json.dumps(info, indent=2))

    elif args.blockchain_command == "list":
        blocks = node.blockchain.chain[-args.limit:]
        for block in blocks:
            print(f"Block #{block.index}: {block.hash} ({len(block.transactions)} txs)")

    elif args.blockchain_command == "block":
        if 0 <= args.index < len(node.blockchain.chain):
            block = node.blockchain.chain[args.index]
            print(json.dumps(block.to_dict(), indent=2))
        else:
            print(f"Error: Block {args.index} not found")

    elif args.blockchain_command == "validate":
        is_valid = node.blockchain.is_valid()
        print(f"Blockchain valid: {is_valid}")


async def handle_transaction_command(node, args):
    """Handle transaction commands"""
    if args.tx_command == "send":
        if not node.wallet:
            print("Error: No wallet configured")
            return

        try:
            tx = node.asset_manager.transfer_asset(
                sender_wallet=node.wallet,
                recipient_address=args.recipient,
                amount=args.amount,
                asset_id=args.asset
            )
            print(f"Transaction created: {tx.tx_id}")
            print(f"Amount: {args.amount} {args.asset}")
            print(f"Recipient: {args.recipient}")
        except Exception as e:
            print(f"Error: {e}")

    elif args.tx_command == "pending":
        pending = node.blockchain.pending_transactions
        print(f"Pending transactions: {len(pending)}")
        for tx in pending:
            print(f"  {tx.tx_id}")


async def handle_asset_command(node, args):
    """Handle asset commands"""
    if args.asset_command == "issue":
        if not node.wallet:
            print("Error: No wallet configured")
            return

        metadata = json.loads(args.metadata) if args.metadata else None

        try:
            issuance = node.asset_manager.issue_asset(
                asset_name=args.name,
                total_supply=args.supply,
                issuer_wallet=node.wallet,
                metadata=metadata
            )
            print(f"Asset issued successfully!")
            print(f"Asset ID: {issuance.asset_id}")
            print(f"Name: {args.name}")
            print(f"Supply: {args.supply}")
        except Exception as e:
            print(f"Error: {e}")

    elif args.asset_command == "list":
        assets = node.asset_manager.get_all_assets()
        print(f"Total assets: {len(assets)}")
        for asset in assets:
            print(f"\n{asset['asset_name']} ({asset['asset_id']})")
            print(f"  Supply: {asset['total_supply']}")
            print(f"  Issuer: {asset['issuer_address']}")

    elif args.asset_command == "info":
        asset = node.asset_manager.get_asset_info(args.asset_id)
        if asset:
            print(json.dumps(asset, indent=2))
        else:
            print(f"Asset {args.asset_id} not found")

    elif args.asset_command == "search":
        results = node.asset_manager.search_assets(args.query)
        print(f"Found {len(results)} assets")
        for asset in results:
            print(f"\n{asset['asset_name']} ({asset['asset_id']})")


async def handle_mine_command(node, args):
    """Handle mine command"""
    await node.start()
    print("Mining block...")
    block = await node.mine()
    print(f"Block mined successfully!")
    print(f"Block #{block.index}: {block.hash}")
    await node.stop()


async def handle_network_command(node, args):
    """Handle network commands"""
    if args.network_command == "peers":
        await node.start()
        peers = node.network.get_peer_count()
        print(f"Connected peers: {peers}")
        await node.stop()

    elif args.network_command == "connect":
        await node.start()
        success = await node.connect_to_peer(args.host, args.port)
        if success:
            print(f"Connected to {args.host}:{args.port}")
        else:
            print(f"Failed to connect to {args.host}:{args.port}")
        await node.stop()


def main():
    """Main CLI entry point"""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    try:
        asyncio.run(handle_command(args))
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
