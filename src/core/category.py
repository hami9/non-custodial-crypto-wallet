"""UI-only category model for grouping wallets"""

from dataclasses import dataclass, field
from datetime import datetime
import uuid

from src.core.secret_root import _utc_now, _validate_non_empty


@dataclass
class InterfaceCategory:
    """UI-only grouping for wallets
    Categories do not create cryptographic structures, keys, or addresses,
    and do not affect asset ownership
    """

    category_id: str
    name: str
    created_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        """Validate and normalize interface category fields"""
        self.category_id = _validate_non_empty(self.category_id, "category_id")
        self.name = _validate_non_empty(self.name, "name")
        if not isinstance(self.created_at, datetime):
            raise TypeError("created_at must be a datetime instance")

    @classmethod
    def create(cls, name: str) -> "InterfaceCategory":
        """Create a new interface category with a generated UUID"""
        return cls(category_id=str(uuid.uuid4()), name=name)

    def rename(self, new_name: str) -> None:
        """Rename this category after validating the new name"""
        self.name = _validate_non_empty(new_name, "new_name")
