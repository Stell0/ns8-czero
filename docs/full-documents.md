# Complete current source documents

Use **Sources** to read the full document behind a search result or Wiki
citation. C0 keeps one complete current version of each source, including its
original file when the uploader chose to retain it.

## Open a source and check its evidence

1. Open a document from **Sources**, or follow a search result or citation.
2. Use **On this page** to jump to a heading. When you follow an exact citation,
   check the highlighted passage in the context of the whole document.
3. Review the source's origin and extraction status. If the original file was
   retained, you can download it from the document page when your access permits.
4. If the citation says the evidence was superseded, open the current document
   from the separate link when offered. Check the current passage before citing
   it in an answer or editing a Wiki article.

A replacement becomes visible after it finishes processing and C0 validates
the whole document. In the meantime you can still read the previous version.

## Identity and publication

A single-source document keeps its source UUID. A multipart document keeps its
`c0_project_source_snapshot_v1` UUID. Its current generation has verified
`c0_project_source_part_v1` membership; the document reader no longer depends on
snapshot or synchronization history. Generation identities are never recycled,
including A → B → A updates. Counters remain monotonic concurrency controls.

Core stages a replacement, extracts it, validates all retained document bodies,
and atomically publishes the complete generation. It verifies ordered parts,
contiguous UTF-8 byte ranges, hashes, parent identity and whole-document hash.
Overlapping search chunks are never assembly input. Pending, failed or corrupt
parts leave the previous publication intact. An initial incomplete import reports
`state=incomplete`, `body=null` and cannot enter ordinary search. A part is only
technical staging until its whole parent publishes.

Publication deletes superseded source bodies, originals, extracted documents,
chunks, vectors and obsolete part membership. Wiki updates retain one current
body. Database cleanup is transactional; durable file-deletion intents are retried
by the worker after rechecking ownership. Abandoned staging is bounded and expires
after 24 hours. There is no configurable content-history retention.

Archiving preserves the current body and existing archive semantics. Old manuals
for different product versions and separately authored reports remain distinct
current documents. Authored quotations remain authored text; expired evidence is
marked stale instead of deleting the author's work.

Multipart inventory checks the structure of the full recorded membership.
`missing_or_unready_part` indicates that a listed part lacks a ready receipt,
version or extracted document. `invalid_part_membership` indicates inconsistent
membership metadata. Exact reads additionally verify complete bodies and
hashes. Use the logical parent ID for whole-document reads and the individual
technical source IDs for version diagnostics. Repair a managed import using
verified original parts and the whole-document publication workflow. For a
damaged membership list with every original part and current verified receipt
still intact, start a fresh sync with the ingestion publisher. It uses
`project_source_snapshot_set` with the same complete content hash, the full
current part receipt set, the current snapshot revision and a fresh replay key.
For PDF and DOCX, C0 verifies the retained original before repairing membership.
A successful repair preserves the logical ID and exact part citations. If a
current part cannot be verified, review the source and reacquire the original
evidence before reimporting.

## Interfaces and expired evidence

| Read | REST | MCP tool |
| --- | --- | --- |
| Bounded current summaries | `GET /api/v1/source-documents` | `source_documents_list` |
| Complete current body | `GET /api/v1/source-documents/{logical_document_id}` | `source_documents_get` |
| Current containing document | `GET /api/v1/source-versions/{version_id}/full-document` | `source_version_document_get` |

Every operation rechecks current Reader authority and explicit protected-space
selection; delegated calls require `c0:read`. Authorization precedes tombstone
lookup, so another space's expired IDs reveal no metadata. No denied-space fallback
is allowed. Listings contain 1–100 metadata summaries; selecting a document reads
its body. Retained technical compatibility history routes list current content
only. History tools are removed from MCP capabilities and the reader has no
history selector or rollback action.

A stable logical URL opens current content. An exact generation/version/chunk
citation selects only that evidence. Once retired, it returns HTTP 410 with
`content_superseded` (the same structured MCP error), never new text under the old
identity. A reader may offer a separately labelled current-document link. Minimal
tombstones contain IDs, generation, hash and status only. Claims and annotations
whose evidence expires report stale/unsupported evidence. Changed content never
inherits verification. No deterministic evidence-transfer rule is implemented.

An optional `revision_id` must match the current generation. Concurrent read
snapshots retain explicit generation identity; searches recheck returned current
IDs and may report `content_superseded` when publication races the request. Bytes
already delivered cannot be recalled. Superseded mutation replays likewise return
410; callers read current state, reconcile and use a new key with the current
expected revision. Replay receipts contain no retired bodies.

## Formatting and limits

The existing markdown-it 15.0.2 token renderer uses local assets and inactive raw
HTML/media. Markdown headings, tables, lists, fenced code and links are rendered
with a TOC. Large Markdown is parsed in a local worker and rendered in bounded
batches; selection/access-loss guards invalidate late results. Relative links use
validated provenance and local heading anchors remain local. PDF/DOCX/plain text
retain extracted text without claiming original visual layout.

A logical parent is limited to 16 MiB. Each extracted part is limited to 2 MiB
of UTF-8 and one million characters. The project publisher keeps new plain text
and Markdown within both extraction limits in one part. It sends text parts up
to 128 KiB through `sources_ingest_text` and larger single text parts as one REST
file upload. Text beyond either extraction limit is split into at most 100
UTF-8 parts of at most 128 KiB each. Unchanged retries preserve an existing
multipart layout.

The project publisher sends a PDF or DOCX as one REST file with the original
retained. Its file-upload limit is 10 MiB, and it rejects larger files.
Normalized UTF-8/LF Markdown must hash exactly like retained readback. The MCP
response limit is 8 MiB. REST and browser reads handle larger bodies.

Navigation groups explicit product, version, language and path metadata, without
inferring dates or versions from prose. Each bounded summary page reports its own
incomplete navigation; this is not a full-corpus hierarchy download.

See the [migration/preflight](latest-only-migration.md),
[website recipe](../samples/ingestion/examples/website/README.md) and
[real-browser acceptance command](development.md#full-document-playwright-acceptance).

An unchanged multipart part may retain its existing version/chunk IDs only when
retained bytes and hashes match exactly and the new whole-document membership
passes order, range and parent-hash validation. This deterministic reuse preserves
that exact unchanged evidence; it does not transfer verification to different
bytes or to another part. Wiki metadata/archive changes may advance concurrency
counters while retaining byte-identical body/chunk/vector identities. No semantic
verification is inferred from either reuse rule.

Before the first multipart publication, discovery shows one incomplete first-part
entry with no readable body. Current membership replaces that pending entry with
the verified logical parent after atomic publication; its source link still opens
the current complete parent. Other unpublished parts are not listed separately.

Technical version listings expose staged replacements only to current Editors/Admins
with write scope. Readers and read-only delegated clients receive the current
version only; incomplete document summaries remain visible without staged bodies.

Original downloads pin a verified open file before delivery. The
`X-C0-Source-Version` and `X-C0-Content-SHA256` headers identify the exact original,
including byte-range responses. An already opened request may finish delivering
that identified generation after replacement; its stable current link is separate.
Retirement before opening rechecks current authority and reports superseded
content explicitly. A changed/corrupt original returns 409 without serving bytes.
The existing original byte limit is unchanged; no extra file archive is created.
