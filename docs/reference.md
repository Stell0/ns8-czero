# Interfaces and supported boundaries

## Discover the actual instance

Use the installed `/openapi.json` and authenticated `/agents/capabilities.json` for current schemas, tool names, roles, scopes and availability. MCP exposes the same trusted operations and `c0://capabilities` workflow guidance. Tool discovery is not authority to invoke a tool. Avoid building integrations around a tool count copied from a historical milestone.

| Interface | Purpose |
| --- | --- |
| `/`, `/wiki`, `/sources`, `/search` | Knowledge readers; authorized source upload, replacement and recovery on Sources |
| `/wiki/{id}`, `/sources/{id}`, `/evidence/{id}` | Complete articles/documents and exact cited evidence |
| `/explore` | Read-only entities, claims, relationships, annotations and structured records |
| `/account`, `/admin` | Personal preferences, connections/API keys and authorized people/application administration |
| `/agents`, `/agents/capabilities.json` | Use with AI setup/downloads and caller-aware technical discovery |
| `/mcp` | OAuth-protected Streamable HTTP on configured hostname-root instances |
| `/oauth/authorize`, `/oauth/consent`, `/oauth/token`, `/oauth/revoke` | Explicit SSO consent, S256, short tokens, rotating refresh and revocation |
| `/api/v1/profile`, MCP `get_profile` | Stable opaque account identity and supported profile labels |
| `/api/v1/health` | App/Core versions and database/schema/vector readiness |
| `/automation`, `/api/v1/space/automation` | Space instructions, Wiki, research, report schedules and execution status with Core schema 0051 |
| `/projects`, `/api/v1/project` | Read-only project view, history and the separate API for existing project records and manual workflows |
| `/api/v1/spaces` | Authorized space discovery; explicit selection for content |
| `/api/v1/oauth/clients`, `/api/v1/oauth/cimd` | Manual clients, self-service Read metadata clients and reviewed additional permissions |
| `/docs`, `/openapi.json` | Interactive REST documentation and machine-readable schemas |

Legacy NS8-prefix installations retain REST compatibility but do not advertise MCP until configured on a hostname root.

The website does not create, edit, annotate, archive or delete knowledge.
Authorized assistants retain these REST/MCP operations. Source file controls are
the exception; original retention is opt-in, and replacements keep the published
document readable until complete validation. The Vue website uses explicit routes
without legacy page aliases; see [the website contract](vue-website.md).

## Roles, scopes and selectors

Application membership, space audiences and grants, actual OAuth scopes and current client/native authority all apply. Content reads ordinarily use `c0:read`; content maintenance uses `c0:write`; administration uses `c0:admin`. Initial read consent does not authorize a write. `readable_by_all` gives admitted users baseline Read; explicit grants can add editing. Admins change this audience through `PUT /api/v1/spaces/{space_id}/access` or `space_access_set`, with an expected revision and retry key. Shared policy remains fixed. Role denial is different from an insufficient-scope challenge.

REST content selection normally uses `space_id` in the query; bundle selection is in its request body. MCP normally uses top-level `space_id`, except `knowledge_search` uses `options.space_id`, and structured search/bundle use `data.space_id`. Use current schemas for exact placement. Legacy content/resource forms select Shared and never grant protected access by a resource UUID.

The Core0.46 producer normalizes search whitespace before enforcing a
512-character normalized limit (8192 raw characters). Oversized requests fail
without truncation. Optional `supporting_passages` contains at most one distinct
exact passage per hybrid hit, with its own citation and offsets. Read it within
the same context budget as primary evidence. Index status optionally reports
`input_format`, `source_expected`, `wiki_expected` and `complete`; older servers
may omit these fields. See [format adoption and limits](retrieval-evidence.md).

## Evidence and edits

- Plain text/Markdown ingestion: at most 131072 UTF-8 bytes; use the returned immutable source version and await extraction.
- Files, retained-original downloads and exports: REST attachments; binary upload is not an MCP tool.
- Object payloads: bounded schema and 64 KiB records; consult the exact schema subset in OpenAPI. Type registration requires Admin and delegated Admin scope.
- Revision-safe Wiki upsert: omit expected revision for create-only; provide it for update-only. Slugs are fixed.
- Atomic knowledge bundle: 1–25 existing supported mutations in one space, at most 262144 aggregate JSON bytes; no extraction, jobs, files, schemas or grants.
- Annotation verification applies to an exact typed content revision. Missing annotations mean unknown; content changes do not inherit verification.

