# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Bind personal inventory completion and local override publication."""
from alembic import op
import sqlalchemy as sa

revision = '0052_personal_inventory'
down_revision = '0051_space_automation'
branch_labels = depends_on = None


def upgrade():
    # Legacy cursors can mix partial progress with an earlier completion time.
    # Keep progress, and let the next verified traversal supply new proof.
    op.add_column('c0_personal_checkpoints', sa.Column('inventory_generation', sa.BigInteger()))
    op.add_column('c0_personal_checkpoints', sa.Column('inventory_hash', sa.String(64)))
    op.add_column('c0_personal_checkpoints', sa.Column('inventory_scan_id', sa.Uuid()))
    op.add_column('c0_personal_imports', sa.Column('local_override_version_id', sa.Uuid()))


def downgrade():
    raise RuntimeError('C0 schema downgrades are not supported')
