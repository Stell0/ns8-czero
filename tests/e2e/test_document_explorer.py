# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Release-blocking browser acceptance: actual application, database and worker."""
from contextlib import contextmanager
import hashlib
import json
import time
from urllib.parse import urlencode

from playwright.sync_api import expect

MARKDOWN='''# Synthetic administrator manual

BEGIN-DOCUMENT-MARKER

Read the original, complete configuration below.

## Firewall configuration

Several paragraphs precede the configuration. This is retained source evidence.

### Required ports

| Port | Protocol | Purpose |
| --- | --- | --- |
| 443 | TCP | Web |
| 5060 | UDP | Signalling |
| 10000 | UDP | Media |

```ini
[firewall]
  allow_https = true
  allow_media = true
```

- Apply the configuration.
- Verify connectivity.

> A quoted observation remains evidence.

[Ordinary reference](https://example.org/configuration)

<script>window.documentExecuted=true</script>
<img src="https://example.org/tracker" onerror="window.documentExecuted=true">
[Unsafe link](javascript:alert(1))

## Verify the configuration

MIDDLESEARCHZEUS appears in the middle of this full document.

Continue reading after the matched passage.

## Final checks

END-DOCUMENT-MARKER
'''


def large_body():
    configuration='  allow_media = true\n'+''.join(f'  # retained cross-part configuration line {i:05d}\n' for i in range(3200))
    original=MARKDOWN.replace('  allow_media = true\n',configuration)
    return original+'\n\n'+''.join(f'Paragraph {i:05d}: unique retained configuration evidence.\n\n' for i in range(6500))+'\n## Last storage part\n\nLAST-PART-MARKER\n'


def open_document(page,live,identifier,revision=None,chunk=None):
    query={'space_id':live.space}
    if revision:query['revision_id']=revision
    path='/evidence/'+chunk if chunk else '/sources/'+identifier
    page.goto(live.origin+path+'?'+urlencode(query))
    expect(page.get_by_role('article')).to_be_visible(timeout=20000)
    expect(page.get_by_role('article')).not_to_have_attribute('aria-busy','true',timeout=20000)


def assert_markdown(page):
    body=page.get_by_role('article')
    expect(body.get_by_role('heading',name='Firewall configuration',exact=True)).to_be_visible()
    expect(body.locator('table')).to_have_count(1)
    expect(body.locator('tbody tr')).to_have_count(3)
    expect(body.locator('pre code')).to_contain_text('  allow_https = true')
    expect(body.locator('ul li')).to_have_count(2)
    expect(body.locator('blockquote')).to_contain_text('quoted observation')
    expect(body).to_contain_text('BEGIN-DOCUMENT-MARKER')
    expect(body).to_contain_text('END-DOCUMENT-MARKER')
    expect(body.locator('script,img,iframe,object,embed')).to_have_count(0)
    expect(body.locator('a[href^="javascript:"],a[href^="data:"]')).to_have_count(0)
    assert page.evaluate('window.documentExecuted') is None
    page.get_by_role('navigation',name='On this page').get_by_role('link',name='Firewall configuration',exact=True).click()
    heading=body.get_by_role('heading',name='Firewall configuration',exact=True)
    assert page.evaluate('location.hash')=='#'+heading.get_attribute('id')
    page.get_by_text('Provenance',exact=True).click()
    expect(page.locator('details[open]')).to_contain_text('Synthetic product')
    expect(page.get_by_role('link',name='https://example.org/manual',exact=True)).to_have_attribute('href','https://example.org/manual')


