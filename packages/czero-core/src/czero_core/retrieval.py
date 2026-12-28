# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded retrieval; evidence and roles remain in shared domain services."""
from dataclasses import dataclass
import re
from uuid import UUID
from sqlalchemy import Uuid,bindparam,text
from sqlalchemy.exc import NoResultFound, SQLAlchemyError
from .current_content import ContentSuperseded
from .identity import PermissionDenied,Role
from .spaces import SpaceBound
from .sources import SourceService
from .wiki import _view,KnowledgeNotFound
from .embeddings import EmbeddingStore
from .knowledge import KnowledgeService
from .providers import ProviderUnavailable
from .lexical import select_lexical
from .bm25 import RANKER_VERSION,search_documents
from .search_query import normalize_query


def excerpt(body,query,*,origin=0):
    # Exact substrings preserve offsets; formatted highlights do not.
    words=re.findall(r'\w+',query,flags=re.UNICODE)[:32]
    matches=[match.start() for word in words if (match:=re.search(re.escape(word),body,flags=re.IGNORECASE))]
    start=max(0,min(matches,default=0)-160);end=min(len(body),start+1200)
    return {'excerpt':body[start:end],'start_offset':origin+start,'end_offset':origin+end}


@dataclass(frozen=True)
class SearchLimits:
    max_limit: int = 50
    candidates: int = 64
    graph_depth: int = 3
    scorer_candidates: int = 16

    def __post_init__(self):
        if (type(self.max_limit) is not int or not 1<=self.max_limit<=50
                or type(self.candidates) is not int or not self.max_limit<=self.candidates<=64
                or type(self.graph_depth) is not int or not 0<=self.graph_depth<=3
                or type(self.scorer_candidates) is not int or not 1<=self.scorer_candidates<=16):
            raise ValueError('invalid_retrieval_limits')


def hit_key(hit):
    return hit['kind']+':'+str(hit['id'])


def document_key(hit):
    return ('source:' if hit['kind']=='chunk' else 'wiki:')+str(hit['resource_id'])


PASSAGE_FIELDS = ('id','kind','resource_id','revision','title','content_hash','excerpt',
                  'start_offset','end_offset','citation','wiki')


def distinct_passage(first, second):
    if first.get('excerpt') == second.get('excerpt'):
        return False
    # Offsets from different extracted documents are not comparable.
    def origin(hit):
        citation = hit.get('citation')
        return citation.get('document_id') if citation else hit.get('id')
    if origin(first) != origin(second):
        return True
    # Even a short uncovered tail can contain the required command. Suppress
    # only evidence already completely covered by the primary exact span.
    return not (first['start_offset'] <= second['start_offset']
                and first['end_offset'] >= second['end_offset'])


def reciprocal_rank_fusion(*rankings, document_level=False):
    hits={};scores={};support={}
    for ranking in rankings:
        seen=set();rank=0
        for hit in ranking:
            key=document_key(hit) if document_level else hit_key(hit)
            if key in seen:continue
            seen.add(key);rank+=1
            if key not in hits:
                hits[key]=hit
            elif document_level and key not in support and distinct_passage(hits[key],hit):
                support[key]=[{field:hit[field] for field in PASSAGE_FIELDS}]
            scores[key]=scores.get(key,0.)+1./(60+rank)
    return [{**hits[key],'score':scores[key],**({'supporting_passages':support[key]} if key in support else {})}
            for key in sorted(hits,key=lambda k:(-scores[k],k))]


def scorer_text(hit):
    if not hit.get('supporting_passages'):
        return hit['title']+'\n'+hit['excerpt']
    passages=[hit,*hit.get('supporting_passages',[])]
    # The provider admits 2048 UTF-8 bytes per document. Reserve an equal share
    # for each passage, so a long lexical excerpt cannot hide semantic evidence.
    title=hit['title'].encode()[:256].decode('utf-8',errors='ignore')
    budget=(2048-len(title.encode())-len(passages))//len(passages)
    return title+'\n'+'\n'.join(p['excerpt'].encode()[:budget].decode('utf-8',errors='ignore') for p in passages)


