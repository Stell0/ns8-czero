# S01 — Runtime stabilization and issue acceptance implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal** — Close R1 and R2 with issue-specific evidence and an operator disposition
of the hosted runtime, backup and access gaps. This plan is acceptance-first.

**Starting evidence** — [M22 audit](../CONSOLIDATION_AUDIT.md#m22--runtime-stabilization)
and [installed inventory](../CONSOLIDATION_AUDIT.md#current-read-only-inventory).
Reuse the collection, document and transport fixes from #173 and Core 0.55.0,
the OAuth recovery from #177/#179, and the recorded Debian/Rocky, rollout and
protected SAT read evidence. The archived 28 November rollout and the 29 November
inventory have different coverage.

## Dependencies and access

- R1 and the read-only portion of R2 can run independently on pinned surfaces.
  The three R1 issue cases can use separate disposable spaces and databases.
- R2 supplies the runtime/backup handoff for [S02](CONS_S02_PLAN.md) and gates
  [S03](CONS_S03_PLAN.md) if its target installation changes. S07 can reuse the
  collection diagnostics and fixture conventions without waiting for a Support outage drill.
- NS8 and Support owners identify the current instances, hosted app, roster owner,
  accepted backup target and approved lab. They authorize restricted log access,
  selected-space writes and test credentials. Restart, outage injection, backup
  repair, restore and any deployment each require approved scope and a window.
  Issue maintainers own disposition after the evidence is attached.

## R1 — Issue-specific checks

C0 entry points are the website, the documented Source REST API and both MCP
transports. Use [automatic sources](automatic-sources.md) and
[operator diagnostics](administration.md#inspect-incomplete-source-work).
First capture the current issue text and the pinned candidate's source, Core
lock, schema and image digests. Record existing accepted run IDs with each issue.

- [ ] **#166 multipart membership.** On disposable PostgreSQL, reuse
  `test_snapshot_fail_closed_without_partial_body`,
  `test_snapshot_repair_proves_membership_keeps_versions_and_fences_writes`,
  and `test_source_sync_repairs_damaged_membership_on_a_new_scan` in
  `tests/integration/test_full_documents.py`. Compare the complete snapshot with
  incomplete membership, then recover through the supported publisher path.
  Require inventory to withhold Ready for incomplete membership. Verify bounded
  extraction and network-coverage diagnostics, and no body on the incomplete
  document read. Verify logical identity, surviving part revisions and the
  exact citation after repair.
  On the authorized installation, read the equivalent fixture and diagnostics
  using the official operation. Keep storage damage injection in a disposable copy.
- [ ] **#167 selected PDFs.** Reuse the PDF continuation, failure and listing
  cases in `tests/integration/test_automatic_sources.py`. Serve a reachable
  authorized HTTPS fixture listing with one selected PDF, a duplicate link and an
  out-of-selection link. As Editor, select a separate attachment prefix outside
  the HTML root and verify bounded preview. Observe one collected original for
  the duplicate pair, zero out-of-selection reads, and matching original bytes
  and exact citation after extraction. Induce an incomplete fetch or replacement
  on the fixture only. Verify unresolved-attachment diagnostics, partial coverage,
  and retention of the last complete original. Verify a definition without
  the PDF option retains its HTML-only behavior on the installed candidate.
- [ ] **#168 transport parity.** Reuse
  `test_reader_rest_and_mcp_use_the_same_explicit_space_for_source_reads` and
  `test_source_diagnostics_do_not_replace_role_or_space_denials` in
  `tests/integration/test_automatic_sources_http.py`. Use signed REST and real
  current and legacy MCP clients with the same allowed space. Check a known
  document, missing document and wrong-space caller. Require REST 404 with
  `source_not_found` and matched MCP `c0/error` metadata for the authorized
  miss. Require existing denial to take priority for the wrong-space caller.
  Repeat signed read/parity checks on the authorized installation.
- [ ] Run the three existing integration files on a pinned baseline using
  [local verification](development.md#local-verification), real disposable
  PostgreSQL and the built website. Retain failed outputs privately. If a case
  exposes a gap, add a focused regression to the owning suite, confirm failure
  on the unchanged baseline, apply the smallest fix in Core or its App mapping,
  then rerun the same entry point and required CI. Passing baseline tests advance
  directly to fixture and installed acceptance.

## R2 — Hosted runtime, recoverability and privacy

- [ ] Read NS8 inventory and runtime OCI labels and compare module, App and
  PostgreSQL digests with the matching full proof. Record schema, supported health
  and occupied hosted routes. Cross-check the ready Support process, image/source
  revision and roster reconciliation state against Support's approved release
  and runbook. Ask the runtime owner to disposition each previously recorded but
  absent instance as located, retired or unverified with an owner.
- [ ] Reconcile the off-node upload exception with the backup owner. Verify a
  readable matched snapshot and separately record the off-node copy status.
  Rehearse restore from the approved matching pair on a disposable target with
  writers disabled. Record backup integrity and recovery disposition. Use
  [backup/restore guidance](administration.md#update-backup-and-restore).
- [ ] In the authorized lab, pin a disposable OAuth grant and verify a protected
  read before and after a recoverable outage and real token expiry. Revoke the
  test grant and verify a subsequent protected read is denied while a separate
  valid grant still works. Use the existing
  `test_background_renewal_recovers_from_outage_but_replay_revokes` in
  `tests/integration/test_persistent_oauth_http.py` as the development baseline.
  Inspect the restricted App, Support connector and proxy log surfaces across the
  same window. Require expected event controls in each participating surface and
  zero credential candidates. Record missing controls as unverified. Keep tokens,
  callback URLs and raw log lines in restricted custody.
- [ ] Capture the matching installed identities, roster/readiness, proven
  backup and recovery facts, and known gaps in one sanitized handoff. Preserve
  the existing SAT exact-citation witness as a separate read result.

## Acceptance, stop conditions and PR boundaries

R1 completes per issue when the operator can link the exact tests and installed
witness and the maintainer accepts that issue's expected behavior. R2 completes
with the pin-matched hosted/runtime receipt and scoped recovery, renewal,
revocation and positive-control privacy evidence. Mark a blocked backup or
unavailable historical target explicitly. Stop the affected closeout on an image
mismatch, credential candidate, lost backup, missing approval, or material
regression. Escalate an observed gap to the owning repo while independent checks
continue.

Ship issue receipts and the PLAN status as a C0 documentation change. Update
C0 source/operator guidance or Support's private roster/recovery runbook only
for changed steps. Keep reproducible code fixes in separate narrow PRs by repo
and behavior, with exact-source [CI and native acceptance](ci-policy.md).
Do not edit the historical audit or combine a correction with a rollout.
