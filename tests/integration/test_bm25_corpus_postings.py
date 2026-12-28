# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os

import pytest
from sqlalchemy import event, text

from test_access import access
from test_document_bm25 import ingest
from test_retrieval import search, sources, wiki
from test_spaces import create, spaces

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def seed_wiki(connection, space, actor, start, stop):
    # Bulk-create bounded synthetic rows through the normal lexical index trigger.
    connection.execute(text('''WITH generated AS MATERIALIZED (
            SELECT gen_random_uuid() AS id, 'x16-postings-' || i AS slug,
                'routing controller buffering firmware topology network appliance power signal diagnostics'
                || CASE WHEN i % 2 = 0 THEN ' retrievalbeacon' ELSE '' END
                || CASE WHEN i % 128 = 0 THEN ' retrievalneedle' ELSE '' END AS body
            FROM generate_series(CAST(:start AS integer),CAST(:stop AS integer)) i
        ), pages AS (
            INSERT INTO c0_wiki_pages(space_id,id,slug,title)
            SELECT CAST(:space AS uuid),id,slug,'Evidence' FROM generated RETURNING id
        )
        INSERT INTO c0_wiki_revisions(space_id,id,page_id,number,title,body,content_hash,metadata,actor_id)
        SELECT CAST(:space AS uuid),gen_random_uuid(),pages.id,1,'Evidence',generated.body,
            encode(sha256(convert_to(generated.body,'UTF8')),'hex'),'{}'::jsonb,:actor
        FROM pages JOIN generated USING(id)'''), {'space': space, 'actor': actor, 'start': start, 'stop': stop})


def plan_nodes(plan):
    yield plan
    for child in plan.get('Plans', []):
        yield from plan_nodes(child)


def search_and_explain(service, actor, query):
    statements = []

    def observe(connection, cursor, statement, params, context, executemany):
        if 'matched_terms AS MATERIALIZED' in statement:
            statements.append((statement, params))

    engine = service.database.engine
    event.listen(engine, 'before_cursor_execute', observe)
    try:
        result = service.search(actor, query, mode='text', limit=5)
    finally:
        event.remove(engine, 'before_cursor_execute', observe)
    (statement, params), = statements
    with engine.connect() as connection:
        connection.execute(text('SET LOCAL jit=off'))
        report, = connection.exec_driver_sql('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) ' + statement, params).scalar_one()
    plan = report['Plan']
    matched, = (node for node in plan_nodes(plan) if node.get('Subplan Name') == 'CTE matched_terms')
    indexes = sorted({node['Index Name'] for node in plan_nodes(matched) if 'Index Name' in node})
    observation = {'rows': matched['Actual Rows'] * matched['Actual Loops'], 'indexes': indexes,
                   'hash_rows': [node['Actual Rows'] for node in plan_nodes(matched) if node['Node Type'] == 'Hash'],
                   'matched_plan': matched['Node Type'], 'matched_shared_hit_blocks': matched['Shared Hit Blocks'],
                   'shared_hit_blocks': plan['Shared Hit Blocks'], 'shared_read_blocks': plan['Shared Read Blocks'],
                   'temp_written_blocks': plan['Temp Written Blocks'], 'execution_ms': report['Execution Time']}
    return result, observation


def test_bm25_materializes_only_selected_corpus_postings(spaces, search):
    searcher, wiki, sources = search
    selected, unrelated = (create(spaces)['id'] for _ in range(2))
    service = searcher.in_space(selected)
    actor = wiki[1]
    source_id = ingest((sources[0].in_space(selected), *sources[1:]), 'retrievalbeacon retrievalbeacon recovery')
    engine = service.database.engine
    observations = []
    try:
        with engine.begin() as connection:
            seed_wiki(connection, selected, actor.user_id, 1, 160)
        previous = 0
        for unrelated_count in (0, 256, 2048):
            with engine.begin() as connection:
                if unrelated_count > previous:
                    seed_wiki(connection, unrelated, actor.user_id, previous + 1, unrelated_count)
                # Compare stable indexed data after the ingest pending list is flushed.
                connection.execute(text("SELECT gin_clean_pending_list('c0_lexical_terms_variants')"))
                for table in ('c0_wiki_pages', 'c0_wiki_revisions', 'c0_lexical_documents', 'c0_lexical_terms'):
                    connection.execute(text('ANALYZE ' + table))
            previous = unrelated_count
            observed = {query: search_and_explain(service, actor, query)
                        for query in ('retrievalbeacon', 'retrievalneedle', 'retrievalbeacon retrievalneedle')}
            print(json.dumps({'unrelated_documents': unrelated_count,
                              'queries': {query: plan for query, (_, plan) in observed.items()}}, sort_keys=True))
            observations.append(observed)
    finally:
        with engine.begin() as connection:
            params = {'spaces': [selected, unrelated]}
            connection.execute(text('''DELETE FROM c0_wiki_revisions r USING c0_wiki_pages p
                WHERE r.page_id=p.id AND p.space_id=ANY(CAST(:spaces AS uuid[]))
                    AND p.slug LIKE 'x16-postings-%' '''), params)
            connection.execute(text('''DELETE FROM c0_wiki_pages
                WHERE space_id=ANY(CAST(:spaces AS uuid[])) AND slug LIKE 'x16-postings-%' '''), params)

    expected = {'retrievalbeacon': 81, 'retrievalneedle': 1, 'retrievalbeacon retrievalneedle': 82}
    for query in expected:
        before, _ = observations[0][query]
        assert before['lexical_strategy'] == 'bm25'
        for observed in observations[1:]:
            assert observed[query][0] == before
        if query == 'retrievalbeacon':
            first = before['hits'][0]
            assert first['resource_id'] == source_id
            assert first['citation']['body'] == 'retrievalbeacon retrievalbeacon recovery'
    assert {query: [observed[query][1]['rows'] for observed in observations] for query in expected} == {
        query: [rows] * 3 for query, rows in expected.items()
    }
    assert 'c0_lexical_terms_variants' in observations[-1]['retrievalneedle'][1]['indexes']
