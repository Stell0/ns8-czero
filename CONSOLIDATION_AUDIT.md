# C0 consolidation audit

**Evidence cut: 29 November 2026.** Scope is M22–M28 in the [roadmap](PLAN.md#roadmap)
introduced by [PR #178](https://github.com/Stell0/ns8-czero/pull/178).
The audited upstream main was `6892d4361d5b3ad372f3f271e415aa5332e97509`.
Later milestones retain their scope and dependencies. The [remaining work](#remaining-work)
below is the execution list for this phase.

## How to read the results

- **NOT_IMPLEMENTED** means the named deliverable was absent in the inspected scope.
  **IMPLEMENTED** means identifiable code or a draft exists. **TESTED** requires an
  observed result with a stated environment. A failed test or study is marked as such.
- **RELEASED** means a published, immutable artifact. **CONSUMER_ADOPTED** means a
  specific consumer pins or uses it. **DEPLOYED** identifies an installation, with
  historical and current observations distinguished. **ACCEPTED** applies only to
  the stated scenario and gates.
- **BLOCKED** identifies a concrete dependency or approval. **NOT_APPLICABLE**
  applies where the named gate is outside that requirement. **Unverified** means
  the available evidence cannot establish the result. States apply to the
  individual scope in each row. For example, tested source and an installed image
  can coexist with unverified operator acceptance.

Compared the fresh upstream checkout, the frozen plan and its [October archive](docs/history/PLAN.md),
local branch and worktree status, PRs/issues and exact-head Actions results,
release tags and locks, and installed image labels and health. Reviewed retained
rollout, benchmark and development receipts locally. The primary checkout was
at `06896a2` with untracked local work. Local document grouping and retrieval
efficiency branches included in-progress work. The Support Bot checkout was
dirty on an older branch, so its upstream PRs and build records establish
published consumer evidence. Private receipts, corpus, routes and account
identifiers stay with their owners. This audit used read-only runtime checks.
It made no production changes or additional model runs.

## Source, publication and installation

| Scope | Evidence and result |
| --- | --- |
| Collection producer | [#173](https://github.com/Stell0/ns8-czero/pull/173) head `8ddf10f5a49d2b9dbdbffc7797a0dd04603dcefa`, merge `f43f71b2`, producer Core 0.54.0 with schema `0047_collection_diagnostics`. The app lock still used 0.53.0. [Full run 45877019961](https://github.com/Stell0/ns8-czero/actions/runs/45877019961) passed the required Debian upgrade, Rocky install and merge gate. PR records 133 focused Python cases, six package checks and nine browser guidance cases. The optional Rocky screenshot upload failed. |
| OAuth producer and release | [#177](https://github.com/Stell0/ns8-czero/pull/177) head `a85dac044bc4b38e0bb581111cda4a04a104124a`, merge `98384b76`, migration `0048_consent_flows`. [Full run 46144047419](https://github.com/Stell0/ns8-czero/actions/runs/46144047419) and the [independent publisher 46148628933](https://github.com/Stell0/ns8-czero/actions/runs/46148628933) passed. [Core 0.55.0](https://github.com/Stell0/ns8-czero/releases/tag/core-v0.55.0) includes the collection changes. The package checksum verification is preserved in [PLAN](PLAN.md#oauth-browser-and-connector-recovery). |
| Reference app | [#179](https://github.com/Stell0/ns8-czero/pull/179) head `ace6c91c2f51166487c215d4c20260ac6e0c7be0`, merge `666dbbff98669aecf4bb348b66cea51030d94a08`. App 0.70.0 pins the tag and commit in [app/pyproject.toml](app/pyproject.toml) and [app/uv.lock](app/uv.lock). [Full released-consumer run 46148996526](https://github.com/Stell0/ns8-czero/actions/runs/46148996526) passed. The PR records 114 disposable PostgreSQL OAuth/renewal cases. |
| Canonical accepted image set | [Main run 46153946906](https://github.com/Stell0/ns8-czero/actions/runs/46153946906) succeeded, including both native suites, image/artifact audit, merge gate and canonical publication. Immutable tag `ci-666dbbff98669aecf4bb348b66cea51030d94a08-46153946906-1`. |
| Numbered module prerelease | [0.1.0-testing.1](https://github.com/Stell0/ns8-czero/releases/tag/0.1.0-testing.1) is already published from `0a88801782d9eb17d8a5fa5d19a1d108c8cabafe`. [Tag run 44925742782](https://github.com/Stell0/ns8-czero/actions/runs/44925742782) passed. It is an earlier Support integration baseline. No stable NS8 release or public assistant directory listing was found. |
| Recent documentation and release workflow | [#181](https://github.com/Stell0/ns8-czero/pull/181) head `49f1a853`, merge `6892d436`, [documentation gate 46255746932](https://github.com/Stell0/ns8-czero/actions/runs/46255746932). It added an install command for an older verified candidate. [#182](https://github.com/Stell0/ns8-czero/pull/182) head `dccdd886` was open with [full run 46257332784](https://github.com/Stell0/ns8-czero/actions/runs/46257332784) in progress. The proposal covers publication after a qualifying runtime merge. Its first real automatic release and stable distribution remain unverified. |

### Current read-only inventory

The NS8 installed-module list and rootless Podman image metadata agreed on the
same image revision for the two visible modules. Both HTTPS health endpoints
reported App 0.70.0, Core 0.55.0, database OK and schema `0048_consent_flows`.
For each, the installed module image and the images backing the running app
and PostgreSQL matched this set:

| Image | Installed digest confirmed on both modules |
| --- | --- |
| `czero` | `sha256:fc81d23370244c50c675388d6cbc360714dbb43ec7c0643a3e5812a96019599a` |
| `czero-app` | `sha256:c33ca1f4b0ee307b083e16f72657c13d6e11e4182d6da8b1315f36b59630ef5b` |
| `czero-postgres` | `sha256:a997c28e1a56e26f1d661399792fece297d63b8a402b42ea1dbc422dc430df9c` |

The retained 28 November rollout receipts cover four modules, including a lab canary.
They record the same version/schema, retained content, healthy post-restart results
and preservation checks for hosted assets. The other two modules were absent from
the two authorized node inventories on 29 November and their prior HTTPS endpoints
did not return health. Their current disposition is unverified. The receipts retain
an interrupted host restart, repaired Support roster, and a fresh readable snapshot
where cluster archive upload failed. That snapshot establishes local recoverability
evidence, while current off-node backup and a live restore rehearsal are unverified.
The older 0.53.0 monitoring baseline remains in the [frozen plan](https://github.com/Stell0/ns8-czero/blob/06896a2eb47e5c1aba0ef1016992983ef460a99e/PLAN.md#installed-monitoring-baseline).

## M22 — Runtime stabilization

| Requirement | Evidence and scope | Gap |
| --- | --- | --- |
| [#166](https://github.com/Stell0/ns8-czero/issues/166), complete multipart membership, diagnostics and repair | **IMPLEMENTED · TESTED · RELEASED · CONSUMER_ADOPTED · DEPLOYED.** #173 covers damaged membership and repair, stable logical identity and exact citation preservation. See `tests/integration/test_automatic_sources.py` and `tests/integration/test_full_documents.py`. Installed smoke establishes diagnostics and metrics availability. | Issue remains open. Operator disposition and installed authorized read/recovery evidence for the specific scenario are unverified. |
| [#167](https://github.com/Stell0/ns8-czero/issues/167), selected public website PDFs | **IMPLEMENTED · TESTED · RELEASED · CONSUMER_ADOPTED · DEPLOYED.** Separate approved attachment paths, opt-in behavior, deduplication, partial coverage and prior-document preservation. #173 and the installed in-container synthetic fetcher smoke covered a PDF on a listing with failed HTML conversion. | Issue remains open. Authorized end-to-end collection from a real fixture website, retained original and exact citation need an acceptance receipt. |
| [#168](https://github.com/Stell0/ns8-czero/issues/168), fixed REST/MCP document errors | **IMPLEMENTED · TESTED · RELEASED · CONSUMER_ADOPTED · DEPLOYED.** `tests/integration/test_automatic_sources_http.py` checks signed REST/current and legacy MCP, including `source_not_found`/404 with authority checked first. Installed smoke verified signed-out denial and opaque request IDs on both transports. | Issue remains open. Bind exact accepted test evidence to the issue. Installed signed parity is unverified. |
| OAuth browser flows, renewal and replay | **IMPLEMENTED · TESTED · RELEASED · CONSUMER_ADOPTED · DEPLOYED.** #177/#179 proved flow ownership, exact callback binding, session-only consent from #174, competing callbacks, status-only completion and rotation/revocation. The real Support console with disposable Keycloak/PostgreSQL verified fresh consent and a protected MCP profile read after recoverable C0 outage. | Live renewal/revocation and credential-negative coverage are bounded by the observations below. |
| Backup, upgrade, restore and installed privacy checks | **ACCEPTED** for exact-source Debian upgrade and Rocky install/clean restore and for recorded rollout preservation/restart checks. Lab receipts record browser sign-in, protected denial and an existing console profile read after restart. C0 logs had positive callback, exchange and MCP controls with zero credential candidates. | The receipt had zero connector diagnostics/controls. Full installed connector and proxy privacy proof and off-node backup for the recorded failure are unverified. |
| Hosted Support and SAT | **TESTED · DEPLOYED** for the preceding hosted Support preservation and roster/console recovery. In this audit the authorized SAT connector independently returned a protected inventory and a complete current document with body and revision, followed by an exact citation whose document and version IDs matched the recorded part. The connected C0 and kbnethesis profiles and authorized space inventories responded. The Support app reported ready and running, and its OCI revision matched a build with passing private image and test workflows. The exact build identity is in the owner-held audit evidence. | The numbered release/Support private image pairing and all hosted simulated journeys in the [Support plan](docs/support-integration-plan.md) still need a joint acceptance record. A protected read proves access under that credential at that time. |

## M23 — BYOA and release readiness

Provider rows use historical [first-use evidence](https://github.com/Stell0/ns8-czero/blob/06896a2eb47e5c1aba0ef1016992983ef460a99e/PLAN.md#assistant-setup-and-first-use-experience)
and [real-client validation requirements](.agents/skills/c0-test-assistant-setup/SKILL.md).
The current connector checks in M22 establish signed read access only.

| Requirement | Evidence and scope | Gap |
| --- | --- | --- |
| Setup, chooser, consent, package and cold start | **IMPLEMENTED · TESTED · DEPLOYED** for the shipped chooser, approval versus consent, role-scoped access and instance-bound packages. Audited source plugin version is `1.11.0` in `plugins/c0-knowledge/plugin.json`. See [#151](https://github.com/Stell0/ns8-czero/pull/151), [BYOA](docs/byoa.md), [plugin setup](docs/plugin.md). | Current account-specific setup timing, clean journey through first authorized Edit, exact binding and package readback for each claimed route are unverified. |
| ChatGPT private and managed routes | **TESTED** historically for private archive/skill invocation and a cited Read. | Managed import/binding, authorized Write with independent readback, denial, renewal after expiry, exact disconnect and a due scheduled run remain unverified. Manage is **NOT_APPLICABLE** to a Read-only setup. Verify it for a claimed Manage route. |
| Codex | **TESTED** for connected profile and protected Read, including this audit's connector checks. | Authorized Edit, exact disconnect and a real unattended run through the supported host are unverified. |
| Claude | **TESTED** historically for installed plugin and cited Read. | Write/denial and supported unattended read/write remain unverified. Plugin install can require account or admin action. |
| Grok and Gemini | **TESTED** for the historical instruction/skill setup step. | Connected C0 Read is unverified. Scheduling is **NOT_APPLICABLE** for an account/surface with no supported unattended C0 connector. Verify the matrix per account before making that determination. |
| Existing recurring host and scopes | **IMPLEMENTED · TESTED** for the C0-facing external host workflow and bounded disposable compiler runs. [Maintenance](docs/wiki-maintenance.md) defines the actual host, connection, due-run and result readback criteria. | A due assistant-host run after token expiry under the claimed installed skill remains unverified. Manual runs, disposable systemd and a scheduled Support roster refresh are separate results. |
| Stable release and distribution | **RELEASED** for the earlier numbered prerelease. **TESTED** for the relevant source, native image and locked Core acceptance. | #182 workflow completion and first real publication, tested current installation/upgrade/restore guidance, security finding disposition and workload/release decision remain. Stable tag, workspace rollout and public listing require separately approved scope. |

## M24 — KnowledgeOps registry and baseline

| Requirement | Evidence and scope | Gap |
| --- | --- | --- |
| Repeatable comparisons, attempts and private archives | **IMPLEMENTED · TESTED.** [#176](https://github.com/Stell0/ns8-czero/pull/176) head `2e61ad4488070979bc1fe642d40cc42673df09c7`, merge `06896a2e`, passed the required checks in [run 46129650306](https://github.com/Stell0/ns8-czero/actions/runs/46129650306). The PR records 61 focused tests and live read-only web/kbnethesis smoke. [The guide](docs/web-vs-kb.md) covers history, exact cohort checks, per-question reuse and drift. | The saved 66-question comparison uses public-source-derived questions. It is diagnostic because the original web arm stopped early, execution/corpus can differ and factual accuracy remains ungraded. |
| Reusable evaluation infrastructure | **IMPLEMENTED · TESTED.** `scripts/evaluate-tools.py` grades real disposable MCP calls against SQL truth. `scripts/evaluate-agentic-retrieval.py` uses isolated agents, frozen partitions and paired arms. [Retrieval benchmarks](docs/retrieval-benchmark.md) provide comparable ranking checks. Compiler M6 adds separated evidence grading. Local grouping and three-arm retrieval work supply reusable protocols and failure evidence. | No archived study inspected establishes the real Support/SAT result below. Source-only ranking, private archive replay and fixture tests each answer narrower questions. |
| Space-scoped registry, comparison and shared outcome reference | **NOT_IMPLEMENTED** as a verified evaluation contract. [Browser tables](docs/structured-tables.md), research project attempts/results and browser tables supply storage, REST/MCP and read-only readback primitives. | Define the minimum case/run/judgment/receipt relation and stable reference for M27/M31. Keep exact configuration, corpus, model, role, all attempts and external-grading provenance. Demonstrate authority and browser case-level access using existing typed records first. |
| Real-domain baseline and quality view | **NOT_IMPLEMENTED** in the audited scope. Support's four bilingual simulated cases are useful controls. C0 monitoring exposes operational health and collection metrics. | Freeze at least 20 authorized real Support/SAT cases with held-out separation. Independently grade citation, coverage, ambiguity, applicability and correctness. Compare only compatible runs and show stale evidence, contradictions, incomplete ingestion, verification and latency/cost. Label infrastructure failures separately. Expand toward 100 after the protocol stabilizes. Approval to send private evidence for a separate external grading run was unavailable in the archived study. |

## M25 — Connectors and source coverage

| Requirement | Evidence and scope | Gap |
| --- | --- | --- |
| Reusable collector and coverage/recovery | **IMPLEMENTED · TESTED · RELEASED · DEPLOYED** for native public GitHub, website/PDF and personally authorized Drive contracts, including selected coverage, durable job/receipts, guarded retries and current evidence preservation. [Automatic sources](docs/automatic-sources.md) and [samples](samples/ingestion/README.md) document the two execution paths. | Cross-adapter contract and measured Support/SAT coverage/recovery remain unverified. Reuse M22 diagnostics and existing destination, revision and credential controls. |
| Freshdesk FAQ sample | **IMPLEMENTED · TESTED** on open [#165](https://github.com/Stell0/ns8-czero/pull/165), head `13ea5c1c` at its historical base. [Run 45827940261](https://github.com/Stell0/ns8-czero/actions/runs/45827940261) passed required full/native gates. The PR records standalone packages and synthetic cases. | Rebase and revalidate against current main before publication. The existing Support ticket ingestion and private historical-learning tools do not imply a published FAQ connector. |
| Private GitHub and RSS/Atom | **IMPLEMENTED** as external project samples in `samples/ingestion/src/c0_projects/{adapters,private_sources}.py`, including optional destination/repository binding. Native automatic GitHub collection is public. | **NOT_IMPLEMENTED** as supported end-to-end private GitHub/RSS collector profiles in the reference product. Verify fixture-based full/incremental, credential isolation and revocation through publication using samples first. |
| Additional formats, webhooks and source approval | **IMPLEMENTED** building blocks include PDF/DOCX extraction, structured records, scheduled polling and project monitoring. Consumer webhook processing already exists in Support. | **NOT_IMPLEMENTED** as a general C0 format/connector contract for spreadsheets or presentations, provider webhooks with durable incremental fallback, and reviewed agent proposals for recurring sources. Only implement a path backed by a consumer and coverage evidence. |
| Applicability and acceptance | **IMPLEMENTED** typed applicability, verification and provenance primitives. | A shared source metadata contract for publication date, authority, jurisdiction, applicability and verification is unverified across adapters. **BLOCKED** for measured domain acceptance until the authorized M24 cohort and fixture/destination owners are available. |

## M26 — Retrieval evidence, freshness and compilation

| Requirement | Evidence and scope | Gap |
| --- | --- | --- |
| Query normalization, supporting evidence and contextual index | **IMPLEMENTED · TESTED · RELEASED · CONSUMER_ADOPTED · DEPLOYED** for capability. [#112](https://github.com/Stell0/ns8-czero/pull/112) head `f97fb13b`, [full run 42600937222](https://github.com/Stell0/ns8-czero/actions/runs/42600937222), released Core 0.46, [#115](https://github.com/Stell0/ns8-czero/pull/115) consumer and [historical installed run 43117140826](https://github.com/Stell0/ns8-czero/actions/runs/43117140826). [Contract](docs/retrieval-evidence.md) preserves provider-free text search and distinct `context-v1` profile. Current authorized kbnethesis status reported complete `legacy` coverage in the inspected space. | Contextual activation and quality gains are unverified. Keep reindex activation separate. |
| Compact cited search and routing | **IMPLEMENTED · TESTED · DEPLOYED** for the app capability in the confirmed image source. [#175](https://github.com/Stell0/ns8-czero/pull/175) head `16c80b9804b748c1811f6dc4075cc00c4b72cfab`, merge `55138e3d`, [passing full run 46084164647](https://github.com/Stell0/ns8-czero/actions/runs/46084164647). Authenticated tests and 85 browser cases, with exact original bytes and citation offsets preserved by the opt-in projection. | The connected private C0 MCP client returned two cited hits from the compact operation in a selected protected space. The kbnethesis client available to this audit did not advertise it. Paired token/latency improvement remains unverified. The archived grouping study held its candidate. Measure against a connector that advertises the candidate operation before changing default ranking or routing. |
| Freshness, reverse dependencies, project coverage and review | **IMPLEMENTED · TESTED** for [compiler M0–M5](docs/knowledge-compilation/OPERATIONS.md), current-generation dependencies and target bindings, disabled and queue-only policy, exact-plan approval, apply and independent verification. Use `app/src/czero_app/compilation.py`, existing project topic and source status. | **NOT_IMPLEMENTED** as a verified integrated browser impact and review journey for Wiki, claims, procedures and topics. Use existing authority/fences and retain authored content. Procedure linkage needs the M27 record shape. |
| Compiler M6 quality and expanded rollout | **TESTED, failed quality gates.** [#108](https://github.com/Stell0/ns8-czero/pull/108) software passed [run 42433314285](https://github.com/Stell0/ns8-czero/actions/runs/42433314285). [Published M6 results](docs/knowledge-compilation/RESULTS.md) cover 36 paired synthetic episodes with complete evidence falling from 11/12 to 9/12 and citation validity from 29/32 to 25/29. The private paired grading study did not run. | **BLOCKED** for automatic rollout pending a prospective blinded real-domain comparison, passing quality gates and separate operational approval. A failed repeat is a valid stop result. Keep disabled or queue-only. |

## M27 — Verified procedural memory

| Requirement | Evidence and scope | Gap |
| --- | --- | --- |
| Accepted memory and verification foundations | **ACCEPTED** in [AM0–AM6](docs/history/PLAN.md#am6--accepted-guidance-and-independent-workflows-19-october-2026). [#20](https://github.com/Stell0/ns8-czero/pull/20) head `97a7a1bc`, merged as `e378a891`, [full 39166087566](https://github.com/Stell0/ns8-czero/actions/runs/39166087566) and [main 39201930016](https://github.com/Stell0/ns8-czero/actions/runs/39201930016). Reuse typed records, exact revision annotations/citations, structured applicability and atomic bundle writes. | No new storage is implied by the accepted primitives. |
| Procedure schema, observed outcome and freshness | **NOT_IMPLEMENTED** as a shared verified procedure/reuse contract. Support already has historical learning, revision-safe Wiki lessons and saved evidence/effect receipts. Private integration checks covered scoped MCP create/replay/update and a hosted-service code path with simulated lost REST replies. | Define prerequisites, environment/version/commit, observed actions, evidence/revision, limitations, verification and outcome against the M24 receipt. Preserve unknown/reported/verified states and prior observations. Add expiry/supersession only where the pilot demonstrates a need. |
| Episodic records and independent consumers | **IMPLEMENTED** building blocks exist in Support investigation/event receipts, C0 research attempts and private evaluation profiles. Windmill Gate has its own audited command policy. | Two independent real authorized sessions using the same verified procedure and recording outcomes remain unverified for Support Bot, Pointer and Windmill Gate. Test denied access, changed sources, replay and repeated failure avoidance. Command authorization and execution are **NOT_APPLICABLE** to C0's procedure schema. |

## M28 — Service identities and delegated authorization

| Requirement | Evidence and scope | Gap |
| --- | --- | --- |
| Scoped personal keys and rotation/revocation base | **RELEASED · CONSUMER_ADOPTED · ACCEPTED** for [creator-bound API keys](docs/api-keys.md), selected spaces, effective scopes, expiry, replacement and revocation. [Released-consumer run 41840958720](https://github.com/Stell0/ns8-czero/actions/runs/41840958720) and [main 41851447750](https://github.com/Stell0/ns8-czero/actions/runs/41851447750) cover the historical #72/#73 delivery. Support uses scoped personal reader keys and separates host-only writers. | Preserve compatibility and actual current role checks during any migration. A personal key used by a bot still acts as its creator. |
| Non-human ownership and recovery | **NOT_IMPLEMENTED** as a first-class administrative principal with independent ownership, space and scope ceilings, attribution, expiry, rotation, revocation and recovery. | Threat model and user decision precede implementation. Include authority changes during I/O, backups, restored grants, compromise, blocking, and the minimum-privilege Support adopter. |
| Hosted/worker/delegated admin permissions, audit and retention | **IMPLEMENTED · TESTED** foundations in selected-space roles, scoped OAuth, native worker fences, hosting contract 1 and bounded retention. | **NOT_IMPLEMENTED** as a connected service-account authorization contract or verified delegation/recovery migration. Specify space administrators without instance-wide authority, minimized sensitive audit and knowledge-class retention/deletion. Shared module Unix ownership does not establish strong app isolation. |
| Native and consumer acceptance | **BLOCKED** on the authority contract, implementation and separate lab approval. | Real PostgreSQL, REST/MCP race and denial controls, key rotation, older personal-key compatibility and native backup/restore must pass before a minimum-scope Support pilot uses a non-human credential. |

## Remaining work

Each task delivers one reviewable result. P0 items unblock current delivery.
Conditional P1 work starts when an approved workload demonstrates the gap.
The [roadmap](PLAN.md#roadmap) retains decisions for M29–M32.

| ID | Priority and dependency | Repositories and acceptance evidence | Access or decision |
| --- | --- | --- | --- |
| R1 | P0, current installed identity | **C0.** Attach #166–168 issue-specific test and current runtime evidence. Use disposable signed REST/current and legacy MCP cases, a selected real fixture website and exact original/citation readback. Reuse existing tests. Close each only after evidence meets its expected behavior. | Authorized fixture, operator issue disposition. |
| R2 | P0, parallel with R1 | **C0 / Support Bot.** Reconcile current hosted app release and roster, the two historical instances, off-node backup exception and missing connector/proxy positive controls. Record the matched artifacts and backup/recovery disposition, renewed protected reads after a recoverable outage, revocation denial and credential-negative diagnostics with positive controls. | Runtime owner and restricted logs. Restart, backup repair or restore requires explicit lab/operations authorization. |
| R3 | P0, R2 and R15a | **C0 / Support Bot.** Complete the existing paired Support plan. Record both pinned images, four bilingual simulated read/outcome cases, saved console readback, reader/writer separation, rotation and disposable restore. Retain the separate SAT protected read witness. | Private Support image and lab credentials, permission for fixture writes and any publication or deployment. |
| R4 | P0, current packages. R2 for any changed installation | **C0 / assistant providers.** Run one provider/account surface per session and update the dated matrix from clean setup, expected tested scopes, cited Read and Edit/denial/readback. Verify exact package inventory and connection binding. Record managed import, grant renewal, revocation and exact disconnect independently. Record prerequisites when a route is unavailable. | Vendor account, human sign-in/MFA, workspace plugin permission and explicit consent for additional scopes. |
| R5 | P0, supported provider and R4 known grant | **C0 / external assistant host.** Prove actual due execution after expiry with saved schedule ID, time zone and C0 readback, and a negative scoped control. Retire the disposable schedule as approved. | Explicit scheduling and fixture authorization, vendor account capability. |
| R6 | P0, existing harnesses | **C0 / Support / SAT owners.** Freeze at least 20 real authorized cases with development and held-out partitions, hashed identities and a minimal receipt schema. Define approved external grading payload/destination or local human adjudication. | Corpus owners, independent graders, any external data-transfer approval. |
| R7 | P0, R6 schema | **C0.** Use typed records for cases, runs, receipts and outcomes. Prove isolation, comparison of compatible attempts and case-level REST/MCP/browser readback. Generate the quality view from those records. | Scoped test space. Dashboard charts follow available metrics. |
| R7b | P0, R6 with R7 for registry readback | **C0 / Support / SAT.** Run the initial compatible baseline. Record every attempt and independently adjudicate exact citations, grounding and applicability against the frozen cases. | Approved graders and external destination or local review. |
| R8 | P0, independent of R6 | **C0.** Rebase #165 and verify package/source isolation and synthetic FAQ full, increment and retry behavior on current main. Merge or close with evidence under normal policy. | Release/consumer publication requires its usual approval. |
| R9 | P0, M22 source diagnostics | **C0 / source consumers.** Verify bounded private GitHub and RSS/Atom profiles through the existing adapters. Require full/incremental parity, current citations, failed scan preservation, credential isolation and grant revocation mid-flight. | Repository/feed owners and selected destinations. |
| R9b | P1, R7b/R9 and actual coverage gaps | **C0 / source consumers.** Measure the candidate collectors against real source coverage. If needed, prioritize one format, webhook, source approval or consistent provenance gap at a time, with current-generation readback and a recovery witness. | Domain and destination owners confirm the residual. |
| R10 | P0, R7b comparable baseline | **C0.** Run the compact/current comparison with exact connector and source/config pins. Record original citation fidelity, latency, complete token usage and all attempts. Apply predeclared quality and efficiency gates. | Candidate-enabled connector and approved grading scope. |
| R10b | P0, R7b comparable baseline | **C0.** Run the blinded original-only versus original-plus-compiled comparison on prospective cases. Record citation, evidence, applicability, ambiguity, latency and cost. Keep a failed gate as the stop decision. | Approved private evidence handling. A pass is needed before considering automation. |
| R11 | P1, R7 evidence and R12 for procedural links | **C0.** Expose stale and changed-target impact and exact-plan review through existing compiler and project reads. Test authored preservation, revision conflict, denial and readback. | Queue-only fixture. Activation remains separately authorized. |
| R12 | P0, R6 receipt shape. Pilot acceptance after R7b | **C0 / Support Bot / Pointer / Windmill Gate.** Trial a typed procedure and outcome through existing scoped operations. Prove cross-session retrieval/reuse, exact evidence and revision, unauthorized and expired evidence denial, idempotency and recorded observed outcomes. Add episodic retention only on pilot evidence. | Approved consumer fixtures and human confirmation of meaningful observed outcomes. Any real consumer actions follow its own authority. |
| R13 | P0, begin in parallel | **C0 / Support Bot.** Review the non-human principal and restore threat model. Inventory existing personal keys and hosted/worker paths and define minimal migration, rotation, attribution, revocation and delegation. | Identity/operations owners decide recovery and ownership semantics. |
| R14 | P0, approved R13 | **C0.** Implement the approved minimum non-human principal and retain older personal-key compatibility. Pass disposable PostgreSQL/REST/MCP permission and rotation races, migration and native restore. | Approved threat model and lab. |
| R14b | P0, R14 and stable M22 deployment | **C0 / Support Bot.** Adopt the released principal in a minimal-privilege Support pilot with a rollback credential and a confirmed revoked credential denial. | Service principal provisioning and adoption authorization. |
| R14c | P1, R14 and a demonstrated need | **C0 / hosted consumers.** Review explicit worker/hosted delegation, minimized sensitive audit and class-specific retention separately. Require scoped admin denial and documented deletion and recovery behavior. | Identity and data-retention owners. |
| R15a | P0, R1/R2 for a current testing candidate | **C0.** Identify the exact numbered candidate for the Support pair and verify its native/tag artifacts. Decide whether the existing prerelease meets the pair's intended scope. For a new tag, finish or disposition #182 and obtain release-owner approval first. | Release owner decides the testing candidate and any publication. |
| R15 | P0 release decision, R1/R2, R3 for a claimed Support pair and R4/R5 for claimed client routes | **C0.** Record exact native/security/publication evidence and decide supported stable and distribution scope with explicit exclusions. Verify any approved versioned publication on its exact tag. | Release owner. Stable tag, directory listing and workspace rollout are independent decisions. |

### Parallel sessions

Start R1 (runtime issue evidence), R6 (evaluation design and data authorization),
and R13 (identity threat model) in independent sessions. R4 and R8 can run
independently as client accounts and an isolated checkout become available.
Use private disposable databases, identities, fixtures and artifact directories
per session. Coordinate changes to a shared lab, provider account, external
grader or release tag through its owner.

After the receipt shape is agreed, R7 and R12 can proceed in separate sessions.
R7b measures the frozen baseline. R10 and R10b can run independently from it.
R11 can reuse the dependency interface during measurement, with procedure
navigation gated on R12. R9 fixture work can start independently of grading.
R9b starts from a measured coverage gap. R3 and R14b share the Support integration and
should use separate approved environments or run in order. R15 records the
claim-specific evidence and can proceed for a supported narrower release if
optional provider features remain unavailable.
