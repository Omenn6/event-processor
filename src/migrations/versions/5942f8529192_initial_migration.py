"""initial migration

Revision ID: 5942f8529192
Revises: 
Create Date: 2026-08-24 21:15:35.040078

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5942f8529192'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('clicks',
    sa.Column('clid', sa.String(length=255), nullable=False),
    sa.Column('ad_id', sa.Integer(), nullable=False),
    sa.Column('click_spend', sa.Float(), nullable=False),
    sa.Column('ts', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint('click_spend >= 0', name='check_click_spend_non_negative'),
    sa.PrimaryKeyConstraint('clid')
    )
    op.create_table('payments',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('clid', sa.String(length=255), nullable=False),
    sa.Column('payout', sa.Float(), nullable=False),
    sa.Column('ts', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint('payout >= 0', name='check_payout_non_negative'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('clid', 'ts', name='uq_payment_clid_ts')
    )
    op.create_index(op.f('ix_payments_clid'), 'payments', ['clid'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_payments_clid'), table_name='payments')
    op.drop_table('payments')
    op.drop_table('clicks')
