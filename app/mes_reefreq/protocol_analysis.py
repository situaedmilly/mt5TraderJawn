"""Protocol-bound recurrence analysis; rejects observations outside the frozen spec."""
from dataclasses import dataclass
from decimal import Decimal

from .protocol import ResearchProtocol
from .recurrence import RecurrenceObservation, RecurrenceSummary, analyze_recurrence


@dataclass(frozen=True)
class ProtocolRecurrenceResult:
    protocol_id: str
    protocol_version: str
    protocol_digest: str
    accepted_observations: int
    summaries: tuple[RecurrenceSummary, ...]


def analyze_protocol_recurrence(
    protocol: ResearchProtocol,
    observations: list[RecurrenceObservation],
) -> ProtocolRecurrenceResult:
    """Run recurrence only under the exact parameter set bound by protocol_digest."""
    if protocol.instrument not in {"SPY", "MES"}:
        raise ValueError("protocol instrument must be SPY or MES")
    if not observations:
        return ProtocolRecurrenceResult(
            protocol.protocol_id, protocol.version, protocol.protocol_digest, 0, ()
        )

    for item in observations:
        if item.instrument != protocol.instrument:
            raise ValueError("observation instrument does not match research protocol")
        if item.event_key != protocol.event_signature:
            raise ValueError("observation event signature does not match research protocol")
        if item.target_distance != protocol.target_distance:
            raise ValueError("observation target distance does not match research protocol")
        if item.adverse_distance != protocol.adverse_distance:
            raise ValueError("observation adverse distance does not match research protocol")
        if item.distance_unit != protocol.outcome_unit:
            raise ValueError("observation distance unit does not match research protocol")
        if item.session_scope != protocol.session_scope:
            raise ValueError("observation session scope does not match research protocol")
        if not protocol.applies_at(item.observed_at):
            raise ValueError("observation timestamp is outside protocol validity window")

    summaries = analyze_recurrence(
        observations,
        analysis_window_seconds=Decimal(protocol.recurrence_window_seconds),
        min_occurrences=protocol.minimum_occurrences,
    )
    return ProtocolRecurrenceResult(
        protocol.protocol_id,
        protocol.version,
        protocol.protocol_digest,
        len(observations),
        summaries,
    )
