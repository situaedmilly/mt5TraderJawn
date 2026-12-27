"""Authenticated, immutable GOLDMICRO evidence intake and retrieval."""
from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.api.deps import DatabaseSession
from app.core.identity import OperatorPrincipal, require_capability
from app.db.models.goldmicro_autopsy import GoldmicroAutopsy
from app.services.goldmicro_record import build_goldmicro_record


router = APIRouter()


class GoldmicroAutopsyResponse(BaseModel):
    id: UUID
    source: str
    source_trade_id: str
    broker_symbol: str
    reference_symbol: str
    direction: str
    payload_sha256: str
    source_payload: dict[str, Any]
    trading_case: dict[str, Any]
    ingested_by_subject: str | None
    ingested_by_issuer: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


@router.post("", response_model=GoldmicroAutopsyResponse, status_code=201)
def ingest_goldmicro_autopsy(
    payload: dict[str, Any],
    response: Response,
    db: DatabaseSession,
    principal: OperatorPrincipal = Depends(require_capability("goldmicro:write")),
):
    """Persist one source autopsy without granting trading authority.

    Exact duplicate content is idempotent. Reuse of a source trade identity
    with different content is rejected and never overwrites the original.
    """
    try:
        record = build_goldmicro_record(payload)
        record["ingested_by_subject"] = principal.subject
        record["ingested_by_issuer"] = principal.issuer
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    statement = (
        pg_insert(GoldmicroAutopsy)
        .values(**record)
        .on_conflict_do_nothing(index_elements=["source", "source_trade_id"])
        .returning(GoldmicroAutopsy.id)
    )
    inserted_id = db.execute(statement).scalar_one_or_none()
    if inserted_id is not None:
        db.commit()
        stored = db.get(GoldmicroAutopsy, inserted_id)
        response.status_code = 201
        return stored

    db.rollback()
    existing = db.scalar(
        select(GoldmicroAutopsy).where(
            GoldmicroAutopsy.source == record["source"],
            GoldmicroAutopsy.source_trade_id == record["source_trade_id"],
        )
    )
    if existing is None:
        raise HTTPException(
            status_code=503,
            detail="Evidence conflict could not be reconciled; retry safely",
        )
    if existing.payload_sha256 != record["payload_sha256"]:
        raise HTTPException(
            status_code=409,
            detail=(
                "Source trade identity already exists with different evidence; "
                "the original record was retained unchanged"
            ),
        )
    response.status_code = 200
    return existing


@router.get("", response_model=list[GoldmicroAutopsyResponse])
def list_goldmicro_autopsies(
    db: DatabaseSession,
    limit: int = Query(default=50, ge=1, le=250),
    offset: int = Query(default=0, ge=0),
    principal: OperatorPrincipal = Depends(require_capability("goldmicro:read")),
):
    """List immutable GOLDMICRO reconstruction records."""
    statement = (
        select(GoldmicroAutopsy)
        .order_by(GoldmicroAutopsy.created_at.desc(), GoldmicroAutopsy.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return db.scalars(statement).all()