An unchanged replay-protected request retains its idempotency key. Changed requests need new keys. Ordinary creates and other operations without a receipt require saved-result inspection before an uncertain retry. A queued job or a configured optional provider is not proof of successful extraction, indexing or answer quality.

## Runtime responsibilities

C0 stores and serves knowledge, current evidence, payload-free synchronization events, deterministic jobs and optional retrieval. External agents perform reasoning and synthesis. The application contains no autonomous LLM, arbitrary user shell executor, local inference engine or second graph database.

Optional embeddings/scoring can incur configured external-provider effects. Text search remains usable independently. Retrieval/provider quality needs corpus-specific evaluation. Session policy, safe metadata fetching and retained evidence contracts remain enforced by Core/application code, not by plugin instructions.

See [Administration](administration.md) for lifecycle/security operations, [Development](development.md) for extension boundaries and the [historical evidence](history/PLAN.md) for executed compatibility limits.

## First-party workspace access

The people-first page uses browser-only Admin routes under `/api/v1/access`.
`GET /workspace?limit=25&offset=0` returns safe account summaries, permission
revisions and the active request count. `GET /accounts/{id}/applications` uses
limit10 (maximum50) and offset; both pages return `has_more`. Account pages allow
maximum100. These summaries confer no authority and make no provider request.

`POST /requests/{id}/preview` fetches verified metadata after authorization and
rechecks the request/current account after I/O. `POST /requests/{id}/approve`
requires its reviewed digest, explicit allowed scopes and existing client ID /
expected revision when reapproving. Core preserves earlier approved scopes and
checks the still-live exact callback/request and current block/policy.
`DELETE /requests/{id}` declines only that handoff; `DELETE /connections/{id}`
disconnects only the exact grant within the configured issuer/native/resource.
Writes require the browser cookie, same-origin Origin and CSRF. Native and
delegated bearer credentials cannot use these new routes. They add no MCP tools.

The existing `PUT /accounts/{id}` accepts optional `expected_revision`. A stale
revision returns409; unchanged revision-bound saves do not invalidate authority.
Real role changes and persistent blocks retain existing invalidation semantics.
Legacy account-list shape and legacy callers remain unchanged. Schema0021 adds
only `c0_accounts.access_revision` and a distinct random onboarding request UUID.

## Protected research projects

Projects reuse protected spaces, immutable typed schemas, current grants and
existing knowledge services. See [project contracts](projects/PROJECTS.md),
[source adapters/CLI](projects/SOURCES.md), [workflow/queue contracts](projects/WORKFLOWS.md),
[primary monitoring and agents](projects/MONITORING.md)
and the explicit
[readiness checkpoint](projects/WIKIPLANT_MIGRATION_READINESS.md). Project operations are implemented in compatible released Core. Discover actual installed capabilities. Reading or configuring a project does not activate external research schedules or migrate WikiPlant data; host execution and migration acceptance remain separate.

See [complete source documents](full-documents.md) for logical identities, bounded
current summary/body APIs, safe rendering and exact current part resolution.

Source and Wiki content uses [latest-only storage](latest-only-migration.md). Historical source/Wiki body reads, rollback and content-history export are removed. History compatibility routes list current content only and are omitted from OpenAPI discovery; MCP no longer advertises `source_document_history`, `wiki_revisions_list` or `knowledge_annotations_history`. Expired exact content and superseded replay requests return HTTP 410 / MCP `content_superseded`, after current space authorization.


## Selective source context

When advertised by the installed Core, `source_document_outline_get` reads bounded
section metadata for a stable logical document. Retain its exact `revision_id` and
full-body hash; use `view=blocks` for bN page/paragraph/table/code spans. Paginate
with `limit`, `offset` and `next_offset`. This metadata contains no complete body.

