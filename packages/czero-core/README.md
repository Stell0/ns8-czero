# C0 Core

## Personal Google Drive folders (0.52 producer)

Schema 0043 keeps each selected folder, preview proof and sealed Google connection
private to its owning C0 account and space. A browser-bound Editor can preview
the folder and confirm its audience before saving. Background work also requires
offline authority and rechecks the saved connection generation before publication.
The worker accepts a trusted Drive collector and exposes ordinary source documents
with opaque item keys. Pause and disconnect retain published evidence and cancel
pending replacements. Website and GitHub definitions retain their existing format.

Schema 0044 accepts PDF originals up to 100 MiB. PDF ingestion supports up to 2,000
pages. Other original formats retain their 10 MiB limit. Extracted documents retain
the existing one-million-character and 2 MiB bounds.

Schema 0045 records the destination audience approved when saving each folder.
A change to space access policy or explicit grants pauses further imports until
the owner previews and saves again. Restricted destinations also bind the set of
effective readers, including instance Admins, the configured instance owner and
eligible personal owners. Shared and readable-by-all approvals cover future
admitted accounts. Upgrading from schema 0044 pauses existing folders. Restricted
folder bindings saved before effective-reader checks also require a fresh preview.

## Assistant connection approval (0.51.1)

The client onboarding service can approve an explicitly selected scope increase
against a live browser-bound request. It rechecks current administrator access,
client identity, callback, verified metadata and client revision in the same
transaction. Repeating an unchanged approval does not revoke existing grants.
Personal consent remains a separate action. Schema 0042 is unchanged.

## Automatic source updates producer (0.51)

Schema0042 adds space-owned public-source definitions, background grants bound
to current account/space grant revisions, fenced runs and document ownership.
`AutomaticSourceService` exposes Reader inspection and Editor revision/replay
operations. `SourceUpdater` collects outside transactions and publishes through
existing staged source services. The registered adapters are public GitHub and
websites; per-source credentials, shell execution and model calls are not supported.
Trusted embeddings can pass `github_token=` for public GitHub API quota; the
transport sends it only to the verified HTTPS GitHub API origin. Private
repositories remain rejected before content collection.

**Release note.** At the `core-v0.55.0` tag, the reference app still pins
Core 0.53.0 (schema `0046_pdf_authorization`). Core 0.52.0 introduced Drive
support through schema `0045_drive_audience`. The Core 0.55.0 package itself
uses schema `0048_consent_flows`. See the
[historical automatic source guide](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/automatic-sources.md)
for source behavior. Its app dependency and schema statement is outdated.


## Personal Data producer (0.50, schema0041)

