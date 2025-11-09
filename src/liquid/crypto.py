"""
Cryptographic utilities for the Liquid Network
"""

import hashlib
import json
from typing import Any, Dict
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.backends import default_backend
from ecdsa import SigningKey, VerifyingKey, SECP256k1
import base64


class Wallet:
    """
    Manages cryptographic keys for the liquid network
    """

    def __init__(self, private_key: bytes = None):
        if private_key:
            self.private_key = SigningKey.from_string(private_key, curve=SECP256k1)
        else:
            self.private_key = SigningKey.generate(curve=SECP256k1)

        self.public_key = self.private_key.get_verifying_key()

    def get_address(self) -> str:
        """Generate address from public key"""
        pub_key_bytes = self.public_key.to_string()
        sha256_hash = hashlib.sha256(pub_key_bytes).digest()
        ripemd160 = hashlib.new('ripemd160')
        ripemd160.update(sha256_hash)
        return base64.b64encode(ripemd160.digest()).decode('utf-8')

    def sign(self, data: bytes) -> str:
        """Sign data with private key"""
        signature = self.private_key.sign(data)
        return base64.b64encode(signature).decode('utf-8')

    def export_private_key(self) -> str:
        """Export private key as base64"""
        return base64.b64encode(self.private_key.to_string()).decode('utf-8')

    def export_public_key(self) -> str:
        """Export public key as base64"""
        return base64.b64encode(self.public_key.to_string()).decode('utf-8')

    @staticmethod
    def verify_signature(public_key_str: str, signature_str: str, data: bytes) -> bool:
        """Verify signature with public key"""
        try:
            public_key_bytes = base64.b64decode(public_key_str)
            signature_bytes = base64.b64decode(signature_str)
            public_key = VerifyingKey.from_string(public_key_bytes, curve=SECP256k1)
            public_key.verify(signature_bytes, data)
            return True
        except Exception:
            return False


def hash_data(data: Any) -> str:
    """
    Create SHA-256 hash of data
    """
    if isinstance(data, dict):
        data = json.dumps(data, sort_keys=True)
    if isinstance(data, str):
        data = data.encode('utf-8')

    return hashlib.sha256(data).hexdigest()


def merkle_root(transactions: list) -> str:
    """
    Calculate merkle root of transactions
    """
    if not transactions:
        return hash_data("")

    if len(transactions) == 1:
        return hash_data(transactions[0])

    # Create list of transaction hashes
    hashes = [hash_data(tx) for tx in transactions]

    # Build merkle tree
    while len(hashes) > 1:
        if len(hashes) % 2 != 0:
            hashes.append(hashes[-1])

        new_hashes = []
        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            new_hashes.append(hash_data(combined))

        hashes = new_hashes

    return hashes[0]