`source_document_sections_get` requires `data.revision_id` and 1–20 `selection_ids`
(sN sections or bN blocks). It returns exact Unicode character offsets, selected
text/hash and source chunk citation handles. Chunk `start_offset`/`end_offset` are
relative to the extracted source part; `document_start_offset`/`document_end_offset`
are relative to the complete logical document. OCR selections include observed
page confidence and the frozen local extractor profile; absence is not a score.

`source_document_references_get` resolves explicit local rN IDs from selected
context at that same revision. Unresolved/ambiguous anchors remain unresolved.
`context_bundle_get` accepts `data.plan`: at most five objects containing
`logical_document_id`, `revision_id`, `selection_ids` and `reference_ids`, with
at most twenty total selected IDs in one space and caller order. It performs no
model inference or network fetch. A denied/missing/stale selection never falls
back; retired revisions return `content_superseded` (410).

These are Reader operations under `c0:read`, with ordinary top-level `space_id`.
REST uses GET `/api/v1/source-documents/{id}/outline`, POST the corresponding
`/sections` and `/references`, and POST `/api/v1/context-bundles`. Request bodies
are bounded to 16 KiB. `max_bytes` bounds the serialized context payload (4096–65536
UTF-8 bytes, excluding transport envelopes); `max_tokens` bounds its bytes/3
estimate (256–16384). Provider tokenization and message overhead remain external.
Replies always say `complete_document=false`, list oversized omissions and keep
unresolved references explicit. Whole-document readers remain unchanged. Legacy
in-memory structural derivation retains the 2 MiB/1M-character extracted-body
ceiling; larger multipart originals retain their existing complete reader.

## Extraction progress and recovery

When installed Core exposes these capabilities, browser REST provides
`GET /sources/{source_id}/extraction` for selected-space Reader progress and
`GET /extraction-runs`, `GET /extraction-runs/{run_id}/units` for Admin diagnostics.
Lists accept limit 1–100 and offset 0–10000. Results contain metadata, never unit
bodies or leases. Archive removes the source's runs from list pages and gives
`404 source_not_found` for their unit details. The usual API base and explicit
`space_id` apply.

Editor writes use `POST /extraction-runs/{run_id}/retry` with expected_revision
and idempotency_key, or `/cancel` with expected_revision. Cancellation returns
`404 source_not_found` for archived sources. Full restart retains the existing
`/source-versions/{version_id}/retry` expected_generation contract.
Explicit `POST /sources/{source_id}/reindex` requires expected_revision and
idempotency_key plus a retained original; successful full publication expires
previous exact citations. Managed source-sync publications use their own workflow.
Cookie writes require current CSRF. No MCP tool, new scope, public durable handoff,
background grant promotion or automatic reindex is added.

## Personal API keys

REST and MCP accept personal API keys through the existing Bearer header. Keys
carry explicit Read/Write scope ceilings and selected spaces; they never grant
administration. Create, list and revoke keys only from a browser session on the
Account page. See [the API-key interface and workflow guide](api-keys.md).

## Knowledge compilation

Compiler coordination, guarded publication, source discovery, assessment and semantic-review operations are implemented under `/api/v1/compilation` and matching `compilation_*` MCP names. The app registers only operations supported by its installed Core. The producer package can contain newer inputs than the released consumer; inspect actual capabilities and schemas.

Policies default to disabled, retrieval feedback off and queue-only publication. Admin policy configuration requires actual authority and expected revision; it installs no scheduler. Editor coordination and publication require enabled selected-space policy, Read+Write, current evidence, target/policy revisions, live fences and budgets. Queue-only and held plans require exact-plan review. `compilation_plan_validate` is a dry-run; `compilation_apply` publishes atomically and returns pending verification; `compilation_verify` records fresh saved-result readback. None proves semantic truth.

