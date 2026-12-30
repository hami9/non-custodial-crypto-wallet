"""HD wallet account domain model using BIP-84 derivation paths"""

from dataclasses import dataclass, field
from datetime import datetime
import uuid

from src.core.network import Network
from src.core.secret_root import _utc_now, _validate_non_empty

BIP84_PURPOSE: int = 84


@dataclass
class Account:
    """
    An HD account belonging to a wallet under a Secret Root 
    each account receives a unique hardened account index per Secret Root and
    network, matching BIP-84 paths of the form m/84'/coin'/account'
    """

    account_id: str
    wallet_id: str
    root_id: str
    network: Network
    account_index: int
    purpose: int = BIP84_PURPOSE
    has_transaction_history: bool = False
    created_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        """Validate and normalize account fields"""
        self.account_id = _validate_non_empty(self.account_id, "account_id")
        self.wallet_id = _validate_non_empty(self.wallet_id, "wallet_id")
        self.root_id = _validate_non_empty(self.root_id, "root_id")
        if not isinstance(self.network, Network):
            raise TypeError("network must be a Network instance")
        if isinstance(self.account_index, bool) or not isinstance(
            self.account_index,
            int,
        ):
            raise TypeError("account_index must be an integer, not a bool")
        if self.account_index < 0:
            raise ValueError("account_index must be non-negative")
        if isinstance(self.purpose, bool) or not isinstance(self.purpose, int):
            raise TypeError("purpose must be an integer, not a bool")
        if self.purpose <= 0:
            raise ValueError("purpose must be a positive integer")
        if not isinstance(self.has_transaction_history, bool):
            raise TypeError("has_transaction_history must be a bool")
        if not isinstance(self.created_at, datetime):
            raise TypeError("created_at must be a datetime instance")

    @property
    def coin_type(self) -> int:
        """return the BIP-44 coin type derived from the account network"""
        return self.network.coin_type

    @property
    def derivation_path(self) -> str:
        """return the hardened account derivation path"""
        return f"m/{self.purpose}'/{self.coin_type}'/{self.account_index}'"

    @classmethod
    def create(
        cls,
        wallet_id: str,
        root_id: str,
        network: Network,
        account_index: int,
        purpose: int = BIP84_PURPOSE,
    ) -> "Account":
        """Create a new account record with a generated UUID"""
        return cls(
            account_id=str(uuid.uuid4()),
            wallet_id=wallet_id,
            root_id=root_id,
            network=network,
            account_index=account_index,
            purpose=purpose,
        )

    def mark_transaction_history(self) -> None:
        """Mark this account as having observed transaction history"""
        self.has_transaction_history = True
