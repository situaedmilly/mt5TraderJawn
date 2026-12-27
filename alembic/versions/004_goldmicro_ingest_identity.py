"""Bind GOLDMICRO records to the principal that first ingested them.

Revision ID: 004_goldmicro_ingest_identity
Revises: 003_proposal_review_identity
"""
from alembic import op
import sqlalchemy as sa

revision = "004_goldmicro_ingest_identity"
down_revision = "003_proposal_review_identity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "goldmicro_autopsies",
        sa.Column("ingested_by_subject", sa.String(length=200), nullable=True),
    )
    op.add_column(
        "goldmicro_autopsies",
        sa.Column("ingested_by_issuer", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("goldmicro_autopsies", "ingested_by_issuer")
    op.drop_column("goldmicro_autopsies", "ingested_by_subject")
