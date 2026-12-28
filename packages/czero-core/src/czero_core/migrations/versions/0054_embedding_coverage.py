# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Invalidate contextual coverage proofs in the transaction changing eligibility."""
from alembic import op

revision = '0054_embedding_coverage'
down_revision = '0053_worker_fairness'
branch_labels = depends_on = None


def _watch(table, columns, *, insert=True, delete=True):
    # These are fixed migration identifiers. UPDATE OF alone also fires for
    # no-ops, so compare the old and new membership fields.
    for event, enabled in (('INSERT', insert), ('DELETE', delete)):
        if enabled:
            op.execute(f"""CREATE TRIGGER c0_embedding_coverage_{event.lower()} AFTER {event} ON {table}
                FOR EACH ROW EXECUTE FUNCTION c0_mark_content_coverage()""")
    before = ','.join('OLD.' + name for name in columns)
    after = ','.join('NEW.' + name for name in columns)
    op.execute(f"""CREATE TRIGGER c0_embedding_coverage_update AFTER UPDATE OF {','.join(columns)} ON {table}
        FOR EACH ROW WHEN (({before}) IS DISTINCT FROM ({after}))
        EXECUTE FUNCTION c0_mark_content_coverage()""")


def upgrade():
    # Pending keys have no FK or conflicting keys across concurrent writers.
    # Durable epoch locks are acquired only by the sorted deferred flush.
    op.execute("""
        CREATE TABLE c0_embedding_coverage_epochs (
            space_id uuid PRIMARY KEY,
            epoch uuid NOT NULL
        );
        CREATE TABLE c0_embedding_coverage_dirty (
            writer xid8 NOT NULL,
            space_id uuid NOT NULL,
            PRIMARY KEY (writer, space_id)
        );
        INSERT INTO c0_embedding_coverage_epochs(space_id, epoch)
            SELECT id, gen_random_uuid() FROM c0_spaces;

        CREATE FUNCTION c0_queue_embedding_coverage(before_space uuid, after_space uuid)
        RETURNS void LANGUAGE sql AS $$
            INSERT INTO c0_embedding_coverage_dirty(writer, space_id)
                SELECT pg_current_xact_id(), space_id
                FROM (VALUES (before_space), (after_space)) AS affected(space_id)
                WHERE space_id IS NOT NULL
            ON CONFLICT DO NOTHING
        $$;

        CREATE FUNCTION c0_flush_embedding_coverage() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            WITH dirty AS (
                DELETE FROM c0_embedding_coverage_dirty WHERE writer=NEW.writer RETURNING space_id
            )
            INSERT INTO c0_embedding_coverage_epochs(space_id, epoch)
                SELECT space_id, gen_random_uuid() FROM dirty ORDER BY space_id
            ON CONFLICT(space_id) DO UPDATE SET epoch=EXCLUDED.epoch;
            RETURN NULL;
        END $$;
        CREATE CONSTRAINT TRIGGER c0_embedding_coverage_commit
            AFTER INSERT ON c0_embedding_coverage_dirty DEFERRABLE INITIALLY DEFERRED
            FOR EACH ROW EXECUTE FUNCTION c0_flush_embedding_coverage();

        CREATE FUNCTION c0_mark_content_coverage() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE
            before_space uuid;
            after_space uuid;
        BEGIN
            IF TG_OP <> 'INSERT' THEN before_space := OLD.space_id; END IF;
            IF TG_OP <> 'DELETE' THEN after_space := NEW.space_id; END IF;
            PERFORM c0_queue_embedding_coverage(before_space, after_space);
            RETURN NULL;
        END $$;

        CREATE FUNCTION c0_mark_vector_coverage() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE
            before_space uuid;
            after_space uuid;
        BEGIN
            -- A missing profile can occur during its FK cascade. Treat that
            -- case conservatively; ordinary legacy upserts do not dirty proofs.
            IF TG_OP <> 'INSERT' AND NOT EXISTS (
                SELECT 1 FROM c0_embedding_profiles WHERE id=OLD.profile_id AND input_format='legacy'
            ) THEN before_space := OLD.space_id; END IF;
            IF TG_OP <> 'DELETE' AND NOT EXISTS (
                SELECT 1 FROM c0_embedding_profiles WHERE id=NEW.profile_id AND input_format='legacy'
            ) THEN after_space := NEW.space_id; END IF;
            IF before_space IS NOT NULL OR after_space IS NOT NULL THEN
                PERFORM c0_queue_embedding_coverage(before_space, after_space);
            END IF;
            RETURN NULL;
        END $$;

        CREATE TRIGGER c0_context_coverage_vector_insert_delete AFTER INSERT OR DELETE ON c0_embeddings
            FOR EACH ROW EXECUTE FUNCTION c0_mark_vector_coverage();
        CREATE TRIGGER c0_context_coverage_vector_update
            AFTER UPDATE OF profile_id,generation,space_id,source_chunk_id,wiki_chunk_id ON c0_embeddings
            FOR EACH ROW WHEN (
                (OLD.profile_id,OLD.generation,OLD.space_id,OLD.source_chunk_id,OLD.wiki_chunk_id)
                IS DISTINCT FROM
                (NEW.profile_id,NEW.generation,NEW.space_id,NEW.source_chunk_id,NEW.wiki_chunk_id)
            ) EXECUTE FUNCTION c0_mark_vector_coverage();

        CREATE FUNCTION c0_keep_embedding_input_format() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'Embedding input format is part of the profile identity' USING ERRCODE='23514';
        END $$;
        CREATE TRIGGER c0_embedding_input_format_identity
            BEFORE UPDATE OF input_format ON c0_embedding_profiles
            FOR EACH ROW WHEN (OLD.input_format IS DISTINCT FROM NEW.input_format)
            EXECUTE FUNCTION c0_keep_embedding_input_format();
    """)
    # Give new spaces an epoch so even an empty coverage verdict can be
    # memoized. Spaces carry their identifier in id rather than space_id.
    op.execute("""
        CREATE FUNCTION c0_seed_embedding_coverage() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            PERFORM c0_queue_embedding_coverage(NULL, NEW.id);
            RETURN NULL;
        END $$;
        CREATE TRIGGER c0_embedding_coverage_space AFTER INSERT ON c0_spaces
            FOR EACH ROW EXECUTE FUNCTION c0_seed_embedding_coverage();
    """)
    _watch('c0_sources', ('space_id', 'id', 'current_version_id', 'deleted'), insert=False)
    _watch('c0_source_versions', ('space_id', 'id', 'source_id', 'state'))
    _watch('c0_documents', ('space_id', 'id', 'version_id'))
    _watch('c0_chunks', ('space_id', 'id', 'document_id'))
    _watch('c0_wiki_pages', ('space_id', 'id', 'revision', 'deleted'))
    _watch('c0_wiki_revisions', ('space_id', 'id', 'page_id', 'number', 'body'))
    # A new Wiki chunk cannot have a committed vector. The worker creates
    # chunks before provider I/O and before acquiring the content lock.
    _watch('c0_wiki_chunks', ('space_id', 'id', 'revision_id'), insert=False)


def downgrade():
    raise RuntimeError('C0 schema downgrades are not supported')
