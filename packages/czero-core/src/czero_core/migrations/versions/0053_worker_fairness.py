# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Persist the serial worker's next job class preference."""
from alembic import op
import sqlalchemy as sa

revision = '0053_worker_fairness'
down_revision = '0052_personal_inventory'
branch_labels = depends_on = None


def upgrade():
    state = op.create_table('c0_worker_state',
        sa.Column('singleton_id', sa.Integer(), primary_key=True),
        sa.Column('prefer_embedding', sa.Boolean(), nullable=False),
        sa.CheckConstraint('singleton_id = 1', name='c0_worker_state_singleton'))
    op.execute(state.insert().values(singleton_id=1, prefer_embedding=True))


def downgrade():
    raise RuntimeError('C0 schema downgrades are not supported')
