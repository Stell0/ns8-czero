# S08 — Retrieval efficiency, freshness and compiler evaluation implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal** — Measure compact retrieval and compilation separately, then verify an
authorized browser journey for stale evidence and exact-plan review. Covers
R10, R10b and R11 in the [consolidation audit](../CONSOLIDATION_AUDIT.md#m26--retrieval-evidence-freshness-and-compilation).

**Approach** — Reuse current retrieval operations, study protocols, compiler
fences and project reads. Keep studies out of runtime packages. Keep compilation
disabled outside the authorized queue-only evaluation fixture.

## Starting evidence and dependencies

- Reuse [compact cited search #175](https://github.com/Stell0/ns8-czero/pull/175),
  [retrieval evidence](retrieval-evidence.md) and
  [benchmark runner #176](https://github.com/Stell0/ns8-czero/pull/176).
  Compact search preserved evidence on its installed witness. Equivalent
  quality, latency and token savings remain to be measured.
- Reuse [compiler M0–M5 operations](knowledge-compilation/OPERATIONS.md),
  current-generation dependencies/bindings, exact-plan review and independent
  verification. Preserve the [failed M6 quality study](knowledge-compilation/RESULTS.md)
  as evidence of unmet gates.
- [S04](CONS_S04_PLAN.md) supplies prospective frozen cases, the comparable
  R7b baseline method/configuration and outcome receipts. R10 and R10b can run
  independently after R7b, with disjoint prospective validation/sealed cases,
  separate disposable databases and review outputs. Use fresh cases after
  exposure. Reuse a saved original arm only when S04 preregistered it for the
  same blinded study and all matching pins hold. R11 API and UI
  checks can proceed after R7 while the studies run. Add procedure links only
  after [S05 R12](CONS_S05_PLAN.md) proves the record/reference contract.
  Fixtures and design can use the agreed shape while the pilot runs.
- Require an exact candidate-enabled connector and a Read principal for
  R10. Data owners approve selected cases, any copy of private originals into a
  disposable fixture and any external submission. Independent graders review
  through the approved destination or locally. R11 uses a separately approved
  Editor and narrowly scoped disposable queue-only fixture for review checks.
  Keep authorization references, source bodies, labels and traces private.

## R10 — Measure compact versus current retrieval

- [ ] Pin the S04-approved study allocation and source identities, source/config digest,
  connector version/catalog, model settings, caps, principal, tool scopes,
  transport, workload and grading protocol. Keep standard and compact arms
  on the same installation and explicitly selected eligible spaces. Hold
  ranking, routing and stopping constant for the compact-only measurement.
- [ ] Use `scripts/web-vs-kb.py` preflight and the compact-only development
  control per [Web versus KB](web-vs-kb.md) to verify actual compact and
  current operations, original bytes, citation offsets and denial controls.
  Use this public-web path only for permitted public inputs. Its sealed
  four-change report is separate evidence.
- [ ] For compact-only acceptance, use the existing isolated authenticated MCP
  driver with web tools disabled for the private S04 cohort. If needed, add a
  bounded standard-versus-compact arm selector and report adapter at that
  driver's existing study boundary. Validate exact source projection and
  required counters on development cases first. Keep the attempt ledger and
  evidence audit. Freeze quality, latency and token gates before opening the
  held-out partitions.
- [ ] Run matched held-out attempts once under the frozen protocol. Include
  timeouts, errors and uncertain attempts. Re-read source/configuration
  fingerprints. Blind reviewers to arm and require evidence readback before
  recording exact-citation fidelity, support and clarification. Export only
  sanitized aggregates and S04 receipts.
- [ ] Accept a default-change proposal only if the selected study's predeclared
  quality and efficiency thresholds pass. The existing sealed public harness
  reports a quality interval lower bound greater than −5 percentage points,
  joint-success median latency ratio at most 0.85 and all-attempt
  tokens per supported answer ratio at most 0.80. Missing usage, missing
  matched cases, changed source, unauthorized reads or invalid credited
  citations stop acceptance. Preserve inconclusive and negative results.

## R10b — Test compilation quality without activating it

- [ ] Freeze the compiler comparison and test budget before collecting
  results, using the [controlled protocol](agentic-retrieval.md) and
  [M6 gates](knowledge-compilation/M6.md#study-and-stop-rules). Match
  original generations and body hashes between arms. Keep labels and prior
  exposed questions out of the source-only builder and candidate model.
- [ ] Use `scripts/evaluate-agentic-retrieval.py loop --publisher compiler`
  in the owned disposable database with the approved prepared corpus and
  configuration. Use the prepare/audit/resume flow. Check the exact source-only
  proposal, source support, uncertainty preservation and canonical hashes
  before publishing only to the approved disposable fixture. Retain and
  reconcile uncertain publication by fresh readback at the exact fence.
- [ ] Compare identical read-only study conditions with original-only and
  original-plus-compiled knowledge. Freeze the paired attempts, obtain
  blinded independent judgments and bind them using the existing `answer-audit`
  command. Record evidence and citation validity, product/version applicability,
  clarification, abstention, answer correctness, latency, calls, tokens and
  observed cost. Show unavailable costs and missing counters explicitly.
- [ ] Record each failed or inconclusive gate and stop advancement when
  thresholds fail, data changes, authority is lost or labels leak. The
  existing benchmark mode may finish with targets unmet. Passing the study
  is evidence for a separately authorized rollout decision. Keep any
  automatic enablement outside this plan.

## R11 — Show impact and verify exact-plan review

- [ ] Start with a scripted fixture through the operations in
  `app/src/czero_app/compilation.py`. Use `compilation_dependencies_list`
  by source or target, `compilation_target_bindings_get`,
  `compilation_status_get` and the project source status in
  `app/src/czero_app/projects.py`. Capture current revisions and dependency
  evidence before a synthetic source replacement. Verify current versus stale
  support and any affected Wiki, claim or project topic in the selected space.
  Treat bounded coverage as bounded.
- [ ] Wire the smallest read-only browser impact view into the existing
  Sources/Projects/Evidence navigation. Reuse scoped queries, current
  account/space guards and role-gated actions. Surface stale, changed,
  conflicted and pending verification states from existing operations.
  Prefer an explicit link to the [existing compiler review skill](../plugins/c0-knowledge/skills/c0-knowledge-compiler/SKILL.md).
  Extend the scoped review surface only if the fixture demonstrates a missing
  step, and keep validate/approved apply/independent verification distinct.
- [ ] Extend `tests/integration/test_compilation_plans.py` and
  `tests/integration/test_compilation_http.py` only for uncovered behavior.
  In browser checks exercise stale source after navigation, revocation, late
  responses after account/space switch, wrong revision/hash and concurrent
  authored edit. For an approved disposable queue-only plan, require matching
  source/target revisions and explicit exact-plan approval, followed by
  independent readback. Reject stale approval and preserve authored content.
- [ ] Accept only if same-space authorized readback agrees across browser/API,
  Reader review cannot write and denial reveals no other-space record. Stop
  if the existing contract cannot prove a revision, lease, binding or authority
  check. Route that minimal contract gap to independent review.

## Test and PR boundaries

Begin with `tests/unit/test_web_kb_benchmark.py`,
`tests/unit/test_compilation_benchmark_protocol.py` and
`tests/integration/test_retrieval_context_http.py` under [Local verification](development.md#local-verification).
If R11 changes the frontend, follow [website contracts](vue-website.md),
Nebula guidance and the frozen build/browser commands in [AGENTS.md](../AGENTS.md).
Run exact-source acceptance after any runtime change. Cite the frozen results
and limitations in the active [roadmap](../PLAN.md#roadmap). Keep R10 and R10b
reports or narrowly justified harness adjustments independently reviewable.
Use a separate C0 UI/API PR for R11, with operator guidance linked from
[Compiler operations](knowledge-compilation/OPERATIONS.md). Any
activation remains a separate approval and change.
