# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared actor-scoped receipts for bounded, transactional domain mutations."""
from datetime import datetime
import hashlib
import json
import re
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from .identity import Role

MUTATION_LOCK = 49376
_KEY = re.compile(r'[A-Za-z0-9_.:-]{1,128}\Z')


def json_value(value):
    if isinstance(value, UUID): return str(value)
    if isinstance(value, datetime): return value.isoformat()
    raise TypeError('invalid_result')


def snapshot(value):
    """Reads and retries share the original JSON-compatible result shape."""
    return json.loads(json.dumps(value, default=json_value, ensure_ascii=False, allow_nan=False))


def mutate(database, authorize, actor, operation, payload, key, execute, *, conflict, lock_objects=False,
           authorize_replay=None, final_check=None, final_replay_check=None, read_committed=False):
    """Run optional tail checks after receipt staging or after replay readback."""
    from .spaces import SpaceService, hold_authority
    if not isinstance(key, str) or not _KEY.fullmatch(key):
        raise ValueError('invalid_idempotency_key')
    encoded = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    fingerprint = hashlib.sha256((operation + '\n' + encoded).encode()).hexdigest()
    engine = database.engine
    if authorize_replay is not None:
        # A replay check must see authority changes committed while it waited for locks.
        engine = engine.execution_options(isolation_level='READ COMMITTED')
    try:
        with engine.begin() as connection:
            if read_committed:
                # Override the engine default for this transaction before taking a snapshot.
                connection.execute(text('SET TRANSACTION ISOLATION LEVEL READ COMMITTED'))
            authorize(connection, actor, Role.EDITOR)
            # Mixed-domain bundles use the same ordering as object batches.
            # Ordinary knowledge requests preserve their original lock path.
            if lock_objects:
                connection.execute(text('SELECT pg_advisory_xact_lock(49375)'))
            # Preserve Wiki's existing cursor/receipt serialization and lock order.
            connection.execute(text('SELECT pg_advisory_xact_lock(:key)'), {'key': MUTATION_LOCK})
            hold_authority(connection)
            # A caller can lose membership while waiting for an earlier writer.
            from .current_content import content_lock
            content_lock(connection)
            current = authorize(connection, actor, Role.EDITOR)
            shared = SpaceService.shared_id(connection)
            space = current.space_id or shared
            scoped_fingerprint = (fingerprint if space == shared else hashlib.sha256(
                (str(space) + '\n' + operation + '\n' + encoded).encode()).hexdigest())
            receipt = connection.execute(text('SELECT fingerprint,result FROM c0_knowledge_receipts WHERE space_id=:space AND actor_id=:actor AND key=:key'),
                {'space': space, 'actor': current.user_id, 'key': key}).mappings().one_or_none()
            if receipt:
                if receipt['fingerprint'] != scoped_fingerprint: raise conflict()
                if authorize_replay is not None:
                    authorize_replay(connection, current, receipt['result'])
                from .current_content import replay_receipt, check_retired
                if operation in ('source.ingest_text','source.reindex'):
                    check_retired(connection, space, 'source_version', receipt['result']['id'])
                result = replay_receipt(connection, space, receipt['result'])
                if final_replay_check is not None:
                    final_replay_check(connection, current, result)
                return result
            result = snapshot(execute(connection, current))
            from .current_content import thin_receipt
            connection.execute(text('''INSERT INTO c0_knowledge_receipts(space_id,actor_id,key,fingerprint,result)
                VALUES (:space,:actor,:key,:fingerprint,CAST(:result AS jsonb))'''),
                {'space': space, 'actor': current.user_id, 'key': key, 'fingerprint': scoped_fingerprint, 'result': json.dumps(thin_receipt(result), ensure_ascii=False)})
            if final_check is not None:
                final_check(connection, current, result)
            return result
    except IntegrityError:
        raise conflict() from None
