"""
REST API for Liquid Network
"""

import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

from .node import LiquidNode
from .crypto import Wallet


# Request/Response models
class TransferRequest(BaseModel):
    recipient: str
    amount: float
    asset_id: str = "LBTC"


class AssetIssuanceRequest(BaseModel):
    asset_name: str
    total_supply: float
    metadata: Optional[dict] = None


class PeerConnectRequest(BaseModel):
    host: str
    port: int


class WalletImportRequest(BaseModel):
    private_key: str


# Create FastAPI app
app = FastAPI(
    title="Liquid Network API",
    description="REST API for Liquid Network node",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global node instance
node: Optional[LiquidNode] = None


@app.on_event("startup")
async def startup_event():
    """Initialize node on startup"""
    global node
    node = LiquidNode()
    await node.start()


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    if node:
        await node.stop()


# Status endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Liquid Network API",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/status")
async def get_status():
    """Get node status"""
    return node.get_status()


@app.get("/info")
async def get_info():
    """Get detailed node information"""
    return {
        "status": node.get_status(),
        "blockchain_info": node.network.get_blockchain_info(),
        "peers": node.network.get_peer_count()
    }


# Wallet endpoints
@app.get("/wallet/address")
async def get_wallet_address():
    """Get node wallet address"""
    if not node.wallet:
        raise HTTPException(status_code=404, detail="No wallet configured")

    return {
        "address": node.wallet.get_address(),
        "public_key": node.wallet.export_public_key()
    }


@app.get("/wallet/balance")
async def get_wallet_balance(asset_id: str = "LBTC"):
    """Get wallet balance"""
    balance = node.get_balance(asset_id=asset_id)
    return {
        "address": node.wallet.get_address(),
        "asset_id": asset_id,
        "balance": balance
    }


@app.get("/wallet/balances")
async def get_all_balances():
    """Get all asset balances"""
    address = node.wallet.get_address()
    balances = node.asset_manager.get_all_balances(address)
    return {
        "address": address,
        "balances": balances
    }


@app.post("/wallet/import")
async def import_wallet(request: WalletImportRequest):
    """Import wallet from private key"""
    import base64
    try:
        private_key = base64.b64decode(request.private_key)
        node.wallet = Wallet(private_key=private_key)
        return {
            "success": True,
            "address": node.wallet.get_address()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid private key: {str(e)}")


@app.get("/wallet/export")
async def export_wallet():
    """Export wallet private key"""
    if not node.wallet:
        raise HTTPException(status_code=404, detail="No wallet configured")

    return {
        "private_key": node.wallet.export_private_key(),
        "address": node.wallet.get_address()
    }


# Blockchain endpoints
@app.get("/blockchain")
async def get_blockchain():
    """Get entire blockchain"""
    return node.blockchain.to_dict()


@app.get("/blockchain/height")
async def get_blockchain_height():
    """Get blockchain height"""
    return {
        "height": len(node.blockchain.chain)
    }


@app.get("/blockchain/block/{index}")
async def get_block(index: int):
    """Get block by index"""
    if index < 0 or index >= len(node.blockchain.chain):
        raise HTTPException(status_code=404, detail="Block not found")

    return node.blockchain.chain[index].to_dict()


@app.get("/blockchain/latest")
async def get_latest_block():
    """Get latest block"""
    return node.blockchain.get_latest_block().to_dict()


@app.get("/blockchain/validate")
async def validate_blockchain():
    """Validate entire blockchain"""
    is_valid = node.blockchain.is_valid()
    return {
        "valid": is_valid
    }


# Transaction endpoints
@app.post("/transaction/transfer")
async def create_transfer(request: TransferRequest):
    """Create and broadcast transfer transaction"""
    try:
        tx = node.asset_manager.transfer_asset(
            sender_wallet=node.wallet,
            recipient_address=request.recipient,
            amount=request.amount,
            asset_id=request.asset_id
        )

        # Broadcast transaction
        await node.network.broadcast_transaction(tx)

        return {
            "success": True,
            "transaction_id": tx.tx_id,
            "transaction": tx.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/transaction/pending")
async def get_pending_transactions():
    """Get pending transactions"""
    return {
        "count": len(node.blockchain.pending_transactions),
        "transactions": [tx.to_dict() for tx in node.blockchain.pending_transactions]
    }


# Mining endpoints
@app.post("/mine")
async def mine_block():
    """Mine a new block"""
    try:
        block = await node.mine()
        return {
            "success": True,
            "block": block.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Asset endpoints
@app.post("/asset/issue")
async def issue_asset(request: AssetIssuanceRequest):
    """Issue a new liquid asset"""
    try:
        issuance = node.asset_manager.issue_asset(
            asset_name=request.asset_name,
            total_supply=request.total_supply,
            issuer_wallet=node.wallet,
            metadata=request.metadata
        )

        return {
            "success": True,
            "asset_id": issuance.asset_id,
            "transaction_id": issuance.tx_id,
            "transaction": issuance.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/asset/{asset_id}")
async def get_asset(asset_id: str):
    """Get asset information"""
    asset = node.asset_manager.get_asset_info(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    return asset


@app.get("/assets")
async def list_assets():
    """List all issued assets"""
    return {
        "count": len(node.asset_manager.assets),
        "assets": node.asset_manager.get_all_assets()
    }


@app.get("/assets/search")
async def search_assets(query: str):
    """Search assets by name"""
    results = node.asset_manager.search_assets(query)
    return {
        "count": len(results),
        "results": results
    }


# Network endpoints
@app.get("/network/peers")
async def get_peers():
    """Get connected peers"""
    return {
        "count": node.network.get_peer_count(),
        "peers": [
            {"address": peer.address()}
            for peer in node.network.peers.values()
        ]
    }


@app.post("/network/connect")
async def connect_peer(request: PeerConnectRequest):
    """Connect to a peer"""
    success = await node.connect_to_peer(request.host, request.port)

    if success:
        return {
            "success": True,
            "peer": f"{request.host}:{request.port}"
        }
    else:
        raise HTTPException(status_code=500, detail="Failed to connect to peer")


def run_api(host: str = "0.0.0.0", port: int = 8080):
    """Run the API server"""
    uvicorn.run(app, host=host, port=port)
