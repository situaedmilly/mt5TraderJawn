"""Credential-free provider preflight contracts; no network client is bundled.

A concrete provider gateway must be injected by an operator after credentials,
exchange entitlements, and vendor terms are independently established.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Protocol, Sequence


class EntitlementState(str, Enum):
    VERIFIED = "verified"
    DENIED = "denied"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class DatasetDescriptor:
    dataset: str
    description: str = ""


@dataclass(frozen=True)
class SymbolResolution:
    requested: str
    resolved: str | None
    status: str
    instrument: str


@dataclass(frozen=True)
class Entitlement:
    dataset: str
    schema: str
    symbols: tuple[str, ...]
    state: EntitlementState
    evidence: str


@dataclass(frozen=True)
class ProviderRequest:
    dataset: str
    schema: str
    symbols: tuple[str, ...]
    start: str
    end: str


@dataclass(frozen=True)
class ProviderPreflight:
    provider: str
    request: ProviderRequest
    available_datasets: tuple[str, ...]
    symbol_resolutions: tuple[SymbolResolution, ...]
    entitlement: Entitlement
    ready: bool
    blockers: tuple[str, ...]


class ProviderGateway(Protocol):
    """Narrow seam implemented by a separately configured provider SDK wrapper."""

    def list_datasets(self) -> Sequence[DatasetDescriptor]: ...
    def resolve_symbols(self, dataset: str, symbols: Sequence[str]) -> Sequence[SymbolResolution]: ...
    def check_entitlement(self, request: ProviderRequest) -> Entitlement: ...


class DatabentoAdapter:
    """Databento-specific preflight; deliberately does not import or instantiate SDK."""

    provider_name = "databento"

    def __init__(self, gateway: ProviderGateway):
        self._gateway = gateway

    def preflight(self, request: ProviderRequest) -> ProviderPreflight:
        if not request.dataset.strip() or not request.schema.strip():
            raise ValueError("dataset and schema must be explicit")
        if not request.symbols or any(not symbol.strip() for symbol in request.symbols):
            raise ValueError("at least one explicit non-empty symbol is required")
        if not request.start.strip() or not request.end.strip() or request.start >= request.end:
            raise ValueError("explicit ordered start and end bounds are required")

        datasets = tuple(self._gateway.list_datasets())
        available = tuple(sorted(item.dataset for item in datasets))
        blockers: list[str] = []
        if request.dataset not in available:
            blockers.append("requested dataset is not present in provider metadata")

        resolutions = tuple(self._gateway.resolve_symbols(request.dataset, request.symbols))
        by_requested = {item.requested: item for item in resolutions}
        for symbol in request.symbols:
            item = by_requested.get(symbol)
            if item is None or item.status.lower() not in {"success", "resolved"} or not item.resolved:
                blockers.append(f"symbol resolution not verified: {symbol}")

        entitlement = self._gateway.check_entitlement(request)
        if entitlement.state != EntitlementState.VERIFIED:
            blockers.append(f"dataset/schema entitlement is {entitlement.state.value}")
        if entitlement.dataset != request.dataset or entitlement.schema != request.schema:
            blockers.append("entitlement evidence does not match requested dataset/schema")
        if set(entitlement.symbols) != set(request.symbols):
            blockers.append("entitlement evidence does not match requested symbols")
        if not entitlement.evidence.strip():
            blockers.append("entitlement evidence reference is missing")

        return ProviderPreflight(
            provider=self.provider_name,
            request=request,
            available_datasets=available,
            symbol_resolutions=resolutions,
            entitlement=entitlement,
            ready=not blockers,
            blockers=tuple(blockers),
        )
