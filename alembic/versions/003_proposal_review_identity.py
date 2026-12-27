"""Persist authenticated reviewer identity.

Revision ID: 003_proposal_review_identity
Revises: 002_goldmicro_autopsies
"""
from alembic import op
import sqlalchemy as sa

revision = "003_proposal_review_identity"
down_revision = "002_goldmicro_autopsies"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "proposal_reviews",
        sa.Column("reviewer_subject", sa.String(length=200), nullable=True),
    )
    op.add_column(
        "proposal_reviews",
        sa.Column("reviewer_role", sa.String(length=80), nullable=True),
    )
    op.add_column(
        "proposal_reviews",
        sa.Column("reviewer_issuer", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("proposal_reviews", "reviewer_issuer")
    op.drop_column("proposal_reviews", "reviewer_role")
    op.drop_column("proposal_reviews", "reviewer_subject")
