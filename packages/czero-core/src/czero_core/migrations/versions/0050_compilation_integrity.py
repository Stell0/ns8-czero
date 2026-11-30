# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Require paired compilation offsets and integer budget counters."""
from alembic import op

revision = '0050_compilation_integrity'
down_revision = '0049_monitor_receipt_lookup'
branch_labels = depends_on = None

_PAIRED_OFFSETS = '''(start_offset IS NULL AND end_offset IS NULL)
    OR (start_offset IS NOT NULL AND end_offset IS NOT NULL
        AND start_offset >= 0 AND end_offset > start_offset)'''

# Retain 0033's limits and exact text-to-bigint conversion semantics.
_COUNTER_LIMITS = {
    'requests': 1000000,
    'charged_tokens': 1000000000000,
    'observed_tokens': 1000000000000,
    'unknown_requests': 1000000,
}


def upgrade():
    connection = op.get_bind()
    op.execute('LOCK TABLE c0_compilation_runs, c0_compilation_dependencies IN ACCESS EXCLUSIVE MODE')
    valid_counters = ' AND '.join(
        f"""CASE WHEN jsonb_typeof(data->'{name}') IN ('number', 'string')
            AND pg_input_is_valid(data->>'{name}', 'bigint')
            THEN (data->>'{name}')::bigint BETWEEN 0 AND {limit} ELSE false END"""
        for name, limit in _COUNTER_LIMITS.items()
    )
    invalid_offsets = connection.exec_driver_sql(f'''SELECT count(*) FROM c0_compilation_dependencies
        WHERE NOT ({_PAIRED_OFFSETS})''').scalar_one()
    invalid_budgets = connection.exec_driver_sql(f'''SELECT count(*) FROM c0_compilation_runs
        WHERE state = 'budget' AND NOT ({valid_counters})''').scalar_one()
    if invalid_offsets or invalid_budgets:
        raise RuntimeError(
            'compilation_integrity_preflight_blocked: '
            f'invalid_dependency_offsets={invalid_offsets}, invalid_budget_rows={invalid_budgets}'
        )

    string_counters = {name: f"jsonb_typeof(data->'{name}') = 'string'" for name in _COUNTER_LIMITS}
    normalized_counters = ', '.join(
        f"'{name}', CASE WHEN {is_string} THEN to_jsonb((data->>'{name}')::bigint) ELSE data->'{name}' END"
        for name, is_string in string_counters.items()
    )
    op.execute(f'''UPDATE c0_compilation_runs
        SET data = data || jsonb_build_object({normalized_counters})
        WHERE state = 'budget' AND ({' OR '.join(string_counters.values())})''')

    integer_counters = ' AND '.join(
        f"jsonb_typeof(data->'{name}') IS NOT DISTINCT FROM 'number'" for name in _COUNTER_LIMITS
    )
    op.execute(f'''ALTER TABLE c0_compilation_runs
        ADD CONSTRAINT c0_compilation_runs_budget_integer_counters
        CHECK (state <> 'budget' OR ({integer_counters}))''')
    op.execute(f'''ALTER TABLE c0_compilation_dependencies
        ADD CONSTRAINT c0_compilation_dependencies_paired_offsets CHECK ({_PAIRED_OFFSETS})''')


def downgrade():
    raise RuntimeError('C0 schema downgrades are not supported')