The native-only `PersonalDataService` binds private spaces to canonical directory
providers and immutable user UUIDs before login, with personal Editor content
authority and fixed non-sharing policy. Imported content uses the existing source
pipeline, generation fences and payload-free receipts. Disable/lost directory
authority retires imports while retaining spaces and authored content.
These contracts and migrations are retained from immutable
[Core 0.50.0](https://github.com/Stell0/ns8-czero/releases/tag/core-v0.50.0),
source `280ca06639bf6df55082aca397c2a6a585d988e0`. See the upstream
[contract](https://github.com/Stell0/ns8-czero/blob/280ca06639bf6df55082aca397c2a6a585d988e0/docs/personal-data/CONTRACT.md).
Native personal-data collection and application controls remain separate work.

Schema 0052 retains resumable personal inventory cursors during upgrade. It
starts a new comparison with the first verified complete traversal after upgrade.
Use a unique scan ID per traversal and provide it to `record_checkpoint` with
the inventory digest for a successful reconciled completion. Collectors that
reset their cursor on completion pass `complete_scan_id` separately. Completions
without a scan ID can save progress. Candidates require a distinct matching
traversal in the same generation at least five minutes after the saved
completion, followed by the collector's positive control and exact absence
check before it queues removal.

Use the current issuer's configured `AccessService` when registering source
workers so they recognize a configured owner's historical block marker the
same way as staging. A byte-identical return after confirmed remote removal
starts a new source lineage. User exclusions persist. Equivalent text can
retain the current evidence and record the newest raw observation in the
import receipt. Receipts already pointing at retired staging versions may need
one fresh extraction on the next observation. Workers also fence obsolete
queued versions left by an earlier return to current bytes. Explicit local
overrides bind the selected version for ordinary source publication. For older
overrides without a version binding, workers reject versions with matching
collector provenance and the collector filename. Local edits that reuse
current evidence retire pending replacements for the imported source.

## Structured table browsing producer (0.49)

`ObjectService.list_types(populated_only=True)` returns only types with records
in its authorized selected space. The default global schema catalogue is
unchanged. `list` accepts an optional scalar schema field or `@created_at`,
`@updated_at`, `@revision` sort, with `asc`/`desc`, null/missing values last and
stable ID ties. Filtering and sorting precede bounded pagination. No migration
is required. The consumer lock remains on its published release until independent
producer publication and released-consumer acceptance complete.

## Self-service Read producer (0.48)

Schema0039 adds `readable_by_all` to spaces. Existing protected spaces default
to false; Shared remains unchanged. `SpaceService.create` accepts the optional
Boolean, and `set_access` requires a current space revision and replay key.
Baseline access is Reader, capped by current membership and credential ceilings;
explicit grants can add editing. Tightening access retires affected credentials.

`ClientOnboardingService.register_reader` accepts only a verified first-party
session bound to the pending request and a trusted validated `ClientMetadata`.
It registers a new identity for requested Read only. It never changes an existing
client, disabled identity or review hold. Network validation stays in the app. `submit(..., review_requested=False)`
binds automatic Read preparation without publishing an Admin review request;
ordinary callers retain the previous visible-review default.
The reusable Core discovery policy remains explicit; the reference application
now enables it automatically for its configured authenticated HTTPS endpoint.

Independent publication and consumer adoption require separate exact-source
acceptance. Application pins change only after verified publication.

## Cross-space reference producer (0.47)

Schema0038 adds outgoing current-resource navigation across explicitly selected
spaces. `CrossSpaceReferenceService` validates five stable endpoint kinds, hides
edges without current Read on both endpoints and permits source-authorized blind
deletion. Summaries contain no bodies, evidence or snapshots. Create requires
Read+Write; references never grant permissions or authorize publication. See the
[contract and acceptance plan](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/cross-space-references-plan.md).

## Retrieval evidence producer (0.46)

Schema0037 records embedding input format and invalidates contextual vectors on
source/Wiki label changes. `EmbeddingSettings(input_format='context-v1')` explicitly
selects bounded recorded product/version, title and original heading context.
`legacy` remains the default and retains its profile identity. Contextual search
requires complete current source/Wiki coverage and falls back explicitly while
building or refreshing its index. Citation bodies and offsets are unchanged.

Search-only whitespace normalization accepts up to 8192 raw and 512 normalized
characters. Hybrid document fusion retains one distinct `supporting_passages`
entry without changing its primary hit or RRF document ranking. Both passages
retain exact current evidence references. See the
[contracts and evaluation limits](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/retrieval-evidence.md).

> Latest-only semantics replace the previous content-history guarantee. Each logical source document and Wiki article retains one current complete generation. Old exact citations and superseded mutation replays return `content_superseded` (410); stable links open current content. Back up before the destructive upgrade and run the [read-only preflight](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/latest-only-migration.md).

Reusable Python services for C0 applications, independent of the NethServer
agent SDK and the FastAPI transport. This package owns the PostgreSQL schema,
shared application operations and trusted deterministic worker.

One database retains its original shared knowledge space and supports protected
spaces with explicit Reader/Editor grants capped by current application roles.
Application Admins can access every space under actual delegated OAuth scopes.
Object-type definitions remain shared across the instance. Services implement
persisted Reader/Editor/Admin membership, browser/OIDC sessions, objects and typed relations,
immutable document evidence/citations, authored Wiki/claims/graph, text and optional
semantic retrieval, deterministic jobs and bounded external-client grants.
The application supplies trusted adapters, authenticated actors and HTTP/MCP
transport. Requests never select Python imports, arbitrary SQL or shell commands.

See the repository [README](https://github.com/Stell0/ns8-czero/blob/main/README.md)
for supported interfaces, limits and tested versions. Native module lifecycle,
container management, route configuration and backups remain in numbered NS8
scripts outside this package. Optional providers do not determine authorization;
text search remains independent of inference. Generative operations stay outside
the runtime.

The worker runs the registered source sweep in its own transaction before
claiming jobs. A recoverable failure rolls back the sweep's database changes,
logs `C0 source sweep failed` with a bounded reason in `czero.worker`, and leaves
ready jobs eligible within the tick budget. The next tick retries the sweep.
Interruption or loss of the locked database session ends the tick.

## Knowledge compilation

`CompilationService` supplies disabled-by-default, space-scoped policy, metadata-only proposals, exact original bindings, dependencies, actor-bound run fences and persisted budgets. `CompilationPlans` composes existing knowledge operations for bounded source-backed validation, atomic publication and fresh readback. Discovery and semantic-review services coordinate incremental assessments. These services never call a model or install a scheduler; external agents supply evidence analysis and plans.

Admin policy configuration requires current authority and an actual authorization reference when enabling learning. Editor operations require current selected-space authority and Write scope. Queue-only and held plans need exact-plan approval. Automatic-supported publication is limited to eligible managed operations in the approved profile. Authored changes, uncertain/contrary content and duplicate candidates remain reviewable. Validation is structural, not proof of truth; apply returns pending verification.

Schema 0033 introduced six coordination tables. Later migrations add
current-publication discovery and assessment indexing. Core 0.45 introduced
the alternative selected-page weekly inference reservation. Check the
server's advertised input before using it. Missing external usage retains
reserved debits. Database recovery invalidates captured leases.

Search remains read-only. The external `compilation_client.feedback_after_answer` helper can separately queue one bounded proposal when enabled feedback policy and actual Read+Write permit it; it never publishes. See the [LLM Wiki guide](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/llm-wiki.md), [operations](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/knowledge-compilation/OPERATIONS.md) and [quality results](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/knowledge-compilation/RESULTS.md).

**Core 0.55.0 plan rules.** A publishable plan starts with its only
`wiki.upsert` and requires an `annotation.update` in the `verification`
namespace on the resulting `wiki_revision`, identified by the upsert's
`content.id` and `revision`. The annotation must set status `unverified` and
cite the exact chunks in the primary page's evidence binding.
`sourced-navigation-v1` permits only those two operations.
`sourced-knowledge-v1` also permits entity creation, updates, aliases and links,
plus sourced claim and relation creation and updates. The policy must allow the
target kinds. Both profiles exclude generic object operations, including
operations on registered types.
These rules supersede the operation guidance in the
[historical compiler contracts](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/knowledge-compilation/CONTRACTS.md).

### Compilation integrity upgrade preflight

Before upgrading from `0049_monitor_receipt_lookup` to `0050_compilation_integrity`,
run this read-only check on a restored copy of the database. Both invalid counts must be zero.
The upgrade converts in-range legacy counter strings to JSON integers with the
same value. It rechecks the tables under lock and retains the predecessor revision
and recorded spend if validation fails.

```sql
BEGIN READ ONLY;
SELECT (
    SELECT count(*) FROM c0_compilation_dependencies
    WHERE NOT ((start_offset IS NULL AND end_offset IS NULL)
        OR (start_offset IS NOT NULL AND end_offset IS NOT NULL
            AND start_offset >= 0 AND end_offset > start_offset))
) AS invalid_dependency_offsets,
count(*) FILTER (WHERE counters.invalid) AS invalid_budget_rows,
count(*) FILTER (WHERE counters.legacy_string AND NOT counters.invalid)
    AS normalizable_budget_rows
FROM c0_compilation_runs AS runs
CROSS JOIN LATERAL (
    SELECT bool_or(CASE
        WHEN jsonb_typeof(runs.data->fields.name) IN ('number', 'string')
            AND pg_input_is_valid(runs.data->>fields.name, 'bigint')
        THEN (runs.data->>fields.name)::bigint NOT BETWEEN 0 AND fields.maximum
        ELSE true END) AS invalid,
        bool_or(jsonb_typeof(runs.data->fields.name) = 'string') AS legacy_string
    FROM (VALUES ('requests', 1000000::bigint), ('charged_tokens', 1000000000000),
        ('observed_tokens', 1000000000000), ('unknown_requests', 1000000))
        AS fields(name, maximum)
) AS counters
WHERE runs.state = 'budget';
COMMIT;
```

Recover a partial span only when the exact retained chunk and surviving offset
establish the missing endpoint. Recover an unknown counter only from the
authoritative reservation and reconciliation records for its budget window.
Preserve the backup and resolve any ambiguous rows before retrying the upgrade.

## Private extraction units (0.37.0)

Version 0.37.0 adds private extraction staging and schema 0030.
`czero_core.extraction_queue.ExtractionQueue` is disabled by default; trusted
native actors can explicitly hand a queued original to the leased worker.
Parsing runs outside transactions. PDF pages and larger DOCX/text units retain
successful results for selective recovery; verified complete documents publish
atomically with current-generation citations and staging cleanup. A bounded pool
runs two isolated parsers by default, with an explicit maximum of four.
Queued generations also retain bounded section/block/reference metadata and
versioned chunks whose text is always an exact full-body slice. Ancestor context
contains section IDs, never invented evidence text. Existing documents are not
reindexed automatically. A valid complete body whose optional structure exceeds
its bound publishes with null structure and effective fixed chunks; parser or
integrity errors still block publication.
Optional local OCR handles only explicitly enabled
unsupported PDF pages and binds installed engine/model/settings fingerprints.
Independent Core needs no OCR tools unless that adapter is selected.
Optional cache reuse binds space/input/profile/partition identity and rechecks
current or live-staging ownership at completion; no separate body store exists. Existing source extraction remains the ordinary path. See the
[implementation contracts](https://github.com/Stell0/ns8-czero/blob/main/docs/ingestion-pipeline/PLAN.md).
Library publication and application tag/lock adoption have separate acceptance
gates. Check the repository roadmap for immutable artifacts and actual consumer
image/native evidence before adoption; a producer test is not consumer proof.

## Document BM25 (introduced in 0.44)

Ordinary source and Wiki search ranks complete eligible current documents with
BM25 and English/Italian stem variants. Numbers and identifiers in prose are
relevance signals; explicit syntax and structured filters remain exact constraints.
Schema0036 adds body-free transactional lexical derivatives and backfills retained
content without changing citation identities. Superseded derivatives cascade away.

Optional `lexical_strategy=bm25` and `lexical_ranker_version` describe the lexical
ranker separately from provider modes. Hybrid fuses document rankings; source-only
search preserves its citation-list API. No PostgreSQL extension or new runtime
dependency is required. Publication and released-consumer acceptance remain
separate. See the [query and evaluation guide](https://github.com/Stell0/ns8-czero/blob/main/docs/retrieval-benchmark.md).

## Optional verified-user admission and client onboarding

`OAuthClientService.redirect_uri_matches(callback, registered_uris)` permits a
request-selected port for a portless approved HTTP loopback callback
(`localhost`, `127.0.0.1` or `[::1]`). Host and path still match exactly; HTTPS
and registrations with explicit ports retain exact matching. Approval,
onboarding, consent and code issuance share this rule. Code redemption always
requires the exact callback, including its port, bound to the issued code.
No schema migration is required. The app's released Core lock is unchanged;
publication and consumer adoption remain separate acceptance steps.

Version0.31.1 adds `AccessService(..., admit_readers=True)` for applications that admit new verified users as Readers. The default remains closed admission for existing consumers. An explicit `set_role(..., None)` persists a block, so repeated sign-in cannot readmit a revoked user. Migration0019 preserves existing accounts without membership as blocked; owner identity and existing explicit roles remain authoritative. An application Admin must explicitly grant an old blocked identity access. Protected-space grants and delegated scopes are unchanged.

`ClientOnboardingService.begin` stages a public metadata-URL authorization
request for up to five minutes. Staging grants no approval. The trusted app
adapter fetches and validates the metadata. Only signed-in, CSRF-protected
submissions enter the Admin review queue.

Request-bound `approve` requires the requesting account itself to be an Admin
with the live browser binding. It checks the requested scopes, callback,
client metadata and, for a registered client, the expected revision. A
different Admin can review the application through the separate CIMD
approval flow. Application approval grants no personal consent. For the
requesting account, `complete` atomically consumes
the handoff and starts ordinary consent for the selected scopes. Opaque
request and browser bindings, issuer and resource checks, storage limits and
current verified sessions protect this flow. State and PKCE values stay
private. Expired, replayed or invalidated requests fail closed.

## Explicit background connections (0.32)

`NativeAuthorityService(..., connection_policy=ConnectionPolicy())` opts into
provider-attested offline authority with a thirty-day inactivity window and no
fixed maximum lifetime. The default remains bounded interactive authority.
New grants need explicit `persistent=True` consent and a same-account offline
sign-in; existing grants keep their original deadlines. Browser cookies retain
their configured idle and maximum lifetimes independently of offline activity.
Browser logout revokes bounded grants while
preserving explicitly consented background grants; connection disconnect and
current client/account revocation still deny delegated operations.

`SessionService.begin_login(background=True, session=verified_session)` binds a
five-minute, one-use login to the verified account. The OIDC adapter requests and
requires `offline_access` and verifies the same immutable identity on return and
renewal. Ordinary login never requests offline access. Pending consent can be
prepared for that round trip without extending expiry or enlarging scopes.

Persistent access tokens expire within 15 minutes by default. Refresh credentials
rotate; a keyed family/generation authenticator detects reuse of any issued old
generation while retaining only the current refresh hash. The opaque token
contains a 96-bit random family locator, a 32-bit generation and a 128-bit
domain-separated HMAC; client/resource/native identity bind its authentication.
Fabricated, future and wrong-client credentials confer no authority and cannot
revoke another family. Counter exhaustion fails closed. Existing random tokens
and bounded replay-history behavior remain supported. Signing/encryption keys
derive from the native client secret, outside database backups.

Provider support, application transport/consent, migrations, independent
artifacts, both native distributions and actual multi-day ChatGPT use each
require verification. See the repository PLAN for executed release/acceptance
evidence; the library contract alone does not establish application readiness.

## Building and verifying

Core0.35.1 pins Authlib1.9.1 to remove CVE-2026-96760's empty-signature
acceptance and include the subsequent upstream security corrections. C0 retains
its separate joserfc token verification, exact nonce/callback/resource validation
and explicit consent. The schema remains0022; no grants or sessions are upgraded.
Publication and reference-app adoption require the ordinary exact-source gates.

From the repository root:

```sh
uv build --no-sources packages/czero-core --out-dir /tmp/czero-core-dist
python -m pytest tests/packaging
```

Packaging checks install both wheel and source archive into separate clean
environments outside the checkout and exercise imports, metadata and migrations. PostgreSQL/pgvector
checks require an isolated `CZERO_TEST_DATABASE_URL`; never point tests at live data.
Only Core is installed: the NS8 SDK and reference FastAPI application are separate.

Application code can import `czero_core.core_health` and construct the domain
services against `czero_core.Database`. Database-backed operations require the
packaged schema: set `CZERO_DATABASE_URL` privately and run
`python -m czero_core.migrate` before serving requests. Repeated migration preserves
the knowledge-space identity. Never place a database URL or identity/provider
secret in source code or application logs.

Version `0.28.0` is independently published as `core-v0.28.0` from verified
source `48ac409`, adding forward migration `0016_annotations`, separate exact-content
applicability/verification histories and opt-in structured retrieval. Exact-source
local, producer/released-Core, Debian genuine upgrade and Rocky installation gates
pass, including all eight browser workflows and audited native/privacy artifacts.
Published wheel/archive checksums, independent installations, reproducibility and
repeated migrations pass. The reference app 0.43 adopts that immutable Git source;
its deployment acceptance remains a separate gate in PLAN.md.

Trusted callers use `SpaceService` for discovery, creation and revisioned grant
management. Content services select a space with `service.in_space(space_id)`;
this returns a separate service copy and never mutates shared request state.
Omitting selection always uses the original shared UUID. Invalid or unauthorized
selectors fail; direct resource UUIDs never select or authorize another space.
Core checks current membership, selected-space grants and actual bound OAuth
authority inside service transactions, including receipt replay and after waits
or optional provider calls. Revocation/regrant cannot revive captured tokens.

Shared mutation fingerprints and response shapes are preserved. Protected
receipts and uniqueness are space-bound. Re-read current content before
revisioned writes. An authorized matching retry can recover the recorded result.
If a version or revision needed to reconstruct the result has retired, Core
raises `ContentSuperseded` (HTTP 410 `content_superseded` in the reference app).
Check a claim's cited evidence separately. Changed inputs under the same key
conflict. Source citations retain their exact identities, and expired evidence
returns 410. Space-qualified transport references are an application
responsibility. Registered trusted reference resolvers must honor the canonical
caller space. Workers derive ownership from stored parents. Optional retrieval
filters candidates, counts and provider input by space and falls back to exact
vector distance when a filtered approximate scan underfills. Configuration does
not establish provider quality.

Licensed GPL-3.0-or-later; the complete license is included in both distributions.

## Core artifact publication

`.github/workflows/publish-core.yml` handles `core-v<package-version>` tags,
independently of NS8 module releases. It checks the exact checkout/source,
successful local CI and both native distributions before building artifacts.
The exact wheel/source archive is tested, including packaged PostgreSQL
migrations, before a separate narrowly scoped job creates a draft release,
checks its uploaded hashes and publishes it without replacing the module's
latest release. Replays must match existing artifact bytes; published files
are never clobbered.

The accepted M20 predecessor uses independently published Core 0.29.0:
https://github.com/Stell0/ns8-czero/releases/tag/core-v0.29.0.
Its accepted AM6 application source is `97a7a1b` (app 0.45/schema 0016).
Core 0.30 renewal and its application adoption have separate gates;
library publication does not establish deployment acceptance.
Consult PLAN.md for subsequent exact-source publication gates and actual
consumer/Renovate evidence; a started workflow does not establish acceptance.

Release builds also normalize generated source-archive ownership, timestamps,
permissions and gzip metadata with `scripts/normalize-core-sdist.py` and the
source commit's `SOURCE_DATE_EPOCH`. Wheel and normalized archive rebuild hashes
are checked; package contents are preserved. Setuptools source archives alone
retain build-host metadata, so raw uv sdist output is not a replayable release
artifact. This development helper stays outside the installed Core package.
Build the final wheel from the normalized archive under umask 022 to avoid
checkout group-write modes changing ZIP metadata. Its bytes reproduce the
published wheel across build hosts.

## Independent installation

Use a Python 3.12–3.14 virtual environment. This example installs the published
Core 0.55.0 generation (schema `0048_consent_flows`). Use the
[release assets](https://github.com/Stell0/ns8-czero/releases/tag/core-v0.55.0)
or the immutable Git tag at source `a85dac044bc4b38e0bb581111cda4a04a104124a`.

```sh
uv pip install "czero-core @ git+https://github.com/Stell0/ns8-czero.git@core-v0.55.0#subdirectory=packages/czero-core"
```

For this release line, declare `>=0.55.0,<0.56.0` and the reviewed Git tag in
`[tool.uv.sources]`, then commit `uv.lock`. Never replace the
released source with a local checkout implicitly. The template producer can
opt in with `CZERO_CORE_SOURCE=local`; this affects only its build environment.
Minor/breaking releases require separate compatibility and migration review.


## Text evidence submission (0.25.0)

`SourceService.ingest_text(actor, idempotency_key=..., title=..., body=...,
media_type="text/plain", metadata={})` adds UTF-8 text through the existing
immutable source-version, extraction-job and original-cleanup pipeline. Plain
text and Markdown are accepted, up to 131072 UTF-8 bytes; empty/whitespace-only,
NUL and malformed Unicode are rejected. Titles use the existing 256-character
bound and metadata the existing 16 KiB JSON bound. Keys are 1–128 ASCII letters,
digits, underscores, periods, colons or hyphens. Persisted Editor authorization
is checked inside the receipt transaction, including after waiting for its lock.

The result contains `source_id`, version `id`, `content_hash`, `job_id` and actual
state at submission. A same-actor/key replay returns that original receipt
even after extraction finishes, unless the recorded version has retired.
A retired version returns `content_superseded` (HTTP 410). Poll `versions`,
then use `document`, `chunks` and `citation` to obtain ready evidence. A changed
payload under the same key conflicts. This actor/key namespace is shared with Wiki/knowledge writes;
use distinct keys for separate operations. Content hashes also reuse identical
versions across distinct keys. Extraction and evidence claims retain their existing readiness checks.

To append an immutable version, supply `source_id` and `expected_revision`, plus
the existing source's exact title/metadata. Provenance is not silently changed.
Concurrent stale updates conflict; replay of the winning key remains safe.
Originals are handled by the existing storage/cleanup/backup pipeline. As with
file ingestion, uncertain database commit failures retain potentially committed
originals rather than deleting recoverable evidence.

This additive Core minor keeps schema `0013_oauth_consent` and existing service
contracts. The reference app's released dependency remains 0.24.2 during Core
publication preparation; the REST/MCP text operation will require released 0.25.0
in the subsequent application increment. No external provider or generative
operation is needed to store or extract text. Submit only selected, sanitized
session evidence; C0 does not redact it or execute instructions in its contents.


## Safe Wiki maintenance (0.26.0)

`WikiService.resolve_page(actor, slug, include_deleted=False)` returns the exact
existing page and current immutable content revision. Slugs retain the existing
lowercase ASCII grammar and 128-character bound; no fuzzy lookup, case folding or
implicit normalization occurs. Archived pages require explicit `include_deleted`.
Persisted Reader membership is checked on every lookup.

`WikiService.upsert_page(actor, slug, title, body, metadata={},
expected_revision=None, idempotency_key=...)` creates only when the revision is
omitted. An existing slug, including an archived page, conflicts. Supplying an
expected revision updates only that existing page: absent slugs raise
`KnowledgeNotFound`; stale or archived pages raise `KnowledgeConflict`.

The return shape matches the existing page API: `id`, `revision` and immutable
`content`, including `content_hash`. The body limit remains 131072 UTF-8 bytes,
metadata 16 KiB JSON and title 256 characters. Core 0.26 originally retained
snapshots after edits and archive. With latest-only storage, a matching retry
by the same actor in the same space can recover a Wiki result while its recorded
revision is current. An edit or archive that advances the revision causes replay
to raise `ContentSuperseded` (HTTP 410). A changed request or another operation
under the same key conflicts. After a conflict or 410, read the current page by
its stable ID, or resolve its exact slug in the same space using
`include_deleted=True` to include archived pages. Reconcile the intended write
against that state. If a changed write is still appropriate, submit it with the
current expected revision and a new key. Fresh persisted Editor checks occur
before and after the existing receipt lock. Failed writes roll back page,
revision, event and receipt together. The 0.26 addition preserved create/update
operations and fingerprints and required no schema migration.

`czero_core.knowledge.EvidenceNotReady` subclasses `KnowledgeConflict`. Claim
creation and evidence attachment require actual immutable chunks and verify the
parent source version is ready within the authorized transaction. Missing chunks
remain `KnowledgeNotFound`; archived ready evidence remains valid. This does not
relax sourced assertion requirements or introduce inference.

During publication preparation the reference app still pins released Core
0.25.0; its explicit local producer override alone uses the 0.26.0 candidate.
The released application increment follows verified immutable artifact publication.

## Content annotations (0.28.0)

`AnnotationService(database, access)` uses the same immutable `in_space` selector
as content services. `ContentTarget(kind, id, revision)` identifies an exact
`source_version`, `wiki_revision`, `entity`, `object` or `claim`. Source/Wiki IDs
are their immutable version/revision UUIDs; `revision` is their stored number.
Other kinds use the record UUID and observed revision. Reads return a typed
reference with its parent resource, content hash and space.

`get(actor, target, namespace)` and `history(...)` read `applicability` and
`verification` separately. Missing metadata has annotation revision zero,
`value=None` and status `unknown`; it does not create a row. `update(actor,
target, namespace, value, expected_revision=..., idempotency_key=...)` requires
an explicit annotation revision, with zero for create-only. Each successful
update retains one current annotation value and a payload-free commit-ordered event.
Independent writers have one winner; a current retry reconciles after fresh
authorization, while a superseded annotation request returns ContentSuperseded.

Applicability values support literal `products`, `components`, `version_tags`,
`status`, `observed_at`, `confidence` and bounded `extensions`. Verification has
its own `status`, `observed_at`, `verified_at`, `confidence` and `extensions`.
Times require an offset and normalize to UTC. Tags are exact strings, not version
ranges or prefixes. Status strings remain literal, including unknown future
values. Missing fields remain unknown; no inference adds verification. Values
retain the existing sixteen-KiB JSON budget. Ready extraction is required before
marking a source version verified.

Changing a mutable entity/object/claim makes an old observed revision stale for
new writes. Existing annotations remain readable at their exact old target;
new content has no inherited verification. Removed source/Wiki
targets are explicitly stale. Object removal retains its current annotation anchor
and value through the established same-space retained-reference pattern. Reads
report whether the target is still current or archived. Annotation writes never
change strict object data or retained evidence/Wiki provenance. This API is released in Core 0.28.0; application deployment acceptance remains
a separate AM4 gate in PLAN.

## Structured retrieval (0.28.0)

`StructuredSearchService(database, access, **retrieval_options)` reuses existing
provider configuration and immutable `in_space` selection. `search(actor, query,
filters=StructuredFilters(...), limit=20, mode='auto', rerank=None)` is opt-in;
`SearchService` keeps its existing signature, default behavior and result shape.
Omitted categories select source and current Wiki evidence. Explicit categories
also include entity, object and claim, retrieved through deterministic PostgreSQL
text queries (including entity aliases). Structured records never enter optional
embedding or relevance-scoring requests.

`StructuredFilters` accepts `categories`, `products`, `components`, `version_tags`,
`statuses` (applicability), `verification_statuses`, `archive` (`active`, `archived`
or `all`), and inclusive `created_from/to`, `observed_from/to` and `verified_from/to`
intervals. Times require a timezone and normalize to UTC; observation time comes
from applicability and verification time from verification. Lists must be
nonempty when supplied. Fields combine with AND, values within a field with OR;
tags match exact literal strings. `8.4` does not match `8.40` or a version range.
Unannotated content remains unknown and matches an explicit `unknown` status.

Space, archive and applicability eligibility precede candidate limits, counts,
text ranking, vector pruning and provider inputs. Filtered semantic readiness uses
the same predicate; underfilled ANN results use a filtered exact-distance fallback.
The existing provider-unavailable text fallback and post-provider authority
rechecks apply. Optional providers process only selected source/Wiki evidence;
each hit reports its actual retrieval method, and mixed results retain the
`structured_text` distinction. No provider configuration is selected by a request.

Results carry typed `reference` fields (`kind`, `id`, observed `revision`,
`space_id`, `resource_id`) plus independent applicability/verification revision,
status and value summaries. Source hits retain immutable chunk citations; Wiki
hits retain immutable revision references. Mutable entity/object/claim references
are observations, not immutable evidence citations. Claim `evidence_refs` contain
bounded immutable chunk/version/hash identities that clients resolve separately.
Editing content never carries verification from its old revision. Current search
excludes archived content by default; historical annotations remain explicitly
readable through the annotation API.

## Atomic consolidation (0.29.0)

`KnowledgeBundleService(database, access).in_space(space_id).apply(actor,
operations, idempotency_key=...)` publishes one to twenty-five content mutations
in one transaction. Omitting selection uses the original Shared space. The whole
operations array has the existing 256-KiB JSON bound, sixteen-level/4096-node
complexity limit and ordinary per-resource bounds. Failed writes leave no
partial records, revisions, metadata events, cursors or retry receipt.

Each step is `{"operation":"wiki.upsert","arguments":{...}}`. The fixed
operation set is `wiki.upsert/archive`, `entity.create/update/archive/alias/link/
unlink`, `claim.create/update/archive`, `relation.create/update`,
`object.create/update/delete` and `annotation.update`. Arguments use the existing
service method names; object mutations use `object_id` and optional `tags`.
Annotation targets are `{kind,id,revision}` dictionaries. Claim time arguments
are timezone-aware ISO strings. Existing expected revisions are required for
updates; Wiki upsert without one remains create-only. Ready evidence is required
for sourced claims, evidence references and source verification. No file
ingestion, external calls, jobs, schemas, grants or native operations are allowed.

An argument value `{"$result":0,"path":"id"}` references an earlier step's
typed result. Allowed paths are `id`, `revision`, `content.id` and
`content.number`; UUID/revision validation still applies to the receiving
argument. References can occur in nested targets/lists. Indices are zero-based;
forward/self references, unknown paths and absent fields fail. `$result` is
reserved within bundle arguments. A step cannot select another space or supply
its own idempotency key.

The result is `{space_id,results}`, ordered like the steps. One actor/space-bound
receipt covers the complete request. Core 0.29 originally returned the stored
whole snapshot after subsequent edits or archive. After a lost response,
retry the original bundle with the same actor, space, operations and
idempotency key. With latest-only storage, a matching receipt can recover
the complete result while the revisions it checks remain available.
A superseded revision checked during replay raises `ContentSuperseded`
(HTTP 410) for the whole replay. This does not undo a committed bundle.
A retry can also encounter retired evidence during a first execution.
A 410 alone cannot tell you whether the original request committed.

Read current resources by their stable IDs in the same space.
If a lost response left a new ID unknown, use the original inputs to locate
the resource, for example by resolving the exact Wiki slug with
`include_deleted=True`. Stop for review on a missing or ambiguous match,
or whenever a step's outcome is unclear. A generated object ID may have no
unique lookup key. Repeating a create with a fresh key can duplicate it.
Reconcile all steps and submit only necessary follow-up writes with current
expected revisions and a new key. Changed payloads under
the same key conflict. Current persisted role, space grant and actual OAuth
authority are checked after lock waits and before old receipt replay. Revocation
cannot be reversed by regranting old tokens. Existing individual mutation
APIs/fingerprints remain unchanged; object-only batches retain their existing
behavior. Object and knowledge event mutexes use a fixed order before authority
locks, and domain helpers share the outer connection.

## Maintenance annotations (0.29.0)

Applicability additionally accepts literal `knowledge_type` (one to sixty-four
characters) and `supersedes`, up to thirty-two `{kind,id,revision}` exact-content
references. Both namespaces accept `source_references`, up to thirty-two
`{"kind":"chunk","id":"<immutable-chunk-uuid>"}` references. Resolve the
chunk citation separately for retained text/hash/location. References are
validated within the selected space; source chunks must belong to ready versions.
Supersession retains the earlier target's observed identity/hash, including an
unannotated object later removed through ordinary CRUD. It never archives prior
content, changes an assertion or moves verification to replacement content.
Self-supersession is invalid. Retained historical anchors remain explicitly
readable, without synthesizing an annotation or verified status.
Standalone supersession writes referencing objects acquire the object mutex
before the knowledge mutex, preventing row-order deadlocks with ordinary object
batches. Existing annotation requests retain their original lock path.

The complete contract therefore uses applicability `knowledge_type`, `status`,
`confidence`, `observed_at`, `products`, `components`, exact `version_tags`,
`supersedes`, `source_references` and `extensions`; verification independently
uses `status`, `confidence`, `observed_at`, `verified_at`, `source_references`
and `extensions`. Missing metadata means unknown. Future literal types/statuses,
explicit null confidence/times, contradictions and old histories are preserved.
The sixteen-KiB value bound, expected annotation revisions and old retry
fingerprints remain unchanged. Version 0.29 adds no migration: its schema is
`0016_annotations`. Its immutable publication and AM5/AM6 acceptance evidence are
recorded in the repository PLAN.


## Renewable authority (0.30)

Forward migration `0017_session_renewal` adds optional native-authority references
to browser sessions and delegated grants. Existing rows keep their exact fixed
expiry and receive no renewal rights. A trusted application can compose
`NativeAuthorityService`, `SessionService` and `OAuthGrantService` with the same
AccessService/native client. Only an authenticated `RenewalResult` from the trusted
OIDC exchange opts in. The default SessionPolicy is eight hours absolute and one
hour idle; integer bounds are 60–86400 seconds with idle <= absolute. Every new
authority snapshots its limits; increasing configuration never extends it.

Native credentials use authenticated, context-bound encryption derived from the
private native client secret. They never belong in public DTOs or logs. Provider
checks precede grant/content transactions. A durable checking marker and per-row
session advisory lock serialize native rotation across processes; an interrupted
check or ambiguous refresh response requires fresh sign-in. Definite transient
outage denies access without extending authority and may recover before its
existing idle/absolute deadline. OIDC checks preserve the original issuer,
subject, audience, authorized party and authentication time, and validate an
optional refreshed nonce and access-token hash.

Captured browser and delegated actors recheck persisted authority inside Core
transactions. Local cookie-bound CSRF logout revokes the session and its linked
grants without contacting the provider. OAuth refresh rotates, narrows scopes
durably and revokes the family on replay. Newly issued access tokens are
bounded by the remaining grant and idle authority and by
`CZERO_OAUTH_ACCESS_SECONDS` (default 900, range 300–3600).
Unchanged update/restart can preserve
credentials; native client/secret replacement requires new authentication.

The reference application must explicitly enable these trusted adapters. Exact
release, released dependency adoption and application deployment evidence are
tracked separately in the repository PLAN.


## Provider refresh windows

Core 0.30.1 renews active native sessions before both access expiry and
any shorter provider refresh window. Provider token responses establish a
private encrypted renewal deadline, capped at five minutes and never extended
by introspection. Schema 0017 and existing absolute/idle bounds remain unchanged.
Old renewable credentials acquire this scheduling metadata through a real
serialized provider refresh; fixed legacy sessions gain no renewal authority.
Core 0.30.0 remains immutable; corrected 0.30.1 publication and renewed application
acceptance are pending. Provider configuration is unchanged.


## Optional approved client metadata

Core0.31.0/schema0018 adds default-off CIMD policy and Admin-approved exact public
client URL bindings while preserving manual UUID clients and their stored grants.
Core validates bounded metadata without HTTP or DNS dependencies; application
adapters perform safe fetching and supply short-lived trusted verification proofs
for new consent. Existing grants use approved local metadata through outages.
Relevant changes require explicit reapproval; global off, reapproval and client
disable revoke affected authority without reviving tokens when reenabled.
Publication and application acceptance remain pending in PLAN.md. The producer
application temporarily accepts both0.30.1 and0.31 while its released source/lock
remain pinned to0.30.1; final M19 adoption narrows the supported range to0.31.

The trusted `CimdPolicyService(database)` synchronizes installation policy even
when authentication is unavailable. It never needs a synthetic account or
provides administrator approval. `CimdService(access)` adds account-authorized
approval and consent verification on the same persisted policy.

## Workspace access administration (0.33.0)

`WorkspaceAccessService(grants)` composes existing access, onboarding, CIMD and
OAuth grant services for a first-party administrator. `overview(actor, limit=25,
offset=0)` returns safe account summaries, explicit block state, permission
revision and pending count. `applications(actor, account_id, limit=10, offset=0)`
returns exact request/connection summaries with `has_more`. Requested scopes,
consented scopes and current effective capabilities remain distinct. Manage
scope implies neither Read nor Write. These summaries do not contact providers
or extend authority; a stale provider proof is `renewal_required`.

`decline(actor, request_id)` cancels one five-minute onboarding handoff;
`disconnect(actor, grant_id)` removes one matching connection, waiting for
in-flight operations without revoking sibling native authority. Request-bound
`approve(...)` uses the existing CIMD transaction, rechecks the current user,
policy and request, preserves prior allowed scopes and rejects disabled clients.
It changes no membership and issues no credentials. All these methods require a
current first-party Admin; they are not newly exposed MCP operations.

`AccessService.set_role(..., expected_revision=n)` optionally rejects stale
edits with `AccessConflict`, including role changes followed by a return to the
same role. An unchanged revision-bound save does nothing. Legacy calls retain
their existing invalidation behavior. Real changes invalidate the target's
connections. Blocking remains explicit and persistent; the owner cannot be
blocked. Schema0021 adds only an account access revision and a separate random
request UUID; browser request secrets and all original authority remain intact.

## Protected research projects (0.34.0)

`ProjectService(database, access).in_space(space_id)` composes validated manifest,
topic governance, atomic queue/budget/run leasing, monitoring, evidence/results,
reporting, calendar and maintenance over existing protected typed/knowledge
storage. Managed immutable object schemas require trusted operations; ordinary
object writes cannot bypass policy. Current roles/scopes are checked inside the
transaction. Logical receipts and fenced state are separate from uncertain
external calls. Sources, Wiki revisions, claims and annotations reuse their
existing services. There is no generative runtime or arbitrary job handler.

`export_page(actor, kind, ...)` uses an explicit read-only catalog, current Reader
authority, scoped cursors, finite aggregate pages and immutable text fragments.
It includes actual project/knowledge identities and available histories, not
authority tables, server paths or unavailable historical payloads. Multi-request
export is change-detected, not a transaction snapshot or native backup. Client
collectors, YAML and legacy/static preparation are external integration code,
not Core dependencies. This additive version keeps database schema0021 and
existing knowledge, grant, OAuth, job and schedule contracts. Managed project
types are installed only through authorized project setup/configuration, with
immutable schemas and explicit history for compatible additions.

Project identity is the existing protected space UUID; Shared is never a project
fallback. Defaults are five ordinary/ten total daily attempts, urgent-only extra
slots, +20 causal expansion and three children. Primary monitoring has separate
positive finite caps and consumes no queue slots. Core verifies actual immutable
passages, exact claim/Wiki revisions and saved report membership; semantic truth
and all generative research remain external. IANA occurrence calculation and
runner observations do not install or verify an external scheduled task.

Release/default-consumer evidence lives in PLAN.md. The consumer manifest and
frozen lock select the actual immutable release; local producer builds require
the explicit development override. Never infer publication, deployment or
external-agent acceptance from package metadata. See the versioned repository's
docs/projects contracts for APIs, limits, recovery and migration preparation.

## Remembered website sessions (0.35)

Migration 0022 adds ordinary-by-default browser/login flags and five-minute
one-use first-party sign-in intents. Trusted applications validate Origin and
the browser binding before selecting `begin_login(remembered=True)`. The OIDC
adapter requests explicit offline consent and verifies its issuance and account
before `SessionService.create(..., remembered=True)` can store encrypted renewal
authority. Missing offline scope or refresh credentials fails remembered issuance.

A remembered browser has a fixed seven-day inactivity policy, independent of
ordinary session limits and background-connection consent. Call `get` before
protected work, then `renew_browser` only after a successful authenticated browser
response. That final transaction rechecks current membership, native authority
and the live cookie; it cannot revive expiry or logout. Send only the opaque
Secure/HttpOnly/SameSite cookie, renewing its seven-day expiry after success.
Ordinary browsers also retain their own idle deadline; migration snapshots the
existing deadline without extending it. Delegated traffic never renews browser
inactivity or calls `renew_browser`. Ordinary OAuth grants from a
remembered browser keep the configured finite session maximum. Persistent grants
still require separate explicit background consent and retain their independent
inactivity policy, including when that policy is shorter than seven days.
Existing browser sessions, grants and login states are never promoted.

After a successful authenticated sign-in, call `replace_browser` for the prior
cookie before issuing its replacement. This retires stale browser requests while
preserving already authorized client grants and their original finite/inactivity
bounds. Explicit logout retains its existing revocation behavior.

## Complete current documents and destructive migration

`DocumentService(database, access).in_space(space_id)` provides bounded discovery,
complete current reads and exact-version containing-document resolution under
current Reader authority and delegated `c0:read`. Source UUIDs and multipart
parent UUIDs remain stable. Verified current `c0_project_source_part_v1` membership
replaces historical snapshot/sync dependencies. Assembly validates retained full
bodies, byte ranges, order and hashes; queued or corrupt replacements cannot
replace the complete current publication. Limits remain unchanged.

Source/Wiki storage is latest-only. Migration 0023 verifies current multipart
parents, prunes superseded bodies and derivatives, thins receipts, invalidates
evidence and queues original-file deletion. Old writers are rejected by the
protocol fence. Run the read-only preflight and back up before upgrade; data
rollback needs an external pre-upgrade backup. See the
[migration instructions](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/latest-only-migration.md).

**Publishing at `core-v0.55.0`.** The project publisher sends plain text and
Markdown up to 128 KiB through `sources_ingest_text`. It uses one REST upload for
larger new text within both extraction limits (2 MiB of UTF-8 and one million
characters). Text beyond either limit is split into at most 100 UTF-8 parts of
at most 128 KiB each. Unchanged retries preserve existing multipart layouts.
The publisher uploads PDF and DOCX as single files, retains their originals,
and caps each upload at 10 MiB. Core accepts PDF uploads up to 100 MiB.
These rules supersede the upload guidance in the
[historical full-document guide](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/full-documents.md).

Expired exact evidence and stale replay requests raise `ContentSuperseded`
(`content_superseded`, mapped by the app to 410). Stable links read current content.
Compatibility history methods list current content only. Unchanged bytes retain
body/chunk/vector IDs; metadata/archive counters may advance independently.

`DocumentService.outline/sections/references/context_bundle` provide bounded
read-only context at an exact current logical revision, with selected source
spans, citation handles, explicit omissions and no fallback or external fetch.
Legacy complete-document responses retain their exact shape. See the
[selective context contract](https://github.com/Stell0/ns8-czero/blob/main/docs/ingestion-pipeline/M8.md).

`ExtractionQueue.progress` returns bounded source progress; `runs` and `units`
require current selected-space Admin authority and never return staging bodies.
Cancellation optionally binds the expected revision and cannot cancel a published
run. Operator retry retains the original run actor. `SourceService.reindex` is an
explicit revision/idempotency-bound retained-original operation, with fresh exact
publication and no implicit corpus backfill. Schema 0030 adds only its intent flag.

## Personal automation credentials (0.38 producer candidate)

`ApiKeyService` issues personal, hashed REST/MCP credentials restricted to explicit
scopes and spaces. Schemas0031/0032 are additive; the latter revokes prototype keys whose
issuance revisions cannot be reconstructed. Trusted applications must preserve
`Actor.api_key_binding` through policy adapters and enforce it through Core
transactions; API-key credentials are never native extraction authority.
See the [API-key contracts](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/api-keys.md).

## Resumable embedding indexing

Enabled automatic embedding indexing queues one bounded successor after progress
unless another indexing job is already pending. Empty batches terminate the chain;
pausing the embedding schedule prevents further continuations. Existing job
retry/backoff, transaction completion and worker limits remain authoritative.
Schema revision `0053_worker_fairness` stores the next job class preference.
When indexing and ordinary jobs both remain eligible, every two claims serve
both classes, including across one-job ticks and worker restarts. A committed
claim records a preference for the other class even when the previous
preference was unavailable.
Selected-space index status retains `indexed` and adds current eligible
`source_indexed` and `wiki_indexed` counts.


## Guarded external knowledge compilation (introduced in 0.40)

`CompilationService.in_space(space_id)` exposes guarded plan operations over
the six schema0033 coordination tables and existing atomic knowledge services.
Reasoning and model invocation remain external. Policies start disabled.

Task metadata supplies the managed slug. `target_bindings` provides bounded,
read-only lookup of target identities, hashes and ownership for tool-only agents
without a local hashing utility. Actual content must still be read separately and
compared. Plans bind exact original passages/hashes, current targets, dedup
decisions, classification, profile and live run fence. `validate_plan` provides
dry-run validation and rolls back trial writes from the bundle. `apply_plan`
commits content, dependencies and the metadata-only outcome together, leaving the
task `applied_pending_verify`. After matching fresh readback, `verify_plan`
persists verification and marks the task `succeeded`. Queue-only, authored,
uncertain/contrary and expanded graph changes require an Editor's exact-plan
approval. No automatic verified status, authored deletion or source replacement.
Old exact evidence is never rebound after 410.
`compilation_client.navigation_plan/compile_plan/verify_pending`
are optional external-process helpers, not server/worker callbacks or an LLM runtime.
See the [portable agent protocol](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/plugins/c0-knowledge/references/compiler.md).

**Core 0.55.0 validation response.** `validate_plan` returns `outcome`,
`plan_hash`, `identity_digest`, `task_id`, `task_revision`, `run_revision`,
`classification` and `publication_supported`. Read individual bindings through
`source_bindings` and `target_bindings`. This response supersedes the normalized
metadata bindings described in the
[historical M2 guide](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/knowledge-compilation/M2.md).


### Incremental maintenance (producer 0.41, schema0034)

`CompilationService.discover` advances a bounded publication/reconciliation cursor
in the existing coordination store and queues `source_assessment` tasks. Private
source/snapshot sequence markers order current complete publications. Incomplete
first extraction never counts as coverage; queued/failed replacement retains the
last complete generation. Assessment tasks consume document/model budgets and
cannot publish. `assess` records bounded child proposal identities and findings;
only fresh support and actual verified children advance successful coverage.
`discovery` is read-only, including on absent policy.

`semantic_select`/`semantic_review` provide bounded ordinary-space weekly review
using the same SQL selector as project maintenance. Configured projects retain
their existing semantic/audit APIs and host task. Daily/weekly compiler claims
require their actual `project_lease`, preserving scope/configuration and stricter
caps. No scheduler, project initialization or model execution is installed.
External hosts may call `compilation_client.maintenance_step` with their own
reasoning callback and supported authenticated connection. It records model
reservations/outcomes and returns child work for the existing M2 engine; it is
not a provider runner or CLI. See the repository knowledge-compilation M3 contract.

### Bounded retrieval feedback (producer 0.43, schema0035)

`compilation_client.feedback_after_answer` is an optional external-process step.
The host must first deliver its answer and supply actual-scope capability names.
Explicit read-only tasks, missing Write, absent material signal and disabled policy
skip learning. The exact space
effective role and current originals/Wiki/tasks are checked before at most one
metadata-only retrieval proposal and independent task readback. The seven-call,
five-second bound has no model call, publication, server hook or automatic retry.
Uncertain writes retain the caller's recovery identity; exceptions never replace
the already delivered answer. Queries, answers and conversation/benchmark text
are not inputs. Canonical topic/label metadata must derive from original evidence.
Both queue-only and automatic-supported policies can defer actual compilation to
the common engine. No new API/table or released consumer adoption. Schema0035 adds only the partial
assessment-key index omitted by0034; original rows and bounded SQL checks remain
unchanged.

## System One relevance scoring (producer 0.42)

`SystemOneClient` uses the [OpenAI Decisions API](https://developers.openai.com/api/docs/guides/decisions)
with named predicate questions and complete finite 0–1 probability answers.
Configure the full HTTPS endpoint and `gpt-6-luna` model with an administrator-owned
key. The former JEV/Kev protocol is removed; replace legacy descriptors explicitly.
The public `score(query, candidates)` result, search modes and configuration format
are unchanged. Refusals, incomplete answers and provider failures preserve ordinary
ranking with a disclosed fallback; they never decide authorization.

Scoring remains bounded to sixteen 2 KiB excerpts and the existing absolute
five-second maximum deadline. Rerank retains the unscored tail; filter returns
only evaluated candidates above the configured threshold. Empty candidate sets
complete the requested search stage without contacting the provider.


Core 0.45 extended the metadata-only `reserve_model` checkpoint for a pending
ordinary-space weekly semantic page. Supply `semantic_page_id` and current
`source_bindings` in place of `task_id` and `expected_task_revision`. The same actor/space/fence,
source/target guards, shared budgets and unknown-usage recovery apply. No table,
operation or migration is added; schema0036 and all existing task/publication
contracts remain. Check the server's advertised input for this capability.
See the [M5 contract](https://github.com/Stell0/ns8-czero/blob/core-v0.55.0/docs/knowledge-compilation/M5.md).
