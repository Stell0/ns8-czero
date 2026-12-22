---
name: c0-maintain-knowledge
description: Save selected evidence or create and update knowledge in the C0 instance associated with this plugin when the user requests a change. Use for sourced Wiki maintenance and selected text ingestion, not read-only research or permission administration.
---

Read [the instance binding](../../references/instance.md), then discover current tools and authorized spaces. Confirm the intended space, resource and change when unclear. Preserve an explicit space selection on every operation; denial never permits falling back to Shared or another app.

Read existing content and original evidence before editing. Make only the requested changes. Authorized edits publish immediately; do not imply that a separate review or publication stage exists. Keep credentials, unrelated personal data and unselected conversation material out of saved knowledge.

- For selected text or Markdown, follow [evidence ingestion](../../references/maintenance.md#selected-text-evidence).
- For page changes and conflicts, follow [revision-safe updates](../../references/maintenance.md#revision-safe-updates).
- For related changes, annotations or supersession, follow [consolidation](../../references/maintenance.md#consolidation).

Tool schemas and current server capabilities govern the request. Not every mutation accepts an idempotency key. Do not repeat an uncertain ordinary create automatically; inspect stored results first. An unchanged replay-protected request keeps its key; a changed request gets a new one.

For direct edits, keep the exact returned space_id through wiki_pages_list,
wiki_pages_resolve and wiki_pages_get. Use wiki_pages_upsert with a stable slug,
the current expected_revision for an update or no revision for create-only.
Preserve existing metadata, authored material and original source citations.
Read back content.id, content.number and content.content_hash. On a conflict,
reload before proposing a new edit. Never use this direct path to bypass review
of an automatic proposal.

Read back saved current content, revision counters and evidence links. Superseded automatic bodies are removed; keep authored quotations and report expired evidence as stale/unavailable. An expired exact citation or superseded replay returns `content_superseded` (410), requiring current readback and reconciliation. Report exactly what changed, the selected space, saved identities/revisions and any incomplete work. Queued extraction is not successful ingestion of usable evidence. Permission denial needs an authorized grant; insufficient OAuth scope needs fresh explicit consent if the user's role and approved client permit it.

For requested source-to-Wiki compilation, use [the compiler protocol](../../references/compiler.md)
when the actual compiler tools are available. It adds policy/fencing and atomic
source dependencies; ordinary requested edits retain their existing behavior.
Missing compiler capability never authorizes bypass through ordinary bundle writes.

For requested bootstrap or daily/weekly compilation on a server with discovery
and assessment tools, use the compiler's maintenance protocol. Source assessments
are durable work units, not Wiki pages. Retain fixed findings and canonical child
proposal IDs; only fresh originals and actual verified children establish compiled
progress. Configured projects share the existing host task and narrower scope.

Operator-enabled after-answer retrieval feedback uses
[the bounded proposal path](../../references/compiler.md#retrieval-feedback),
not ordinary Wiki edits. Process those durable tasks through the common compiler
under current policy and budgets; a queued observation is not compiled knowledge.

For explicitly requested recurring maintenance or external setup, read [scheduling and recovery](../../references/scheduling.md). Package generation installs no host task.

When advertised, `cross_space_ref_create` records only an outgoing navigation
identity: source Editor, target Reader and both Read/Write scopes are required.
Supply explicit source/target spaces and an unchanged-request idempotency key.
Objects require their registered type; multipart document parents use their
managed object identity, not a source/version/chunk ID. Acknowledgement records
the original operation; independently list current state. Replaying creation
after deletion never recreates a link. `cross_space_ref_delete` requires source
Write only and returns empty success even for missing or foreign-source UUIDs.
Linking never copies content or supplies evidence. Require a separate explicitly
authorized publication task and destination before copying target information.
One Write API key currently requires Editor in every selected space; asymmetric
source Editor/target Reader roles need appropriate OAuth consent. Never combine
two credentials or broaden permissions to work around that limitation.
