from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.api.deps import DatabaseSession
from app.core.identity import OperatorPrincipal, require_capability
from app.db.models.heartbeat import Heartbeat
from app.schemas.heartbeat import HeartbeatCreate, HeartbeatResponse
from app.services.heartbeat_service import create_heartbeat

router = APIRouter()


@router.post("", response_model=HeartbeatResponse, status_code=201)
def create_heartbeat_endpoint(
    heartbeat_data: HeartbeatCreate,
    db: DatabaseSession,
    principal: OperatorPrincipal = Depends(require_capability("heartbeat:write")),
):
    """Create a service heartbeat under an authenticated service principal."""
    return create_heartbeat(db, heartbeat_data)


@router.get("", response_model=List[HeartbeatResponse])
def list_heartbeats(db: DatabaseSession, limit: int = 50):
    """List recent heartbeats for operational visibility."""
    if limit < 1 or limit > 250:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 250")
    stmt = select(Heartbeat).order_by(Heartbeat.heartbeat_at.desc()).limit(limit)
    return db.scalars(stmt).all()