def test_complete_markdown_and_plain_text(live,browser):
    version=live.upload(MARKDOWN)
    live.client.call('wiki_pages_create',data={'slug':'authored-article','title':'Authored Wiki article','body':'# Authored knowledge\n\nWiki remains separate.','idempotency_key':'article'})
    live.upload('## Literal heading\n\n<script>literal</script>','Literal text',media='text/plain')
    # Genuine Knowledge -> Sources -> title navigation.
    browser.goto(live.origin+'/wiki?'+urlencode({'space_id':live.space}))
    expect(browser.locator('main').get_by_role('link',name='Authored Wiki article',exact=True)).to_be_visible()
    browser.locator('nav[data-c0-navigation]:visible').get_by_role('link',name='Sources',exact=True).click()
    browser.locator('main').get_by_role('link',name='Firewall manual',exact=True).click()
    expect(browser.get_by_role('article')).not_to_have_attribute('aria-busy','true',timeout=20000)
    assert_markdown(browser)
    browser.locator('nav[data-c0-navigation]:visible').get_by_role('link',name='Sources',exact=True).click()
    browser.locator('main').get_by_role('link',name='Literal text',exact=True).click()
    expect(browser.get_by_role('article')).to_be_visible()
    expect(browser.get_by_role('article')).to_have_text('## Literal heading\n\n<script>literal</script>')
    expect(browser.locator('article h1,article h2,article h3')).to_have_count(0)
    hostile={'toString':None,'valueOf':None}
    malformed=live.upload(MARKDOWN,'Malformed optional metadata',metadata=json.dumps({
        'canonical_url':hostile,'published_at':hostile,'provenance':{'path':['Configuration',hostile]}}))
    open_document(browser,live,malformed['source_id'])
    expect(browser.get_by_role('article')).to_contain_text('END-DOCUMENT-MARKER')
    expect(browser.get_by_role('article').get_by_role('heading',name='Firewall configuration',exact=True)).to_be_visible()
    expect(browser.get_by_role('link',name='Canonical document',exact=True)).to_have_count(0)


def test_legacy_multipart_is_one_exact_complete_document(live,browser):
    body=large_body();snapshot,receipts=live.publish(body)
    assert len(body.encode())>262144 and len(receipts)>=3
    first_part=live.client.call('documents_get',version_id=receipts[0]['version_id'])
    assert first_part['body'].count('```')==1, 'The real storage boundary must split the code fence'
    started=time.perf_counter()
    browser.goto(live.origin+'/sources?'+urlencode({'space_id':live.space}))
    links=browser.locator('main').get_by_role('link',name='Complete legacy manual',exact=True)
    expect(links).to_have_count(1)
    directory_ms=(time.perf_counter()-started)*1000
    browser.evaluate("window.documentRenderTicks=[];setInterval(()=>{documentRenderTicks.push(performance.now());if(documentRenderTicks.length>1000)documentRenderTicks.shift();},16);")
    started=time.perf_counter()
    links.click();expect(browser.get_by_role('article')).not_to_have_attribute('aria-busy','true',timeout=20000)
    load_ms=(time.perf_counter()-started)*1000
    text=browser.get_by_role('article').text_content()
    assert text.count('BEGIN-DOCUMENT-MARKER')==text.count('END-DOCUMENT-MARKER')==text.count('LAST-PART-MARKER')==1
    assert text.index('BEGIN-DOCUMENT-MARKER')<text.index('Paragraph 00000')<text.index('Paragraph 03000')<text.index('Paragraph 06499')<text.index('LAST-PART-MARKER')
    for i in range(6500):assert text.count(f'Paragraph {i:05d}:')==1
    # Read the actual selected API response in this authenticated browser; compare
    # its original Markdown bytes, not rendered text or overlapping search chunks.
    actual=browser.evaluate('''async id=>{
      const response=await fetch('/api/v1/source-documents/'+id+'?space_id='+new URL(location.href).searchParams.get('space_id'),{cache:'no-store'});
      if(!response.ok)throw Error('Full document denied');
      const doc=await response.json();
      const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(doc.body)))).map(b=>b.toString(16).padStart(2,'0')).join('');
      return {body:doc.body,hash,text_hash:doc.text_hash,parts:doc.parts.length};
    }''',snapshot['id'])
    assert actual['body']==body and actual['hash']==actual['text_hash']==hashlib.sha256(body.encode()).hexdigest()
    assert actual['parts']==len(receipts)
    expect(browser.locator('article table')).to_have_count(1)
    expect(browser.locator('article pre code')).to_contain_text('allow_https = true')
    expect(browser.locator('article pre code')).to_contain_text('configuration line 03199')
    browser.get_by_role('navigation',name='On this page').get_by_role('link',name='Last storage part',exact=True).click()
    expect(browser.get_by_role('article').get_by_role('heading',name='Last storage part',exact=True)).to_be_in_viewport()
    metrics=browser.evaluate("performance.getEntriesByType('resource').filter(e=>e.name.includes('/source-documents/')).map(e=>({duration_ms:e.duration,bytes:e.decodedBodySize}))")
    responsiveness=browser.evaluate("(()=>{const entry=performance.getEntriesByName('c0-document-render').at(-1),ticks=documentRenderTicks.filter(t=>t>=entry.startTime && t<=entry.startTime+entry.duration);return {render_ms:entry.duration,ticks:ticks.length,max_tick_gap_ms:Math.max(0,...ticks.slice(1).map((t,i)=>t-ticks[i]))};})()")
    assert responsiveness['ticks']>=2, 'The real browser must service timers while rendering'
    print(json.dumps({'fixture_bytes':len(body.encode()),'directory_ms':round(directory_ms,2),'initial_document_load_ms':round(load_ms,2),'responsiveness':responsiveness,'full_document_resources':metrics}))


