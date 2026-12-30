"""Metadata-only model for an independent Secret Root reference."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid


def _utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def _validate_non_empty(value: str, field_name: str) -> str:
    """Validate that a field is a non-empty string and trim whitespace."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")
    stripped: str = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} must not be empty.")
    return stripped


@dataclass
class SecretRoot:
    """Reference metadata for a Secret Root managed outside core models.

    This model intentionally stores no mnemonic, entropy, seed, or private key.
    """

    root_id: str
    label: str
    created_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        """Validate and normalize Secret Root metadata fields."""
        self.root_id = _validate_non_empty(self.root_id, "root_id")
        self.label = _validate_non_empty(self.label, "label")
        if not isinstance(self.created_at, datetime):
            raise TypeError("created_at must be a datetime instance.")

    @classmethod
    def create(cls, label: str) -> "SecretRoot":
        """Create a new Secret Root metadata record with a generated UUID."""
        return cls(root_id=str(uuid.uuid4()), label=label)
