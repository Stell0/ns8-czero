# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Reuse frozen analyst labels across identical disposable source snapshots."""
from copy import deepcopy
import json
from pathlib import Path

from .audit import load_study_episodes
from .protocol import digest,validate_corpus,validate_questions
from .layer import validate_plan


_PART_IDENTITIES = ('source_id', 'version_id', 'document_id')
_PART_LAYOUT = ('start_byte', 'end_byte', 'start_offset', 'end_offset', 'content_hash', 'text_hash')
_CHUNK_LAYOUT = ('content_hash', 'body', 'source_hash', 'start_offset', 'end_offset')


def _part_layout(document):
    parts = document.get('parts', [])
    layout = [tuple(part[field] for field in _PART_LAYOUT) for part in parts]
    positions = {tuple(part[field] for field in _PART_IDENTITIES): index for index, part in enumerate(parts)}
    if len(positions) != len(parts):
        raise ValueError('prepared_part_layout_changed')
    return layout, positions


def _chunk_layout(chunk, part_positions):
    # Match multipart membership by position so physical identities can be regenerated.
    part = part_positions.get(tuple(chunk[field] for field in _PART_IDENTITIES)) if part_positions else 0
    if part is None:
        raise ValueError('prepared_chunk_layout_changed')
    return part, tuple(chunk[field] for field in _CHUNK_LAYOUT)


def load_prepared(directory,corpus):
    directory=Path(directory)
    old=json.loads((directory/'corpus.json').read_text())
    questions=json.loads((directory/'questions.json').read_text())
    plan=json.loads((directory/'initial-layer-builder/validated.json').read_text())
    validate_corpus(old);validate_corpus(corpus);validate_questions(questions,old);validate_plan(plan,old)
    frozen=json.loads((directory/'freeze.json').read_text())
    if frozen['questions']!=digest(questions) or frozen['corpus']!=digest(old) or frozen['plan']!=digest(plan):raise ValueError('prepared_freeze_changed')
    by_url={d['url']:d for d in corpus}
    if set(by_url)!={d['url'] for d in old}:raise ValueError('prepared_selection_changed')
    mapping = {}
    chunks = {}
    rebound_chunk_ids = set()
    for d in old:
        target = by_url[d['url']]
        old_title, new_title = d.get('title', ''), target.get('title', '')
        if (not isinstance(old_title, str) or not isinstance(new_title, str)
                or old_title.strip() != new_title.strip()
                or any(d[field] != target[field] for field in ('body','content_hash','product','version','language'))):
            raise ValueError('prepared_body_or_metadata_drift')
        old_parts, old_positions = _part_layout(d)
        new_parts, new_positions = _part_layout(target)
        if old_parts != new_parts:
            raise ValueError('prepared_part_layout_changed')
        if len(d['chunks']) != len(target['chunks']):
            raise ValueError('prepared_chunk_layout_changed')
        mapping[d['id']] = target
        for old_chunk, new_chunk in zip(d['chunks'], target['chunks'], strict=True):
            old_id, new_id = old_chunk['chunk_id'], new_chunk['chunk_id']
            if (old_id in chunks or new_id in rebound_chunk_ids
                    or _chunk_layout(old_chunk, old_positions) != _chunk_layout(new_chunk, new_positions)):
                raise ValueError('prepared_chunk_layout_changed')
            chunks[old_id] = new_id
            rebound_chunk_ids.add(new_id)
    rebound=deepcopy(questions);layer=deepcopy(plan)
    def bind(e):
        target=mapping[e['document_id']]
        e['document_id']=target['id'];e['generation']=target['generation']
        if 'chunk_id' in e:e['chunk_id']=chunks[e['chunk_id']]
    for q in rebound:
        for complete in q['evidence_sets']:
            for alternatives in complete:
                for e in alternatives:bind(e)
    for r in layer['records']:
        for e in r['evidence']:bind(e)
    # Interruption can leave a reservation even when the runner never saves its proof.
    exposed = (any(key.startswith(('validation-', 'sealed-')) for key in load_study_episodes(directory))
               or any(directory.glob('validation-*/runner.json')) or any(directory.glob('sealed-*/runner.json')))
    for q in rebound:
        if exposed:q['previously_exposed']=True;q['split']='development'
    validate_questions(rebound,corpus);validate_plan(layer,corpus)
    builder_protocol=json.loads((directory/'protocol.json').read_text()) if (directory/'protocol.json').exists() else {}
    proof={'builder_source':builder_protocol.get('source'),'source_freeze_hash':digest(frozen),'original_questions_hash':digest(questions),
           'rebound_questions_hash':digest(rebound),'source_builder_hash':digest(plan),
           'only_identity_bindings_changed':True,'previous_test_exposure':exposed,
           'partitions':{q['id']:q['split'] for q in rebound},
           'boundary':'New measured episodes must execute real tools; no saved calls or grades are replayed.'}
    return rebound,layer,proof
