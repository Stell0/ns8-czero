# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Space automation settings and external agent checkpoints. No scheduled jobs."""
from alembic import op

revision = '0051_space_automation'
down_revision = '0050_compilation_integrity'
branch_labels = depends_on = None


def upgrade():
    op.execute("""CREATE TABLE c0_space_automation (
        space_id uuid PRIMARY KEY REFERENCES c0_spaces(id) ON DELETE CASCADE,
        revision integer NOT NULL CHECK (revision > 0),
        settings jsonb NOT NULL,
        actor_id uuid NOT NULL,
        updated_at timestamptz NOT NULL DEFAULT now()
    )""")
    op.execute("""CREATE TABLE c0_space_cycles (
        space_id uuid NOT NULL REFERENCES c0_spaces(id) ON DELETE CASCADE,
        feature text NOT NULL CHECK (feature IN ('research','report')),
        local_day date NOT NULL,
        generation integer NOT NULL CHECK (generation > 0),
        config_revision integer NOT NULL,
        policy_revision integer NOT NULL,
        actor_id uuid NOT NULL,
        owner_hash text NOT NULL,
        epoch text NOT NULL,
        expires_at timestamptz NOT NULL,
        state text NOT NULL CHECK (state IN ('running','partial','blocked','complete')),
        updated_at timestamptz NOT NULL,
        chunk_ids uuid[] NOT NULL DEFAULT '{}',
        PRIMARY KEY (space_id,feature,local_day)
    )""")


def downgrade():
    raise RuntimeError('C0 schema downgrades are not supported')
