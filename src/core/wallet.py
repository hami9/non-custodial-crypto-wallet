"""Wallet model and status rules"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid

from src.core.secret_root import _utc_now, _validate_non_empty


class InactiveWalletError(ValueError):
    """Raised when sending from an inactive wallet"""


class WalletStatus(str, Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"


@dataclass
class Wallet:
    wallet_id: str
    root_id: str
    wallet_name: str
    status: WalletStatus = WalletStatus.ACTIVE
    category_id: str | None = None
    created_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        self.wallet_id = _validate_non_empty(self.wallet_id, "wallet_id")
        self.root_id = _validate_non_empty(self.root_id, "root_id")
        self.wallet_name = _validate_non_empty(self.wallet_name, "wallet_name")
        if not isinstance(self.status, WalletStatus):
            raise TypeError("status must be a WalletStatus instance")
        if self.category_id is not None:
            self.category_id = _validate_non_empty(
                self.category_id,
                "category_id",
            )
        if not isinstance(self.created_at, datetime):
            raise TypeError("created_at must be a datetime instance")

    @classmethod
    def create(
        cls,
        root_id: str,
        wallet_name: str,
        status: WalletStatus = WalletStatus.ACTIVE,
        category_id: str | None = None,
    ) -> "Wallet":
        return cls(
            wallet_id=str(uuid.uuid4()),
            root_id=root_id,
            wallet_name=wallet_name,
            status=status,
            category_id=category_id,
        )

    def rename(self, new_name: str) -> None:
        self.wallet_name = _validate_non_empty(new_name, "new_name")

    def activate(self) -> None:
        self.status = WalletStatus.ACTIVE

    def deactivate(self) -> None:
        self.status = WalletStatus.INACTIVE

    def can_send(self) -> bool:
        return self.status is WalletStatus.ACTIVE

    def require_can_send(self) -> None:
        if not self.can_send():
            raise InactiveWalletError(
                f"Wallet '{self.wallet_name}' is Inactive and cannot send"
            )

    def assign_category(self, category_id: str | None) -> None:
        if category_id is None:
            self.category_id = None
            return
        self.category_id = _validate_non_empty(category_id, "category_id")
