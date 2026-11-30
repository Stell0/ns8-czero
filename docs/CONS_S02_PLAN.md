# S02 — Testing release and Support integration implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal** — Complete R15a by choosing a verified numbered C0 testing candidate,
then complete R3 by accepting that exact release with a digest-pinned Support Bot
on an authorized lab.

**Starting evidence** — [Release identities](../CONSOLIDATION_AUDIT.md#source-publication-and-installation),
[M22 hosted observations](../CONSOLIDATION_AUDIT.md#m22--runtime-stabilization) and
the existing [Support integration plan](support-integration-plan.md).
Reuse the earlier `0.1.0-testing.1` prerelease evidence, current full canonical
image proof, hosting contract 1, existing C0 reader fixture, Support `check-c0`,
console OAuth, roster and host writer. The local simulated investigations and
the observed SAT protected read retain their original scope.

**Change since the audit.** [#182](https://github.com/Stell0/ns8-czero/pull/182)
merged as `58efd7976157fff6e7b53caf10e5f9a2d8b2f76d`. The
[0.1.0-testing.2 prerelease](https://github.com/Stell0/ns8-czero/releases/tag/0.1.0-testing.2)
already points to `6892d4361d5b3ad372f3f271e415aa5332e97509` and cites
[successful full source validation](https://github.com/Stell0/ns8-czero/actions/runs/46256256591).
The [tag image validation](https://github.com/Stell0/ns8-czero/actions/runs/46261327669)
subsequently passed. The automatic publisher also produced
[0.1.0-testing.10](https://github.com/Stell0/ns8-czero/releases/tag/0.1.0-testing.10)
from the [accepted hosted-app update source](https://github.com/Stell0/ns8-czero/actions/runs/46508168847).

## Dependencies and access

- R15a needs [S01 R1 and R2](CONS_S01_PLAN.md) for a current testing candidate.
  Start candidate and artifact inventory, disposable fixture rehearsal and Support
  test preparation while S01 runs. R3 lab acceptance needs the R15a decision and
  the R2 runtime/backup handoff. S06 is a separate future identity consumer.
- The release owner approves the exact numbered tag and source or documents
  approval to reuse an existing prerelease. Verify the supported publication
  path and its result at the selected exact source if another tag is needed. The lab owner approves the paired deployment, backup,
  restart and disposable restore. Repository and registry owners enable
  access to the private Support build and exact digest.
- Get scoped test users, C0 reader keys, a separate host-only writer and
  approved loopback enrollment for the test provisioner from their owners.
  Confirm synthetic ticket/inference routes and egress before attaching secrets.
  Keep production routes, member lists, credentials and fixture receipts private.

## R15a — Verify the numbered C0 candidate

- [ ] Resolve available testing tags to immutable commits. Compare each
  required behavior, released Core pin/schema, hosting contract and supported
  predecessor against R1/R2. Assess the newest verified numbered candidate
  that fits the required scope. Record the owner's approved reuse or a bounded
  reason for a new tag.
- [ ] For a new tag, freeze the exact merged C0 source and show the release
  owner its required native, scan, image and rollback evidence. Run
  `python scripts/verify-promotion.py --source <exact-source-sha> --full`
  per [CI policy](ci-policy.md#deployment-and-milestones). A completed #182
  workflow alone does not establish a successful publication. For an
  automatic tag, verify the exact reserved build attempt and publication job.
  Use the current manual process only if appropriate and separately approved.
- [ ] After authorized publication or for an approved existing tag, require
  successful full proof and versioned publication for its exact source.
  For a manual tag, require its tag validation and publication. For an
  automatic tag, use the full acceptance and publisher receipt of its
  reserved attempt. Compare the registry module, App and PostgreSQL digests
  with the accepted image receipt.
  Hand R3 the chosen tag, source, run identifiers, immutable digests and release
  scope. Stop on a missing proof, unsupported upgrade path, tag/digest mismatch
  or lack of publication approval.

## R3 — Accept the paired lab deployment

- [ ] **Prove the fixtures locally.** Build the C0 website per
  [local verification](development.md#local-verification) and run
  `.venv/bin/python -m pytest -q tests/integration/test_support_retrieval_fixture.py`
  against disposable PostgreSQL. In Support Bot, run the focused
  `tests/test_c0_check.py`, `tests/test_fixture_services.py`,
  `tests/test_console_identity.py`, `tests/test_learning_runtime.py` and
  `tests/test_service_supervisor.py` suites. Then run its full pytest suite and
  image acceptance using `SUPPORT_BOT_TEST_IMAGE` on the exact candidate.
  Reproduce a discrepancy through the existing wrapper before editing it.
  Accept the pair only after the affected tests and full gates pass.
- [ ] **Pin and stage.** Record Support commit, private build/run and image
  digest. Follow the existing contract-1 deployment and preservation checks in
  the [Support plan](support-integration-plan.md#execution-order). Verify
  TLS, the dedicated test group and both hosted routes, and compare C0 and
  Support installed digests with the release records. Record supported backup
  proof before change. Use the supported [hosted app pin](custom-applications.md#updates-and-recovery)
  to keep the selected Support digest out of nightly replacement. Confirm the
  pin and running digest before the journeys. Start paused and enable only
  approved fixture paths.
- [ ] **Exercise four real hosted journeys with synthetic inputs.** Seed the
  existing fixture records in two private spaces. Run both English and Italian
  positive and missing-evidence cases over the real Support SDK. The positives
  must return the exact Documentation citation and expected Intelligence Wiki
  revision. The negatives must report insufficient evidence and save no invented
  references. Open each saved positive reference as an authorized console member
  and compare its revision and content hash. Label each run **Simulated
  investigation**. Retain the SAT read as a separate witness.
- [ ] **Verify scoped access and learning.** Use distinct reader credentials
  and a host-only Intelligence writer. Verify wrong-space denial, token
  revocation and a scoped replacement that preserves the other reader. Inspect
  real MCP historical learning and hosted REST post-mortem readback. Require
  exactly one write receipt after replay, and exercise revision conflict and
  unavailable dependency without a fallback write. Check member/non-member,
  stale roster and expired session through the console. Verify loopback
  enrollment, renewal, revocation and safe re-enrollment for the lab provisioner.
  After the authorized paired lab restart, recheck readiness, roster freshness
  and one protected console/source read with the same installed identities.
  Recheck the Support pin and running digest after the journeys and restart.
- [ ] **Rehearse recovery.** Restore verified cold data and matched predecessor
  digests on a disconnected disposable target. Keep writers stopped, restore
  provisioner ownership state, reconcile it with the roster and current grants,
  and reapply revocations after the snapshot. Verify the restored reader and
  denial for a retired test credential before any allowed writer is enabled.
  Keep an older Support image paired with the matching SQLite volume format.

## Acceptance, stop conditions and PR boundaries

The owner-held receipt identifies both exact sources, C0 tag validation and
all four installed image digests, plus both reader roles, four simulated
outcomes, console readback, write/rotation and recovery witnesses. Publish the
sanitized evidence status and approved artifact references. Record whether
the lab owner retained the pin or restored the nightly policy. A production route,
unexpected real side effect, privilege leak, unverified backup or failed
required journey stops the paired acceptance. Quarantine the fixture, preserve
evidence and use the approved recovery route.

Use a C0 evidence PR for the testing-candidate and paired acceptance record in
the [Support integration plan](support-integration-plan.md) and PLAN.
Keep Support-specific fixture, enrollment or recovery changes in focused
Support PRs with their private runbook. Code changes need their own tests and
release gates; a passing existing journey needs only evidence. R15 remains the
separate final claim-specific release decision.
