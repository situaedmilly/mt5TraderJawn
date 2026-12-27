"""Add persistent GOLDMICRO reconstruction records.

Revision ID: 002_goldmicro_autopsies
Revises: 001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "002_goldmicro_autopsies"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "goldmicro_autopsies",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source", sa.String(length=80), nullable=False),
        sa.Column("source_trade_id", sa.String(length=160), nullable=False),
        sa.Column("broker_symbol", sa.String(length=80), nullable=False),
        sa.Column("reference_symbol", sa.String(length=80), nullable=False, server_default="GC=F"),
        sa.Column("direction", sa.String(length=12), nullable=False),
        sa.Column("payload_sha256", sa.String(length=64), nullable=False),
        sa.Column("source_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("trading_case", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "source",
            "source_trade_id",
            name="uq_goldmicro_autopsies_source_trade",
        ),
    )
    op.create_index(
        "ix_goldmicro_autopsies_payload_sha256",
        "goldmicro_autopsies",
        ["payload_sha256"],
    )


def downgrade() -> None:
    op.drop_index("ix_goldmicro_autopsies_payload_sha256", table_name="goldmicro_autopsies")
    op.drop_table("goldmicro_autopsies")
