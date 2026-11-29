# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Index pending monitoring finish receipts by space, cycle and scope."""
from alembic import op

revision = '0049_monitor_receipt_lookup'
down_revision = '0048_consent_flows'
branch_labels = depends_on = None


def upgrade():
    op.execute("""CREATE INDEX c0_knowledge_receipts_monitor_lookup ON c0_knowledge_receipts
        (space_id, (result #>> '{records,0,id}'), (result #>> '{records,0,data,scope_hash}'))
        WHERE result->>'outcome'='monitoring_awaiting_merge'
        AND result #>> '{records,0,type_name}'='c0_project_monitor_cycle_v1'""")


def downgrade():
    raise RuntimeError('C0 schema downgrades are not supported')
