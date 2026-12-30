"""Supported blockchain networks"""

from enum import Enum


class Network(str, Enum):
    BITCOIN_MAINNET = "bitcoin_mainnet"
    BITCOIN_TESTNET = "bitcoin_testnet"

    @property
    def coin_type(self) -> int:
        if self is Network.BITCOIN_MAINNET:
            return 0
        return 1

    @property
    def is_test_network(self) -> bool:
        return self is Network.BITCOIN_TESTNET
