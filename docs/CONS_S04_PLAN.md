# S04 — KnowledgeOps registry and baseline implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal.** Complete R6, R7 and R7b with a frozen real-domain cohort, a protected
case-level baseline and an authorized comparison that S05 and S08 can consume.

**Starting evidence.** Use the [audit's M24 record](../CONSOLIDATION_AUDIT.md#m24--knowledgeops-registry-and-baseline),
the [agentic retrieval protocol](agentic-retrieval.md) and
[generic Tables](structured-tables.md). The accepted runner, historical
kbnethesis comparison and bilingual Support fixture serve as tooling and smoke
inputs. A real-domain cohort and independently graded comparison are the deliverables.

## Dependencies and authority

Start cohort selection alongside S01, S03, S06 threat modeling and S07. S04 and
[S05](CONS_S05_PLAN.md) agree on the contract below before implementation of
either consumer. Once agreed, the registry and S05 fixture can proceed in
separate worktrees. S08 measurement consumes the completed R7b baseline.
Any change to the installed environment follows S01 and the applicable release
and deployment gates.

Support and SAT owners select the cases, corpus, destination and deliberately
bounded archive access. Use the authorized kbnethesis and SAT connectors for
domain context. The evaluation owner appoints an independent adjudicator, sets
budgets and metric gates, and approves any external model or grading payload
and destination. Without that approval, keep evidence with its owners and use
local human adjudication or mark the affected run BLOCKED. Use disposable
space/database credentials for development and separately scoped credentials
for the approved baseline.

## Shared outcome and evidence contract

**Proposal for the joint S04/S05 review.** Record approval and the exact
contract revision in the first planning or fixture PR before either consumer
writes code or registers its types. Review a synthetic evaluation attempt and
a synthetic procedure reuse side by side. Approve the intended shared reader
set as well as the payload. A later contract revision requires both owners to
review it and consumers to pin the new version.

| Contract element | Proposed version 1 semantics |
| --- | --- |
| Scope and reference | Use an explicit selected `space_id` for every lookup or write. A receipt reference is `(space_id, object_id, revision)` using the typed record identity and revision returned by C0. Read the current record with `objects_get` and compare the revision. A mismatch is stale. A reference carries no authority. Evaluation and procedure receipts may live in separate protected spaces. They interoperate through the same contract, with access independently granted where a reader needs both. |
| Receipt identity | Proposed typed record `consolidation_outcome_v1` with one unique scalar `attempt_key` (opaque owner-supplied UUID, ≤128 characters). Set `kind` to `evaluation` or `procedure_reuse`. Bind one attempt to a same-space `subject_id` and positive `subject_revision` (evaluation case or procedure object) and a UTC `observed_at`. Each real attempt gets its own key. |
| Result and witness | `completion` is `completed`, `infrastructure_error` or `interrupted`. `result` is `pass`, `fail`, `inconclusive` or `not_evaluated`. Interrupted/infra attempts use `not_evaluated` and a bounded reason code. Separate scored failure from missing measurement. Consumers map their narrow result and reason codes to these fields. A pass or fail describes the attempt. The consumer credits an exact-revision `verification` annotation only when its returned actor is an approved reviewer in the protected manifest and differs from the submitter. The pilot enforces this attribution rule when reading. Core authorizes ordinary Editor annotations. Default is unknown, with reported observations distinct from verified ones. |
| Evidence | Use existing exact original chunk citations and `verification` annotation `source_references` (`{kind: chunk, id}`) for the same-space evidence the reviewer actually used. Resolve with `citations_get` and compare chunk, document, version and returned content hash to the frozen observed binding. Store only needed identities/hashes in the protected receipt or its approved manifest. An authorized 410, archive, changed target or missing passage makes current verification unavailable. Keep the past attempt and mark its evidence stale. A denied read must not reveal a binding or fall back to Shared. |
| Mutation and readback | Use immutable-by-convention attempt records and `knowledge_bundle_apply` with an explicit space and caller-scoped idempotency key for repeatable writes. A reviewer binds an annotation to the exact receipt revision using its observed annotation revision (zero for creation). On an uncertain unchanged write, reconcile by unique attempt key, compare the binding and retry the same intent only. An altered attempt uses a new key. Independently read the receipt and current evidence after commit. |
| Payload boundary | Keep raw cases, titles that identify tickets, labels/quotes, answers, prompts, logs, commands, personal details and secrets out of registry payloads. Use private owner-held manifests with opaque case keys and hashes. Core enforces its existing type, space, role and scope boundaries. Pilot writers check contract-specific subject links and their current revisions. Demonstrate those checks on the normal path before counting an outcome. |

The joint review fixes required fields, size limits, reason codes, validation
ownership and attribution rules. Use bounded existing JSON-schema features.
Approve an instance-level type registration only after reviewing the schema
and its visibility. Store case and procedure data in the explicitly approved
spaces.

## Execution and incremental checks

### S04.1 — Freeze the cohort and common contract (R6)

- [ ] Agree the [contract above](#shared-outcome-and-evidence-contract) with S05
  and the data owners. Record the two redacted examples, retry behavior,
  allowed reader/writer roles, evidence expiry behavior and owner sign-off.
- [ ] Select at least 20 real authorized Support/SAT cases across both domains,
  with answerable, missing-evidence and ambiguity controls. Freeze distinct
  development and held-out partitions before tuning. Record eligibility,
  exclusions and case/corpus/label hashes in the private run manifest.
  Allocate prospective, disjoint S08 validation and sealed cases for each
  study before measurement. Treat an opened validation or sealed case as
  spent even when the attempt fails. Release baseline methods and authorized
  comparison fingerprints to S08 while keeping sealed cases and judgments
  outside model and tuning workspaces.
- [ ] Freeze source generation and chunk hashes, intended release and connector
  identity, effective retrieval settings, model/runner, budget, arm assignment,
  and grading rubric before model calls. Use the existing
  `scripts/evaluate-agentic-retrieval.py freeze-labels` and `validate` flows
  where the existing corpus format fits. Run a deterministic dry/validation
  pass on synthetic references first. Reject overlap, drift, absent permissions
  or unresolvable original evidence.

### S04.2 — Build the smallest registry and comparison (R7)

- [ ] In C0, map a dataset to one frozen manifest hash and represent case and run
  with approved types (e.g. `consolidation_eval_case_v1` and
  `consolidation_eval_run_v1`). A case carries opaque case key, dataset identity,
  partition and label/eligibility fingerprint. A run carries its ID plus release,
  corpus, config, model/rubric and runner fingerprints. Evaluation receipt fields
  add the run ID, arm, bounded judgments and nullable latency/usage/cost.
  Use the protected attempt manifest to bind the submitting actor and approved reviewer attribution. Label unavailable counters and preserve all attempts in denominators.
- [ ] Register and exercise the schemas through `object_types_create`,
  `objects_list/get`, `knowledge_bundle_apply` and exact annotations. Extend
  the existing external runner's report/import boundary only if a thin adapter
  is needed. Use generic Tables for the initial browser readback. Generate an
  authorized quality comparison from per-case receipts, including citation,
  evidence/answer coverage, retrieval, stale evidence, contradictions,
  verification, incomplete ingestion and latency/cost. Show missing measures
  as unknown and compare only compatible cohorts, arms and metric definitions.
- [ ] First run one synthetic case with an allowed result, a scored failure and
  an interrupted attempt. Run the real PostgreSQL controls using
  `.venv/bin/python -m pytest -q tests/integration/test_objects_http.py tests/integration/test_bundle_http.py tests/integration/test_annotations_http.py`
  and the relevant focused runner tests. Demonstrate replay without duplicate
  attempts, incompatible-run rejection, exact revision readback, wrong-space
  and revoked-scope denial, an uncredited ordinary Editor self-verification
  through REST and MCP, and a superseded citation. Open the selected-space
  case and outcome in the normal browser Tables journey. Check readback and
  clearing on space switch and access loss.

### S04.3 — Measure and adjudicate the baseline (R7b)

- [ ] Use the existing harness that matches the frozen cohort and endpoint.
  First run a development smoke with real scoped MCP and the exact release
  and config pins. Confirm text-only/provider-free controls as applicable.
  Use the [benchmark guide](web-vs-kb.md) for an authorized web/kbnethesis
  comparison and retain the historical archive as a separate baseline.
- [ ] Run the agreed baseline once across the frozen evaluation partitions,
  preserving infra failures and incomplete ledgers. Have the independent
  reviewer verify observed, current citations and grade grounding, evidence
  completeness, correctness, clarification/abstention and applicability
  before revealing arms. Record adjudication and no-data metrics explicitly.
- [ ] Compare REST/current MCP and browser readback for a case in each domain,
  and independently reconcile every receipt against the sealed private ledger.
  Publish a sanitized result, exact run identity and metric denominators.
  Release the comparable baseline contract and authorized manifest reference
  to S08 and the reviewed outcome reference to S05. A baseline original arm
  can be reused only if predeclared as part of the same blinded study with
  the exact matching inputs, settings and attempt ledger. Otherwise use the
  disjoint study allocation.

## Acceptance, stop conditions and PRs

Accept R6 with the approved contract and frozen cohort. Accept R7 when
authorized REST/MCP and Tables show the same case-level comparison,
replays reconcile exactly once and denied callers cannot obtain a record or
binding. Accept R7b with compatible run pins, all attempts accounted for,
independent adjudication and a reproducible quality view. Expand toward 100
only after the method stabilizes. Stop on data transfer without approval,
cohort/label leakage or overlap, configuration drift, unexplained duplicate
writes or isolation failures. A measured quality failure is a result.

Use a C0 contract/fixture PR first, then a narrow registry/adapter PR if needed,
then a sanitized baseline evidence and guide PR. Keep any Support/SAT selection
scripts or case manifests in their authorized owner workspace. Update
`docs/agentic-retrieval.md` or `docs/tool-evaluations.md` for the accepted run
path, and [PLAN](../PLAN.md) for status. Apply [CI policy](ci-policy.md) to
each exact diff. Add dedicated storage or UI only after a demonstrated gap in
the typed record, permissions or readback contract.
