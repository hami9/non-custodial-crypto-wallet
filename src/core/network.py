"""Supported blockchain network identifiers and BIP-44 coin types"""

from enum import Enum


class Network(str, Enum):
    """Blockchain networks kept strictly separated across keys and data"""

    BITCOIN_MAINNET = "bitcoin_mainnet"
    BITCOIN_TESTNET = "bitcoin_testnet"

    @property
    def coin_type(self) -> int:
        """Return the BIP-44 coin type index for this network"""
        if self is Network.BITCOIN_MAINNET:
            return 0
        return 1

    @property
    def is_test_network(self) -> bool:
        """Return True when this network is a test network"""
        return self is Network.BITCOIN_TESTNET
