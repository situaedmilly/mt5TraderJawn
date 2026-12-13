"""Typed pairing from normalized market records into cross-market measurements."""
from decimal import Decimal
from .marketdata import Instrument, MarketEventType, MarketDataRecord
from .translation import PairObservation
from .basis import BasisObservation

def pair_spy_mes(
    spy: MarketDataRecord, mes: MarketDataRecord, *, max_skew_ms: Decimal,
) -> PairObservation:
    """Build a synchronized SPY/MES trade pair or reject incompatible inputs."""
    if spy.instrument != Instrument.SPY or spy.event_type != MarketEventType.TRADE:
        raise ValueError("SPY input must be an SPY trade record")
    if mes.instrument != Instrument.MES or mes.event_type != MarketEventType.TRADE:
        raise ValueError("MES input must be an MES trade record")
    if spy.session_id != mes.session_id:
        raise ValueError("SPY/MES session identifiers do not match")
    if spy.price is None or mes.price is None or mes.contract_month is None:
        raise ValueError("paired SPY/MES records require prices and MES contract month")
    return PairObservation(
        spy_observed_at=spy.event_at, mes_observed_at=mes.event_at,
        max_skew_ms=max_skew_ms, spy_price=spy.price, mes_price=mes.price,
        source_spy=f"{spy.source}:{spy.event_id}",
        source_mes=f"{mes.source}:{mes.event_id}",
        contract_month=mes.contract_month,
    )

def pair_spx_mes_basis(
    spx: MarketDataRecord, mes: MarketDataRecord, *, max_skew_ms: Decimal,
) -> BasisObservation:
    """Build a cash-index/MES basis observation; basis evaluator owns acceptance."""
    if spx.instrument != Instrument.SPX or spx.event_type != MarketEventType.INDEX:
        raise ValueError("cash-index input must be an SPX index record")
    if mes.instrument != Instrument.MES or mes.event_type != MarketEventType.TRADE:
        raise ValueError("MES basis input must be an MES trade record")
    if spx.price is None or mes.price is None or mes.contract_month is None:
        raise ValueError("SPX/MES basis inputs require prices and MES contract month")
    return BasisObservation(
        observed_at_index=spx.event_at, observed_at_mes=mes.event_at,
        cash_index_level=spx.price, mes_price=mes.price,
        contract_month=mes.contract_month,
        index_source=f"{spx.source}:{spx.event_id}",
        mes_source=f"{mes.source}:{mes.event_id}",
        session_id_index=spx.session_id, session_id_mes=mes.session_id,
        max_skew_ms=max_skew_ms,
    )
