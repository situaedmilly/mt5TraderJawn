from datetime import datetime, timezone
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import DatabaseSession
from app.core.identity import OperatorPrincipal, require_capability
from app.db.models.proposal_review import ProposalReview
from app.db.models.trade_proposal import TradeProposal
from app.schemas.proposal import (
    ProposalCreate,
    ProposalResponse,
    ProposalReviewCreate,
    ProposalReviewResponse,
)

router = APIRouter()


@router.post("", response_model=ProposalResponse, status_code=201)
def create_proposal(
    proposal_data: ProposalCreate,
    db: DatabaseSession,
    principal: OperatorPrincipal = Depends(require_capability("proposal:write")),
):
    """Create a proposal under an authenticated operator identity."""
    proposal = TradeProposal(**proposal_data.model_dump())
    db.add(proposal)
    db.commit()
    db.refresh(proposal)
    return proposal


@router.get("", response_model=List[ProposalResponse])
def list_proposals(
    db: DatabaseSession,
    status: str | None = None,
    limit: int = 100,
    principal: OperatorPrincipal = Depends(require_capability("proposal:read")),
):
    """List proposals for an authenticated principal."""
    if limit < 1 or limit > 250:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 250")
    stmt = select(TradeProposal).order_by(TradeProposal.created_at.desc())
    if status:
        stmt = stmt.where(TradeProposal.proposal_status == status)
    return db.scalars(stmt.limit(limit)).all()


@router.post(
    "/{proposal_id}/review",
    response_model=ProposalReviewResponse,
    status_code=201,
)
def review_proposal(
    proposal_id: UUID,
    review_data: ProposalReviewCreate,
    db: DatabaseSession,
    principal: OperatorPrincipal = Depends(require_capability("proposal:review")),
):
    """Record a proposal review and its verified reviewer identity."""
    if review_data.decision not in {"approved", "rejected"}:
        raise HTTPException(status_code=422, detail="decision must be approved or rejected")
    proposal = db.get(TradeProposal, proposal_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    if proposal.proposal_status != "pending":
        raise HTTPException(status_code=409, detail="Only pending proposals may be reviewed")

    proposal.proposal_status = review_data.decision
    review = ProposalReview(
        proposal_id=proposal_id,
        decision=review_data.decision,
        review_note=review_data.review_note,
        reviewer_subject=principal.subject,
        reviewer_role=principal.role,
        reviewer_issuer=principal.issuer,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