def test_updates_shrink_retire_history_and_expire_part_citation(live,browser):
    body=large_body();first,receipts=live.publish(body)
    full=live.client.call('source_documents_get',logical_document_id=first['id'])
    doc=live.client.call('documents_get',version_id=receipts[-1]['version_id'])
    chunk=live.client.call('document_chunks_list',document_id=doc['id'],limit=1)['chunks'][0]
    citation=live.client.call('citations_get',chunk_id=chunk['id'])
    short='# Updated manual\n\nCHANGED-CONTENT-MARKER\n\nNo obsolete parts.\n'
    second,_=live.publish(short)
    assert second['id']==first['id']
    open_document(browser,live,second['id'])
    expect(browser.get_by_role('article')).to_contain_text('CHANGED-CONTENT-MARKER')
    expect(browser.get_by_role('article')).not_to_contain_text('LAST-PART-MARKER')
    assert browser.locator('#reader-version').count()==0
    old=live.rest.get('/api/v1/source-documents/'+first['id'],params={'space_id':live.space,'revision_id':full['revision_id']})
    assert old.status_code==410
    # An expired exact citation never silently opens replacement bytes.
    browser.goto(live.origin+'/evidence/'+citation['chunk_id']+'?'+urlencode({'space_id':live.space}))
    expect(browser.locator('main')).to_contain_text('superseded',timeout=20000)
    expect(browser.get_by_role('article')).to_have_count(0)
    open_document(browser,live,second['id'])
    expect(browser.get_by_role('article')).to_contain_text('CHANGED-CONTENT-MARKER',timeout=20000)
    assert live.client.call('sources_search',query='"LAST-PART-MARKER"')['citations']==[]
    for receipt in receipts:
        response=live.rest.get('/api/v1/source-versions/'+receipt['version_id']+'/document',params={'space_id':live.space})
        assert response.status_code==410


def test_search_navigates_to_full_current_evidence(live,browser):
    body=large_body().replace('MIDDLESEARCHZEUS','Retained observation')
    body=body.replace('Paragraph 03250:','MIDDLESEARCHZEUS Paragraph 03250:')
    snapshot,receipts=live.publish(body)
    assert len(receipts)>=3
    live.legacy_metadata(receipts)
    browser.goto(live.origin+'/search?'+urlencode({'space_id':live.space}))
    browser.get_by_role('search').get_by_role('textbox').fill('MIDDLESEARCHZEUS')
    browser.get_by_role('search').get_by_role('button',name='Search',exact=True).click()
    browser.locator('main').get_by_role('link',name='Complete legacy manual',exact=True).first.click()
    browser.locator('summary').filter(has_text='Evidence').click()
    expect(browser.locator('details[open] blockquote')).to_contain_text('MIDDLESEARCHZEUS',timeout=20000)
    expect(browser.get_by_role('article')).to_contain_text('BEGIN-DOCUMENT-MARKER')
    expect(browser.get_by_role('article')).to_contain_text('Paragraph 00000')
    expect(browser.get_by_role('article')).to_contain_text('Paragraph 06499')
    expect(browser.get_by_role('article')).to_contain_text('LAST-PART-MARKER')
    from urllib.parse import urlsplit
    citation=live.client.call('citations_get',chunk_id=urlsplit(browser.url).path.rsplit('/',1)[1])
    expect(browser.locator('details[open]')).to_contain_text(citation['chunk_id'])
    expect(browser.locator('details[open]')).to_contain_text(citation['content_hash'])
    part=next(row for row in receipts if row['version_id']==citation['version_id'])
    doc=live.client.call('documents_get',version_id=part['version_id'])
    assert citation['start_offset']>0 and citation['end_offset']<len(doc['body'])