`knowledge_search` and other retrieval operations never queue learning. A compatible external agent can use a separate bounded post-answer proposal workflow under enabled retrieval-feedback policy. Reader and explicitly read-only tasks cannot do so. See [the complete search/update rules](llm-wiki.md#what-happens-after-a-search), [compiler operations](knowledge-compilation/OPERATIONS.md) and [external maintenance](wiki-maintenance.md).

## Cross-space references (Core0.47)

[Contract and acceptance](cross-space-references-plan.md). These routes/tools are
registered when the installed Core includes the service. App0.65 adopts
released Core0.47; older Core0.46 consumers do not advertise them.

- POST `/api/v1/cross-space-references?space_id=UUID` / `cross_space_ref_create`:
  typed source and target (target includes space_id), relation_kind=references,
  idempotency_key. Uniform200 `{reference_id}` requires source Editor, target
  Reader and both Read+Write. Replay acknowledges the original operation.
- GET the same route / `cross_space_refs_list`: required source_kind, source_id,
  source_type_name for objects, and1–10 distinct target_space_ids (repeated query
  parameters in REST). Optional limit1–100(default50) and after UUID. Returns
  references and next_after; hidden/inactive targets do not affect pagination.
  The256KiB response ceiling can shorten a page; follow next_after.
- DELETE the same route / `cross_space_ref_delete`: source descriptor,
  reference_id and idempotency_key. Source Editor/Write only; REST204 and MCP null
  are indistinguishable for existing, missing and foreign-source UUIDs.

Object endpoints require registered type_name; other kinds forbid it. Stable
sources differ from multipart parent objects. Links are current navigation, never
exact citations or publication permission. Follow with an authorized target API;
copy content only for an explicitly authorized publication task and destination.
A Write API key still requires Editor in every selected space. Error404 for every
unavailable create target is `reference_target_unavailable`; conflict409 and invalid
request422 contain no target diagnostics. All responses are no-store.


## Automatic source updates (Core 0.51 producer)

Discover actual server capabilities before using these operations. Select the
exact space; Reader can inspect definitions/runs/documents and Editor with
`c0:write` can preview, save and command definitions.

| Operation | REST route | Behavior |
| --- | --- | --- |
| `automatic_sources_list` | GET `/api/v1/automatic-sources` | Paginated current definitions |
| `automatic_sources_preview` | POST `/api/v1/automatic-sources/preview` | Bounded remote sample, no saved state |
| `automatic_sources_save` | POST `/api/v1/automatic-sources` | Create or replace complete configuration |
| `automatic_sources_command` | POST `/api/v1/automatic-sources/{identifier}/actions` | Run, pause or remove with expected revision |
| `automatic_source_runs_list` | GET `/api/v1/automatic-sources/{identifier}/runs` | Paginated run status |
| `automatic_source_documents_list` | GET `/api/v1/automatic-sources/{identifier}/documents` | Paginated collected source IDs |

Every route requires explicit `space_id`. Saves and commands require a replay
key; updates require the current definition revision. `enabled=true` explicitly
authorizes background collection for the exact definition and space. Null
interval means manual updates; intervals range from300 to2678400 seconds.
Removal retains documents. Pending/partial states do not prove successful
publication. See [configuration and authority](automatic-sources.md).


### Website attachments and ingestion reconciliation

Check `features.website_pdf_attachments` and `features.ingestion_diagnostics`
in installed capabilities before sending the new fields. See
[website PDF selection](automatic-sources.md#collect-pdf-attachments-from-a-public-website).
The existing public-source preview accepts `attachments` in its configuration.
It returns optional item `kind`, `selection`, and fixed `reason` fields. The
run list adds per-kind diagnostics, a checkpoint indicator and when applicable
the next available attempt time. The definition still reports its latest
successful completion and next scheduled attempt.

`GET /api/v1/ingestion-diagnostics?space_id=…&limit=50&offset=0` previews
reconciliation as authorized Read in the explicit space. The response describes
technical source state and whether a separate current publication is readable.
A retained original is checked for presence and size during inspection. Recovery
verifies the content hash. Technical staging identifiers and generations in this
view require effective Editor access and delegated Write when applicable.
Possible duplicates compare the original bytes of current publications within
the page.

Use `source_documents_list` for logical identities and multipart membership
diagnostics. Use `source_versions_list` with the technical source ID for
eligible staging. Whole-document REST and MCP reads share fixed source errors.
Send the opaque `X-C0-Request-ID` response header or MCP tool-error
`c0/request_id` metadata to the operator when investigating a specific call.
Server logs can correlate these IDs using the `uvicorn.error.czero.requests` logger at INFO.
Request arguments, tokens and source content are excluded from this logger.
