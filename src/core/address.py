"""Address domain model linked to an HD account"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum
import uuid

from src.core.network import Network
from src.core.secret_root import _utc_now, _validate_non_empty


class AddressChain(IntEnum):
    """BIP-44 change level distinguishing receiving and change addresses"""

    EXTERNAL = 0
    INTERNAL = 1


@dataclass
class Address:
    """An address record belonging to a specific account and network"""

    address_id: str
    account_id: str
    network: Network
    value: str
    chain: AddressChain
    address_index: int
    derivation_path: str
    is_used: bool = False
    created_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        """Validate and normalize address fields"""
        self.address_id = _validate_non_empty(self.address_id, "address_id")
        self.account_id = _validate_non_empty(self.account_id, "account_id")
        self.value = _validate_non_empty(self.value, "value")
        self.derivation_path = _validate_non_empty(
            self.derivation_path,
            "derivation_path",
        )
        if not self.derivation_path.startswith("m/"):
            raise ValueError("derivation_path must start with 'm/'.")
        if not isinstance(self.network, Network):
            raise TypeError("network must be a Network instance")
        if not isinstance(self.chain, AddressChain):
            raise TypeError("chain must be an AddressChain instance")
        if isinstance(self.address_index, bool) or not isinstance(
            self.address_index,
            int,
        ):
            raise TypeError("address_index must be an integer, not a bool")
        if self.address_index < 0:
            raise ValueError("address_index must be non-negative.")
        if not isinstance(self.is_used, bool):
            raise TypeError("is_used must be a bool")
        if not isinstance(self.created_at, datetime):
            raise TypeError("created_at must be a datetime instance")

    @classmethod
    def create(
        cls,
        account_id: str,
        network: Network,
        value: str,
        chain: AddressChain,
        address_index: int,
        derivation_path: str,
    ) -> "Address":
        """Create a new address record with a generated UUID"""
        return cls(
            address_id=str(uuid.uuid4()),
            account_id=account_id,
            network=network,
            value=value,
            chain=chain,
            address_index=address_index,
            derivation_path=derivation_path,
        )

    def mark_used(self) -> None:
        """Mark this address as having been used"""
        self.is_used = True