@contextmanager
def hold_document_read(page, live, source_id):
    live.delay.id = source_id
    path = '/sources/' + source_id + '?' + urlencode({'space_id': live.space})
    read_url = live.origin + '/api/v1/source-documents/' + source_id
    settled = []

    def mark_settled(request):
        settled.append(request)

    page.on('requestfinished', mark_settled)
    page.on('requestfailed', mark_settled)
    with page.expect_request(lambda request: request.url.startswith(read_url + '?')) as pending:
        page.goto(live.origin + path, wait_until='domcontentloaded')
    held = pending.value
    assert live.delay.captured.wait(10) and held not in settled

    try:
        yield lambda: held not in settled
    finally:
        live.delay.release.set()

    page.expose_function('heldReadSettled', lambda: held in settled)
    page.wait_for_function('async () => await window.heldReadSettled()', timeout=10000)
    # Let the browser process the request outcome and render the resulting view.
    page.evaluate('() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))')
    page.remove_listener('requestfinished', mark_settled)
    page.remove_listener('requestfailed', mark_settled)


def test_protected_spaces_logout_and_late_revoked_response(live,browser):
    private=live.upload(MARKDOWN)
    foreign=live.upload('# Other protected evidence\n\nOTHER-SPACE-SECRET','Other protected manual',space=live.second)
    denied=live.rest.get('/api/v1/source-documents/'+foreign['source_id'],params={'space_id':live.second},headers={'Authorization':'Bearer '+live.member})
    assert denied.status_code==403 and 'OTHER-SPACE-SECRET' not in denied.text
    open_document(browser,live,private['source_id'])
    browser.get_by_role('button',name='Knowledge space',exact=False).click()
    browser.get_by_role('option',name='Shared',exact=True).click()
    expect(browser.locator('main')).not_to_contain_text('BEGIN-DOCUMENT-MARKER')
    # Hold a genuinely authorized server response, then revoke the selected space.
    denied = browser.get_by_text('You do not have access to this space. Ask a C0 administrator for access.', exact=True)
    with hold_document_read(browser, live, private['source_id']) as pending:
        assert pending()
        assert live.rest.put(live.grant_path,json={'role':None,'expected_revision':1,'idempotency_key':'revoke'}).status_code==200
        # A foreground visibility event invokes the same periodic authority check.
        browser.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        expect(denied).to_be_visible()
    expect(denied).to_be_visible()
    expect(browser.locator('main')).not_to_contain_text('BEGIN-DOCUMENT-MARKER')
    expect(browser.get_by_role('article')).to_have_count(0)
    assert live.rest.put(live.grant_path,json={'role':'reader','expected_revision':2,'idempotency_key':'regrant'}).status_code==200
    live.delay.id=None
    open_document(browser,live,private['source_id'])
    browser.get_by_role('link',name='Account',exact=True).click()
    browser.get_by_role('button',name='Sign out',exact=True).click()
    expect(browser.get_by_role('heading',name='Signed out of disposable provider')).to_be_visible()
    browser.goto(live.origin+'/sources/'+private['source_id']+'?'+urlencode({'space_id':live.space}))
    expect(browser.get_by_text('Sign in with your NethServer account to continue.',exact=True)).to_be_visible()
    expect(browser.get_by_role('article')).to_have_count(0)


def test_large_markdown_prefers_one_real_rest_upload(live,browser):
    body=large_body()
    first,receipts=live.publish(body,legacy=False)
    assert len(receipts)==1
    second,repeated=live.publish(body,legacy=False)
    assert first==second and receipts[0]['version_id']==repeated[0]['version_id']
    assert len(live.client.call('source_versions_list',source_id=receipts[0]['source_id'])['versions'])==1
    open_document(browser,live,first['id'])
    expect(browser.get_by_role('article')).to_contain_text('BEGIN-DOCUMENT-MARKER')
    expect(browser.get_by_role('article')).to_contain_text('LAST-PART-MARKER')
    expect(browser.locator('article pre code')).to_contain_text('allow_https = true')


