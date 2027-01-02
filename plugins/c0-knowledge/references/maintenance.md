# Knowledge maintenance

## Selected text evidence

Use `sources_ingest_text` for selected sanitized UTF-8 plain text or Markdown, at most 131072 bytes. To replace an existing source, supply its ID and current revision. Keep its title and provenance unless they need updating. A new replacement can displace unpublished staging and supersedes prior published evidence once extraction and publication succeed.

Retry an unchanged submission with the same idempotency key. While the submitted version is retained, the receipt reflects the original submission state. If the retry returns `content_superseded` (410), read current state and reconcile before sending a changed request with a new key and the current revision. Poll versions with a bounded wait and use only ready evidence. Read its document, chunks and exact citations before recording findings.

Binary files use multipart REST upload or C0 Source tools, not an MCP upload operation. Explain that boundary if the current client cannot upload. Do not claim a file was ingested because its text was mentioned in chat.

## Revision-safe updates

Search for an existing page and resolve its exact fixed slug in the selected space. `wiki_pages_upsert` without `expected_revision` is create-only; an update includes the current revision. Preserve citations and conflicting observations. Existing slugs cannot be renamed.

On conflict, reload and reconcile both changes. A changed request uses its new expected revision and a new retry key. An unchanged uncertain retry keeps its original key and reconciles current state. A superseded request returns `content_superseded` (410); read current state, reconcile and use a new key with the current revision. Read back the saved current page before reporting success.

## Consolidation

Use `knowledge_bundle_apply` only for an explicitly requested group of related
changes in one space. Bundle 1–25 supported mutations with current expected
revisions where required and one replay key. Select the space inside `data`.
The bundle performs no extraction, jobs, provider calls, schema registration
or grants. Failed steps roll back together.

An unchanged retry with the same key returns the whole result while its
referenced content revisions are still current. If a revision needed to
reconstruct the result has been superseded, the retry returns
`content_superseded` (410). Read and reconcile the current members before
deciding whether to write again. A changed request uses current expected
revisions and a new replay key.

Applicability and verification are separate annotations on an exact content revision. Missing metadata means unknown; changed content does not inherit verification. Annotation revision zero creates only. Preserve exact citation identities, authored contradictions and quotations; superseded automatic content is deleted and its evidence explicitly becomes unavailable/stale. Do not mark a claim verified merely because a write succeeded.


## Automatic source updates

When the connected catalogue exposes `automatic_sources_list`, discover the exact
selected space and inspect existing definitions before proposing an update.
Users can configure public GitHub repositories or websites through native source
controls or these tools. `automatic_sources_preview` fetches a bounded sample
without saving source content. `automatic_sources_save` replaces the whole
configuration and requires a replay key plus expected revision for edits.
Setting enabled=true is explicit background authorization: do so only when the
user requests automatic updates for that selection/space. Use
`automatic_sources_command` to run now, pause or remove configuration; removal
retains documents. Inspect `automatic_source_runs_list` and read the current
complete documents before reporting success. Partial/queued work is incomplete.
If an Editor wants to add a personal Google Drive folder, direct them to
**Sources → Automatic sources → Add automatic source → Google Drive folder** when
the instance offers it. The owner connects Google, checks the sample and the C0
destination audience, and chooses whether to enable background updates. A Drive
connection in this assistant is separate from the instance's Google authorization.
Use the website for Drive preview, configuration and Run now. Existing selected-space
list, history, document, pause and remove operations also apply to Drive.
Missing operations mean the installed server has not adopted this capability;
keep using the existing ingestion workflow, without installing another schedule.
