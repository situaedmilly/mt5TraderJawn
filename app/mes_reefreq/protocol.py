"""Immutable, predeclared research protocol; no strategy defaults or signal authority."""
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any


def _aware(value: datetime, label: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{label} must be timezone-aware")


@dataclass(frozen=True)
class ProtocolParameter:
    name: str
    value: Decimal
    unit: str

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.unit.strip():
            raise ValueError("parameter name and unit are required")
        if not isinstance(self.value, Decimal) or not self.value.is_finite() or self.value <= 0:
            raise ValueError("protocol parameter values must be finite and positive")


@dataclass(frozen=True)
class ResearchProtocol:
    """A fully specified protocol frozen before observations are evaluated."""

    protocol_id: str
    version: str
    instrument: str
    event_signature: str
    parameters: tuple[ProtocolParameter, ...]
    recurrence_window_seconds: int
    minimum_occurrences: int
    target_distance: Decimal
    adverse_distance: Decimal
    outcome_window_seconds: int
    outcome_unit: str
    session_scope: str
    valid_from: datetime
    valid_until: datetime
    source_reference: str

    def __post_init__(self) -> None:
        required = (
            self.protocol_id, self.version, self.instrument, self.event_signature,
            self.outcome_unit, self.session_scope, self.source_reference,
        )
        if any(not item.strip() for item in required):
            raise ValueError("protocol identity, event, units, session, and source reference are required")
        _aware(self.valid_from, "valid_from")
        _aware(self.valid_until, "valid_until")
        if self.valid_until <= self.valid_from:
            raise ValueError("valid_until must be after valid_from")
        if self.recurrence_window_seconds <= 0 or self.outcome_window_seconds <= 0:
            raise ValueError("recurrence and outcome windows must be explicit positive seconds")
        if self.minimum_occurrences < 2:
            raise ValueError("minimum_occurrences must be at least two")
        if not self.parameters:
            raise ValueError("at least one explicit event parameter is required")
        names = [item.name for item in self.parameters]
        if len(names) != len(set(names)):
            raise ValueError("protocol parameter names must be unique")
        for label, value in (("target_distance", self.target_distance), ("adverse_distance", self.adverse_distance)):
            if not isinstance(value, Decimal) or not value.is_finite() or value <= 0:
                raise ValueError(f"{label} must be finite and positive")

    def canonical_payload(self) -> dict[str, Any]:
        return {
            "protocol_id": self.protocol_id,
            "version": self.version,
            "instrument": self.instrument,
            "event_signature": self.event_signature,
            "parameters": [
                {"name": p.name, "value": str(p.value), "unit": p.unit}
                for p in sorted(self.parameters, key=lambda p: p.name)
            ],
            "recurrence_window_seconds": self.recurrence_window_seconds,
            "minimum_occurrences": self.minimum_occurrences,
            "target_distance": str(self.target_distance),
            "adverse_distance": str(self.adverse_distance),
            "outcome_window_seconds": self.outcome_window_seconds,
            "outcome_unit": self.outcome_unit,
            "session_scope": self.session_scope,
            "valid_from": self.valid_from.isoformat(),
            "valid_until": self.valid_until.isoformat(),
            "source_reference": self.source_reference,
        }

    @property
    def protocol_digest(self) -> str:
        encoded = json.dumps(self.canonical_payload(), sort_keys=True, separators=(",", ":")).encode()
        return hashlib.sha256(encoded).hexdigest()

    def applies_at(self, observed_at: datetime) -> bool:
        _aware(observed_at, "observed_at")
        return self.valid_from <= observed_at < self.valid_until
