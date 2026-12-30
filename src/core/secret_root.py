"""Metadata-only Secret Root model"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _validate_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")
    stripped: str = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} must not be empty")
    return stripped


@dataclass
class SecretRoot:
    """Stores metadata only, no keys or secrets"""

    root_id: str
    label: str
    created_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        self.root_id = _validate_non_empty(self.root_id, "root_id")
        self.label = _validate_non_empty(self.label, "label")
        if not isinstance(self.created_at, datetime):
            raise TypeError("created_at must be a datetime instance")

    @classmethod
    def create(cls, label: str) -> "SecretRoot":
        return cls(root_id=str(uuid.uuid4()), label=label)
