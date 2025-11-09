# Liquid Network

A peer-to-peer liquid asset network implementation with support for custom asset issuance, trading, and confidential transactions.

## Features

- **Blockchain Core**: Full blockchain implementation with proof-of-work consensus
- **Liquid Assets**: Issue and transfer custom digital assets
- **P2P Network**: Decentralized peer-to-peer networking layer
- **Wallet Management**: Secure cryptographic wallet with ECDSA signatures
- **REST API**: Complete RESTful API for node interaction
- **CLI Interface**: Command-line tool for all operations
- **UTXO Model**: Unspent transaction output tracking for accurate balance management

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone https://github.com/ArcadiasArchitect/liquid-network.git
cd liquid-network
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install the package:
```bash
pip install -e .
```

## Quick Start

### Start a Node

```bash
# Start node with default configuration
liquid-node node start

# Start node with API server
liquid-node node start --api
```

### Create a Wallet

```bash
# Create new wallet
liquid-node wallet create

# Get wallet address
liquid-node wallet address

# Check balance
liquid-node wallet balance
```

### Issue a Liquid Asset

```bash
# Issue a new asset
liquid-node asset issue "MyToken" 1000000

# List all assets
liquid-node asset list

# Search for assets
liquid-node asset search "MyToken"
```

### Transfer Assets

```bash
# Send LBTC (native token)
liquid-node transaction send <recipient_address> 10.0

# Send custom asset
liquid-node transaction send <recipient_address> 100.0 --asset <asset_id>
```

### Mining

```bash
# Mine a new block
liquid-node mine
```

## API Usage

Start the API server:

```bash
liquid-node api --host 0.0.0.0 --port 8080
```

### API Endpoints

#### Status
- `GET /status` - Get node status
- `GET /info` - Get detailed node information

#### Wallet
- `GET /wallet/address` - Get wallet address
- `GET /wallet/balance` - Get wallet balance
- `GET /wallet/balances` - Get all asset balances
- `POST /wallet/import` - Import wallet from private key
- `GET /wallet/export` - Export wallet private key

#### Blockchain
- `GET /blockchain` - Get entire blockchain
- `GET /blockchain/height` - Get blockchain height
- `GET /blockchain/block/{index}` - Get specific block
- `GET /blockchain/latest` - Get latest block
- `GET /blockchain/validate` - Validate blockchain

#### Transactions
- `POST /transaction/transfer` - Create transfer transaction
- `GET /transaction/pending` - Get pending transactions

#### Mining
- `POST /mine` - Mine a new block

#### Assets
- `POST /asset/issue` - Issue new asset
- `GET /asset/{asset_id}` - Get asset information
- `GET /assets` - List all assets
- `GET /assets/search?query=<name>` - Search assets

#### Network
- `GET /network/peers` - List connected peers
- `POST /network/connect` - Connect to peer

### Example API Calls

```bash
# Get node status
curl http://localhost:8080/status

# Get wallet balance
curl http://localhost:8080/wallet/balance

# Transfer tokens
curl -X POST http://localhost:8080/transaction/transfer \
  -H "Content-Type: application/json" \
  -d '{"recipient": "address123", "amount": 10.0, "asset_id": "LBTC"}'

# Issue new asset
curl -X POST http://localhost:8080/asset/issue \
  -H "Content-Type: application/json" \
  -d '{"asset_name": "MyToken", "total_supply": 1000000}'

# Mine block
curl -X POST http://localhost:8080/mine
```

## Architecture

### Core Components

#### Blockchain Layer (`src/liquid/block.py`)
- Block creation and validation
- Proof-of-work mining
- Chain validation
- UTXO management

#### Transaction Layer (`src/liquid/transaction.py`)
- Transaction creation and signing
- Input/output management
- Asset issuance transactions
- Signature verification

#### Network Layer (`src/liquid/network.py`)
- WebSocket-based P2P communication
- Peer discovery and management
- Block and transaction propagation
- Network message handling

#### Asset Management (`src/liquid/assets.py`)
- Custom asset issuance
- Asset transfer logic
- Balance tracking
- Asset search and discovery

#### Cryptography (`src/liquid/crypto.py`)
- ECDSA key generation
- Digital signatures
- Address generation
- Merkle tree computation

## Configuration

Edit `config.yaml` to customize node settings:

```yaml
network:
  name: "liquid-testnet"
  port: 8333
  max_peers: 50

node:
  data_dir: "./node_data"
  log_level: "INFO"

api:
  host: "0.0.0.0"
  port: 8080

consensus:
  block_time: 60
  difficulty_adjustment_interval: 2016
  initial_difficulty: 1
```

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest

# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_blockchain.py

# Run with coverage
pytest --cov=src tests/
```

### Project Structure

```
liquid-network/
├── src/liquid/           # Main source code
│   ├── __init__.py
│   ├── crypto.py         # Cryptographic utilities
│   ├── transaction.py    # Transaction logic
│   ├── block.py          # Blockchain implementation
│   ├── network.py        # P2P networking
│   ├── assets.py         # Asset management
│   ├── node.py           # Node orchestration
│   ├── api.py            # REST API
│   └── cli.py            # CLI interface
├── tests/                # Test suite
├── config.yaml           # Configuration file
├── requirements.txt      # Dependencies
├── setup.py              # Package setup
└── README.md             # Documentation
```

## Use Cases

### 1. Custom Token Issuance
Issue your own digital assets with custom metadata and total supply.

### 2. Asset Trading
Transfer custom assets between addresses with cryptographic security.

### 3. Private Network
Run a private blockchain network for consortium use cases.

### 4. Development Platform
Build applications on top of the liquid network infrastructure.

## Security Considerations

- **Private Keys**: Always keep private keys secure and backed up
- **Network Security**: Use firewall rules to protect node ports
- **API Access**: Restrict API access to trusted sources
- **Testing**: Run on testnet before production use

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: https://github.com/ArcadiasArchitect/liquid-network/issues
- Documentation: See this README

## Roadmap

- [ ] Confidential transactions
- [ ] Multi-signature support
- [ ] Smart contract integration
- [ ] GUI wallet application
- [ ] Mobile support
- [ ] Cross-chain bridges

---

Built with Python • Powered by Cryptography • Secured by Blockchain