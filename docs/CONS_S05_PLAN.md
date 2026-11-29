# S05 — Verified procedural memory implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal.** Complete R12 by proving that an authorized session can find and
reuse a verified procedure, then record a real outcome against the exact
revision and original evidence.

**Starting evidence.** Use the [audit's M27 record](../CONSOLIDATION_AUDIT.md#m27--verified-procedural-memory),
[accepted AM6](history/PLAN.md#am6--accepted-guidance-and-independent-workflows-19-october-2026)
and `tests/fixtures/agent_memory/investigation.json`. Reuse selected-space
typed records, exact applicability and verification annotations, structured
retrieval and bundle replay. The Support Bot's historical learning and
revision-safe Wiki read/write are existing consumer entry points.

## Dependencies and authority

Jointly approve the [S04 outcome/evidence contract](CONS_S04_PLAN.md#shared-outcome-and-evidence-contract)
before implementing either S04 or S05 consumer. The contract approval step
may run with other planning work. After approval, the procedure fixture can
run in a separate disposable space and worktree while S04 builds its generic
registry. The two-session pilot needs S04 R7b and controlled consumer access.
S08 may prepare its impact fixture against the agreed procedure reference.
Acceptance of live procedure links follows R12.

Support Bot, Pointer and Windmill Gate owners name the pilot fixtures and
approve the read/write roles, data and retention boundaries. Use read-only
credentials for retrieval and a separately approved writer/reviewer for
outcomes or verification. Get human confirmation of the observed operations
and their outcomes. Consumer owners approve any real action, execution
environment and command policy. The C0 workflow consumes sanitized receipts
for those actions.

## Proposed implementation and incremental checks

### S05.1 — Prove a reusable procedure in C0

- [ ] Start with the existing procedure and failed-attempt fixtures. Propose a
  bounded `consolidation_procedure_v1` record in the joint contract/fixture PR.
  Require a stable unique procedure key, title, prerequisites, environment,
  literal product/version and optional immutable commit, sanitized observed
  action references, limitations and bounded operator-readable guidance.
  Retain previous observations, reference identities and hashes. Generic
  Objects expose only the current body. If a pilot needs an old body, review
  a separate immutable procedure record before claiming historical readback. Store real raw commands,
  logs and personal ticket context with their authorized consumer.
- [ ] Register the type only in an approved disposable instance. Use
  `knowledge_bundle_apply` to create the procedure and attach exact-revision
  applicability and verification annotations when the independent witness is
  available. Resolve original chunk citations with `citations_get`. Verify the
  target's identity, revision, applicable version tags and current source
  generation. Seed one compatible procedure and one similarly worded
  incompatible or failed observation.
- [ ] From an independent signed Reader, use `knowledge_search_structured`
  with `data.space_id`, object category and exact applicability filters.
  Read the selected object through `objects_get` and its current annotation.
  Credit verification only for the current revision and an approved independent
  reviewer from the protected manifest. Check an ordinary Editor self-attestation
  remains reported. Demonstrate a
  useful result with optional model providers disabled.
- [ ] Run the scoped PostgreSQL checks with
  `.venv/bin/python -m pytest -q tests/integration/test_wiki_memory_http.py tests/integration/test_annotations_http.py tests/integration/test_bundle_http.py`.
  Confirm both SDK modes, wrong-space and revoked-scope denial, missing
  verification as unknown and an authorized superseded citation as 410.

### S05.2 — Record outcomes from independent sessions

- [ ] Choose a low-risk known workflow for Support Bot and establish the
  Pointer and Windmill Gate read-only paths against approved fixtures.
  Record the consumer/source identity and verify live tool discovery. Use
  Support's existing retrieval and receipt path first. Keep command filtering
  and execution authorization in Pointer/Windmill Gate. Make a narrowly scoped
  consumer adapter only where an existing path cannot consume the approved
  typed record or return its receipt.
- [ ] Session A retrieves applicable original evidence, observes the approved
  task, and records the outcome against the exact procedure revision. Save
  the shared outcome reference, with operator attribution in the existing
  verification annotation where earned. Prove readback independently through
  REST or the selected space's Tables view.
- [ ] Session B starts with fresh context and its own credential. It retrieves
  the same applicable procedure, sees the earlier documented failed action
  and avoids repeating it. It performs or observes the authorized task and
  records a distinct attempt with its own outcome. Use the same approved
  procedure/revision and keep actual results separate from reported guidance.
  Demonstrate retrieval and receipt mapping for each named pilot consumer;
  record an explicit access blocker for any consumer left unverified.
- [ ] Repeat one unchanged request after a simulated lost response. Check
  the unique receipt and its annotation through an independent reader. Change
  the source generation or procedure revision and prove the prior observation
  remains historical, its evidence cannot certify the current procedure and
  publishing a new verified observation needs a new review. Confirm the
  old receipt remains readable while the prior body is unavailable from the
  updated object.

## Acceptance, stop conditions and PRs

Accept when two independently authorized real sessions reuse an applicable
verified procedure and record distinct observed outcomes with exact bindings.
Require positive original readback, denied wrong-space and revoked probes,
expired/superseded evidence handling, replay without duplication and a recorded
example of avoiding prior failed work. Measure an actual retained outcome,
separately from the synthetic regression. Record cases as unknown, reported,
verified or stale according to evidence.

Stop on absent consent, unsupported consumer access, cross-space metadata
leakage, silent supersession rebind, ambiguous write or unexpected command
execution. Preserve conflicting observations. Evaluate episodic retention
only after a consumer demonstrates a concrete gap in the pilot.

Keep the shared contract and fixture in the S04/S05 contract PR. Open a C0
procedure example or transport regression PR if needed, then a focused PR
per affected Support Bot, Pointer or Windmill Gate repository. Document the
supported read and receipt flow in C0 developer guidance and each affected
consumer guide. Record the sanitized pilot in [PLAN](../PLAN.md), applying exact
source and [CI policy](ci-policy.md) per repository.