def test_held_multipart_growth_keeps_previous_complete_generation(live,browser):
    from concurrent.futures import ThreadPoolExecutor
    original=large_body()
    first,old_parts=live.publish(original)
    old=live.client.call('source_documents_get',logical_document_id=first['id'])
    replacement=original.replace('BEGIN-DOCUMENT-MARKER','BEGIN-REPLACEMENT-MARKER')+'\n'+('NEW-GROWTH-MARKER extra paragraph.\n'*5000)
    live.pause_worker()
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending=pool.submit(live.publish,replacement)
            # Wait for an actual queued replacement; the publisher is waiting for
            # extraction through the same real API as a normal job.
            deadline=time.monotonic()+8
            while True:
                rows=live.client.call('source_versions_list',source_id=old_parts[0]['source_id'])['versions']
                if any(row['state']=='queued' for row in rows):break
                assert time.monotonic()<deadline,'Replacement was not staged'
                time.sleep(.05)
            assert not pending.done()
            current=live.client.call('source_documents_get',logical_document_id=first['id'])
            assert current['body']==original and current['revision_id']==old['revision_id']
            open_document(browser,live,first['id'])
            expect(browser.get_by_role('article')).to_contain_text('BEGIN-DOCUMENT-MARKER')
            expect(browser.get_by_role('article')).not_to_contain_text('NEW-GROWTH-MARKER')
            assert live.client.call('sources_search',query='"NEW-GROWTH-MARKER"')['citations']==[]
            live.resume_worker()
            second,new_parts=pending.result(timeout=45)
        assert second['id']==first['id'] and len(new_parts)>len(old_parts)
        current=live.client.call('source_documents_get',logical_document_id=first['id'])
        assert current['body']==replacement and current['text_hash']==hashlib.sha256(replacement.encode()).hexdigest()
        browser.reload()
        expect(browser.get_by_role('article')).to_contain_text('BEGIN-REPLACEMENT-MARKER',timeout=20000)
        retained={part['version_id'] for part in new_parts}
        for part in old_parts:
            response=live.rest.get('/api/v1/source-versions/'+part['version_id']+'/document',params={'space_id':live.space})
            assert response.status_code==(200 if part['version_id'] in retained else 410)
    finally:live.resume_worker()


def test_unchanged_upload_waits_for_selected_metadata(live,browser):
    """Replacement remains unavailable until the exact source metadata arrives."""
    original=live.upload('# Current evidence\n\nUNCHANGED-UPLOAD-MARKER\n',title='Authored source title')
    browser.context.clear_cookies();browser.goto(live.origin+'/auth/login')
    # Playwright routes hold the real metadata response while the document renders.
    held=[]
    def delay(route):held.append(route)
    browser.route('**/api/v1/sources/'+original['source_id']+'?*',delay)
    browser.goto(live.origin+'/sources/'+original['source_id']+'?'+urlencode({'space_id':live.space}))
    expect(browser.get_by_role('article')).to_contain_text('UNCHANGED-UPLOAD-MARKER')
    expect(browser.get_by_role('button',name='Upload replacement',exact=True)).to_have_count(0)
    assert held
    held[0].continue_()
    browser.get_by_role('button',name='Upload replacement',exact=True).click()
    dialog=browser.get_by_role('dialog')
    expect(dialog.get_by_role('textbox',name='Title',exact=True)).to_have_value('Authored source title')
    dialog.locator('input[type=file]').set_input_files({'name':'different-filename.md','mimeType':'text/markdown','buffer':b'# Current evidence\n\nUNCHANGED-UPLOAD-MARKER\n'})
    dialog.get_by_role('button',name='Upload replacement',exact=True).click()
    expect(dialog).to_have_count(0)
    versions=live.rest.get('/api/v1/sources/'+original['source_id']+'/versions',params={'space_id':live.space}).json()['versions']
    assert len(versions)==1 and versions[0]['id']==original['id']
    source=live.rest.get('/api/v1/sources/'+original['source_id'],params={'space_id':live.space}).json()
    assert source['revision']==1 and source['title']=='Authored source title'
    assert source['metadata']['canonical_url']=='https://example.org/manual'
