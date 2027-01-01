# Disposable ingestion pilot and recovery

The installed baseline does not change when a milestone merges. This task
authorizes disposable acceptance; a live deployment remains separately authorized.
Keep default extraction unchanged until a separately reviewed default-change
candidate satisfies all release, consumer and deployment gates.

## Before a disposable pilot

1. Pin the exact accepted source, independently released Core tag/commit, consumer
   lock and all immutable module/app/database image digests. Verify the actual
   installed image's Core Git identity; a producer wheel alone is insufficient.
2. Use a disposable C0 module with the supported C0-only backup/update workflow.
   Preserve a real accepted installed predecessor. Record source/file counts,
   settings, schedules, clients and unrelated module inventory before upgrade.
3. Retain the pre-upgrade backup and its tested clean-restore evidence. Upgrade
   schema forward and verify readiness, old complete reads/search/citations and
   zero automatic extraction/backfill. Keep unrelated instances unchanged.
4. Explicitly enable the extraction worker setting only for the disposable pilot.
   Begin with two workers and bounded document/space/instance limits. Four workers
   require their actual native memory/swap/pids and parser-lifetime evidence.
   The CPU-quota waiver remains unchanged; do not add `--cpus` or host delegation.
5. Stage explicitly selected synthetic originals through the trusted native
   producer handoff. New public browser/OAuth enqueue remains gated on a separate
   reviewed durable-authority binding. Existing collectors/public imports retain
   their original path and approvals; enabling a worker never promotes a grant.

### Large PDFs in the optional page queue

A PDF can contain up to 2,000 pages and occupy up to 100 MiB. The ordinary
upload worker extracts a long PDF in one bounded pass. The optional page queue
verifies the original's size and SHA-256 during processing and records each page
separately so interrupted work can resume. With the default two workers, one
activation processes up to 40 pages. A 2,000-page document needs at least 50
activations. The NS8 timer waits a minute after each completed activation.
Processing time, retries and other queued documents add to those waits. Check
the completed page count for progress and the ready document for publication.

## Observe and recover

Use selected-space reader progress and Background Work. Inspect safe unit errors,
attempts, next UTC retry, parser revision, wait/run time, cache counters and queue
depth. Compare complete text, offsets and citations, not merely a successful job.
No incomplete first import may become searchable evidence. A pending/failed
replacement retains the previous complete current generation.

- Retry failed units while staging is live to preserve successful work. Keep the
  exact revision/idempotency key across an uncertain response and read saved state.
- Cancel fences leases and discards private results. Published content cannot be
  cancelled. After expiry/cancellation, a full restart processes the original again.
- Standard full restart uses the existing worker. Native OCR/page-queue imports
  require a fresh explicitly authorized producer handoff for that new generation.
- Explicit reindex requires a retained original and a new publication generation.
  Tell users old exact citations will become unavailable only after success. Do
  not reconstruct a missing original from chunks or reindex managed source-sync
  parents/parts independently.
- Leave corruption, lease/manifest mismatch, lost authority and exhausted bounds
  visible as safe errors. Do not increase limits, restore retired body caches or
  treat another protected space as Shared to make a pilot pass.

## Rollback

Pause any separate producer that admits new queued extraction work. Before
changing executable images, run the NS8 `configure-module` action with
`extraction.enabled=false`, retaining the current `host`, `lets_encrypt` and
other module settings. Wait for the action to complete and confirm
`get-configuration` reports `extraction.enabled=false`.

On the module host, set `module_id` to the C0 instance ID and check the
extraction units and ordinary scheduler separately.

```sh
runagent -m "$module_id" systemctl --user show -p Id -p ActiveState -p UnitFileState \
  czero-extraction.service czero-extraction.timer
api-cli run "module/$module_id/get-scheduler-status"
```

Wait for `czero-extraction.service` to be inactive. The extraction timer can
still be enabled and active. On each wake the service's execution condition
skips worker startup while extraction is disabled. On a normally running
module, confirm the ordinary scheduler reports `timer_active` as `true` and
`worker_failed` as `false` after configuration. The native backup workflow
temporarily stops both extraction units before copying data and restores the
timer's prior activity during cleanup.

Preserve current complete generations, the original store and private failure
evidence. Readiness alone does not prove content, OAuth or schedule safety.

Changing executable configuration is not a database downgrade. An older Core may
reject a newer schema; never bypass that check or run Alembic downgrade. Either
retain a compatible accepted executable while repairing forward, or restore the
complete tested pre-upgrade C0 backup into a disposable/new supported instance and
verify images, database, files, settings, clients and schedules together. Database
restoration may lose post-backup changes and needs explicit operational approval
for a live instance. Destructive recovery stays disposable for this task.

Retain exact source/run/image identities and all failed evidence. After a successful
pilot, record a separate checked closeout. Do not infer production rollout or a
stable module release from a benchmark, merge, producer publication or smoke test.