class SearchService(SpaceBound):
    _space_children = ('embeddings', 'knowledge')
    def __init__(self,database,access,*,embedding_client=None,scorer=None,scorer_mode='off',limits=None):
        if scorer_mode not in ('off','rerank','filter'):raise ValueError('invalid_scorer_mode')
        self.database,self.access=database,access
        self.embeddings=EmbeddingStore(database,embedding_client,access)
        self.scorer,self.scorer_mode=scorer,scorer_mode
        self.limits=limits or SearchLimits()
        self.knowledge=KnowledgeService(database,access)
        self.configuration_issue=None

    def _authorize(self,connection,actor):
        return self._space_authorize(connection,actor)

    def _source_hit(self,connection,key,query,*,citation=None):
        if citation is None:
            citation=SourceService._citation(connection,key,space_id=self._space(connection))
        return {'id':citation['chunk_id'],'kind':'chunk','resource_id':citation['source_id'],
            'revision':citation['version'],'title':citation['title'],'content_hash':citation['content_hash'],
            **excerpt(citation['body'],query,origin=citation['start_offset']),'citation':citation,'wiki':None}

    @staticmethod
    def _wiki_passage(data,query,*,origin=0):
        return {'id':data['id'],'kind':'wiki_revision','resource_id':data['page_id'],
            'revision':data['number'],'title':data['title'],'content_hash':data['content_hash'],
            **excerpt(data['body'],query,origin=origin),'citation':None,'wiki':{'page_id':data['page_id'],'revision_id':data['id'],
                'revision':data['number'],'slug':data['slug'],'content_hash':data['content_hash']}}

    def _wiki_chunks(self, connection, ids):
        ids = list(dict.fromkeys(ids))
        if not ids:
            return {}
        # Candidate selection applied the archive policy. Keep its order and
        # return a body only for the first chunk of each current revision.
        rows = connection.execute(text('''SELECT w.id AS chunk_id,r.id,r.page_id,r.number,r.title,
                r.content_hash,p.slug,w.start_offset,
                CASE WHEN row_number() OVER (PARTITION BY r.id ORDER BY ranked.ord)=1
                    THEN w.body END AS body
            FROM unnest(CAST(:ids AS uuid[])) WITH ORDINALITY AS ranked(id,ord)
            JOIN c0_wiki_chunks w ON w.id=ranked.id
            JOIN c0_wiki_revisions r ON r.id=w.revision_id
            JOIN c0_wiki_pages p ON p.id=r.page_id
            WHERE w.space_id=:space AND r.space_id=:space AND p.space_id=:space AND r.number=p.revision'''),
            {'space': self._space(connection), 'ids': ids}).mappings()
        chunks = {row['chunk_id']: row for row in rows}
        if len(chunks) != len(ids):
            raise NoResultFound()
        return chunks

    def _wiki_hit(self,connection,key,query,*,chunk_id=None):
        if chunk_id is not None:
            data, = self._wiki_chunks(connection, [chunk_id]).values()
            if str(data['id']) != str(key):
                raise NoResultFound()
            return self._wiki_passage(data,query,origin=data['start_offset'])
        data=connection.execute(text('''SELECT r.*,p.slug FROM c0_wiki_revisions r
            JOIN c0_wiki_pages p ON p.id=r.page_id WHERE p.space_id=:space AND r.id=:id'''),{'space':self._space(connection),'id':key}).mappings().one()
        return self._wiki_passage(data,query)

    def _document_hits(self,connection,rows,query):
        keys=[row['id'] for row in rows if row['kind']=='chunk']
        citations=iter(SourceService._citations(connection,keys,space_id=self._space_id))
        return [{**(self._source_hit(connection,row['id'],query,citation=next(citations))
                    if row['kind']=='chunk' else self._wiki_hit(connection,row['id'],query)),
                 'score':float(row['rank'])} for row in rows]

    def _text(self,connection,query,*,limit,kind):
        rows=search_documents(connection,query,space=self._space(connection),limit=limit,kind=kind)
        if rows is not None:
            return self._document_hits(connection,rows,query),'bm25'
        def fetch(lexical):
            return connection.execute(text(f'''SELECT * FROM (
            SELECT c.id,'chunk' AS kind,{lexical.rank('c.search_vector')} AS rank
            FROM c0_chunks c JOIN c0_documents d ON d.id=c.document_id
            JOIN c0_source_versions v ON v.id=d.version_id JOIN c0_sources s ON s.id=v.source_id
            WHERE s.space_id=:space AND s.current_version_id=v.id AND :chunks AND NOT s.deleted AND {lexical.match('c.search_vector')}
            UNION ALL
            SELECT r.id,'wiki_revision' AS kind,{lexical.rank('r.search_vector')} AS rank
            FROM c0_wiki_revisions r JOIN c0_wiki_pages p ON p.id=r.page_id
            WHERE p.space_id=:space AND :wiki AND NOT p.deleted AND p.revision=r.number
                AND {lexical.match('r.search_vector')}
            ) matches ORDER BY rank DESC,kind,id LIMIT :limit'''),
            {'space':self._space(connection),**lexical.parameters,'chunks':kind!='wiki','wiki':kind!='source','limit':limit}).mappings().all()
        rows,strategy=select_lexical(connection,query,fetch)
        return self._document_hits(connection,rows,query),strategy

    def _semantic(self,connection,vector,query,kind):
        rows=self.embeddings.nearest(connection,vector,limit=self.limits.candidates,kind=kind)
        keys=[row['source_chunk_id'] for row in rows if row['source_chunk_id'] is not None]
        citations=iter(SourceService._citations(connection,keys,space_id=self._space_id))
        result=[];seen=set()
        wiki_ids = [row['wiki_chunk_id'] for row in rows if row['source_chunk_id'] is None]
        wiki_chunks = self._wiki_chunks(connection, wiki_ids)
        for row in rows:
            if row['source_chunk_id'] is not None:
                hit=self._source_hit(connection,row['source_chunk_id'],query,citation=next(citations))
            else:
                piece=wiki_chunks.pop(row['wiki_chunk_id'], None)
                if piece is None or piece['body'] is None:continue
                hit=self._wiki_passage(piece,query,origin=piece['start_offset'])
            key=hit_key(hit)
            if key in seen:continue
            seen.add(key);result.append({**hit,'score':1.-float(row['distance'])})
        return result

    def _graphs(self,actor,query,hits,depth):
        targets=set();chunks=[]
        for hit in hits[:self.limits.candidates]:
            targets.add(str(hit['resource_id']));targets.add(str(hit['id']))
            if hit['citation']:
                targets.add(str(hit['citation']['document_id']));chunks.append(str(hit['id']))
        with self.database.engine.connect() as connection:
            self._authorize(connection,actor)
            roots=connection.execute(text('''SELECT id FROM c0_entities e WHERE e.space_id=:space AND NOT deleted AND (
                to_tsvector('simple',label) @@ websearch_to_tsquery('simple',:query)
                OR EXISTS(SELECT 1 FROM c0_entity_links l WHERE l.entity_id=e.id AND l.target_id IN :targets)
                OR EXISTS(SELECT 1 FROM c0_claims c JOIN c0_evidence_links l ON l.claim_id=c.id
                    WHERE c.entity_id=e.id AND NOT c.deleted AND l.chunk_id IN :chunks))
                ORDER BY id LIMIT 3''').bindparams(bindparam('targets',expanding=True,type_=Uuid()),bindparam('chunks',expanding=True,type_=Uuid())),
                {'space':self._space(connection),'query':query,'targets':[UUID(k) for k in targets],'chunks':[UUID(k) for k in chunks]}).scalars().all()
        return [self.knowledge.graph(actor,key,depth=depth,limit=16) for key in roots]

    def _validate_passages(self, actor, hits):
        with self.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as connection:
            self._authorize(connection,actor)
            space=self._space(connection)
            passages=[p for hit in hits for p in [hit,*hit.get('supporting_passages',[])]]
            source_ids=[hit['resource_id'] for hit in passages if hit['kind']=='chunk']
            wiki_ids=[hit['resource_id'] for hit in passages if hit['kind']=='wiki_revision']
            sources={str(row['id']):(str(row['current_version_id']),row['deleted']) for row in connection.execute(
                text('''SELECT id,current_version_id,deleted FROM c0_sources
                    WHERE space_id=:space AND id=ANY(CAST(:ids AS uuid[]))'''),
                {'space':space,'ids':source_ids}).mappings()} if source_ids else {}
            wikis={str(page_id):revision for page_id,revision in connection.execute(text('''SELECT id,revision FROM c0_wiki_pages
                WHERE space_id=:space AND id=ANY(CAST(:ids AS uuid[]))'''),
                {'space':space,'ids':wiki_ids})} if wiki_ids else {}
            for hit in passages:
                if hit['kind']=='chunk' and sources.get(str(hit['resource_id']))!=(
                        str(hit['citation']['version_id']),hit['citation']['deleted']):
                    raise ContentSuperseded()
                if hit['kind']=='wiki_revision' and wikis.get(str(hit['resource_id']))!=hit['revision']:
                    raise ContentSuperseded()

    def search(self,actor,query,*,limit=None,mode='auto',kind='all',graph_depth=0,rerank=None):
        query=normalize_query(query);limit=min(20,self.limits.max_limit) if limit is None else limit
        selected=self.scorer_mode if rerank is None else rerank
        if (type(limit) is not int or not 1<=limit<=self.limits.max_limit
                or mode not in ('auto','text','semantic','hybrid') or kind not in ('all','source','wiki')
                or type(graph_depth) is not int or not 0<=graph_depth<=self.limits.graph_depth
                or selected not in ('off','rerank','filter')
                or (selected!='off' and self.scorer_mode=='off')
                or (selected=='filter' and self.scorer_mode!='filter')):
            raise ValueError('invalid_retrieval_options')
        failures=[self.configuration_issue] if self.configuration_issue else []
        usage={};scored_count=0;truncated=0;method='text';graphs=[]
        desired=('hybrid' if self.embeddings.client else 'text') if mode=='auto' else mode
        ordinary,lexical_strategy=None,None
        with self.database.engine.connect() as connection:
            connection.execution_options(isolation_level='REPEATABLE READ',postgresql_readonly=True)
            self._authorize(connection,actor)
            if desired!='semantic':
                ordinary,lexical_strategy=self._text(connection,query,limit=self.limits.candidates,kind=kind)
            profile=None;ready=False
            if self.embeddings.client and desired!='text':
                try:
                    profile=self.embeddings._profile(connection)
                    ready=profile is not None and self.embeddings._ready(connection,profile)
                except SQLAlchemyError:failures.append('embedding_storage_unavailable')
        hits=ordinary
        if desired in ('semantic','hybrid'):
            if self.embeddings.client is None:failures.append('embeddings_not_configured')
            elif not ready:failures.append('embedding_index_not_ready')
            else:
                try:
                    # Release DB connections before optional outbound I/O.
                    embedded=self.embeddings.client.embed([query]);usage['embedding']=embedded['usage']
                    with self.database.engine.connect() as connection:
                        connection.execution_options(isolation_level='REPEATABLE READ',postgresql_readonly=True)
                        self._authorize(connection,actor)
                        current_ready=True
                        if self.embeddings.client.settings.input_format=='context-v1':
                            current=self.embeddings._profile(connection)
                            current_ready=(current is not None and current['generation']==profile['generation']
                                           and self.embeddings._ready(connection,current))
                        if current_ready:
                            semantic=self._semantic(connection,embedded['vectors'][0],query,kind)
                        else:
                            semantic=[];failures.append('embedding_index_not_ready')
                    if semantic:
                        hits=semantic if desired=='semantic' else reciprocal_rank_fusion(ordinary,semantic,document_level=True)
                        method=desired
                    else:failures.append('embedding_no_candidates')
                except ProviderUnavailable as error:failures.append('embedding_'+error.reason)
                except SQLAlchemyError:failures.append('embedding_storage_unavailable')
        if hits is None:
            # Semantic fallback reads current evidence after any provider I/O.
            with self.database.engine.connect() as connection:
                connection.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'))
                self._authorize(connection,actor)
                hits,lexical_strategy=self._text(connection,query,limit=self.limits.candidates,kind=kind)
        candidate_count=len(hits)
        if selected!='off':
            if self.scorer is None:failures.append('systemone_not_configured')
            elif not hits:method+='+'+selected
            else:
                candidates=hits[:self.limits.scorer_candidates]
                score_input=[{'id':hit_key(hit),'text':scorer_text(hit)} for hit in candidates]
                self._validate_passages(actor,candidates)
                try:
                    scored=self.scorer.score(query,score_input)
                    usage['systemone']=scored['usage'];truncated=scored['truncated_candidates'];scored_count=len(candidates)
                    truncated+=sum(bool(h.get('supporting_passages')) and scorer_text(h)!=(h['title']+'\n'+'\n'.join(
                        p['excerpt'] for p in [h,*h['supporting_passages']])) for h in candidates)
                    ranked=[{**hit,'relevance_score':scored['scores'][hit_key(hit)]} for hit in candidates]
                    ranked.sort(key=lambda h:(-h['relevance_score'],hit_key(h)))
                    hits=([h for h in ranked if h['relevance_score']>=self.scorer.settings.threshold]
                          if selected=='filter' else ranked+hits[len(candidates):])
                    method+='+'+selected
                except ProviderUnavailable as error:failures.append('systemone_'+error.reason)
        if graph_depth:
            try:
                graphs=self._graphs(actor,query,hits,graph_depth)
                if graphs:method+='+graph'
            except PermissionDenied:raise
            except (KnowledgeNotFound,SQLAlchemyError):failures.append('graph_unavailable')
        # Revocation during provider calls cannot return an admitted result.
        self._validate_passages(actor,hits)
        return _view({'hits':hits[:limit],'retrieval_method':method,'fallback_reason':failures[0] if failures else None,
            'fallback_reasons':failures,'requested_mode':mode,'candidate_count':candidate_count,'scored_count':scored_count,
            'scorer_truncated_candidates':truncated,'provider_usage':usage,'graphs':graphs,
            'lexical_strategy':lexical_strategy if method.startswith(('text','hybrid')) else None,
            'lexical_ranker_version':RANKER_VERSION if lexical_strategy=='bm25' and method.startswith(('text','hybrid')) else None})
