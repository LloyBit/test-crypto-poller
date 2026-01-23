"""add price_ticks

Revision ID: 001_add_pt
Revises:
Create Date: 2025-01-20

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001_add_pt"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "price_ticks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("ticker", sa.String(32), nullable=False),
        sa.Column("price", sa.Float(), nullable=False),
        sa.Column("timestamp", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_price_ticks_ticker_timestamp",
        "price_ticks",
        ["ticker", "timestamp"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_price_ticks_ticker_timestamp", table_name="price_ticks")
    op.drop_table("price_ticks")
