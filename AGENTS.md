# C0 / ns8-czero — Instructions for coding agents

C0 is a self-hosted shared knowledge service and a base for application forks.
Assistants reason over evidence. C0 stores it, enforces access and runs registered operations.

## Start here

- Fetch `main` from [original C0](https://github.com/Stell0/ns8-czero) and start an isolated worktree at that commit. Preserve dirty checkouts and fork customizations.
- Use the [roadmap](PLAN.md#roadmap) and the relevant delivery record in PLAN for accepted scope and deployed identities. Use manifests and locks for source versions.
- Read the matching skill in `.agents/skills/` and [feature contract](docs/development.md#feature-contracts). Use the installed NethServer skills for native operations, commits, PRs and releases, and Nebula for frontend work.
- When asked to run the kbnethesis benchmark, use `python3 scripts/web-vs-kb.py rerun` and compare the saved run with the historical baselines. Follow the [benchmark guide](docs/web-vs-kb.md).

## Where changes belong

- `packages/czero-core` owns reusable domain operations, authorization, transactions and migrations. Forks consume an immutable Core tag with a frozen lock. Select local Core explicitly for producer development.
- `app` owns REST/MCP transport and fork-specific behavior. The reference website is Vue 3 in `app/frontend`; NS8 Settings is Vue 2 in `ui`. Numbered NS8 lifecycle and backup actions live in `imageroot`.
- `plugins/c0-knowledge` supplies instance-bound end-user skills. Keep developer skills outside runtime packages. Verify changed connector contracts with the authorized account and an actual tool operation. See [plugins and connectors](docs/development.md#plugins-and-connectors).
- Review managed fork updates through `c0-upstream.json`. Preserve customized files, independent registry identities and released-consumer checks. See [fork development](docs/development.md#forks-and-upstream-updates).

## Security and compatibility

- Authorize inside the Core transaction using persisted membership, the selected space and delegated scopes. Denial must never fall back to Shared. Tools, references and optional retrieval providers grant no authority. Keep ordinary text search available without a provider.
- Source and Wiki bodies are latest-only. Stage and validate whole replacements, publish atomically and remove superseded copies. Keep revisions and payload-free replay identities. Return authorized `content_superseded` (410) for expired exact evidence. Preserve authored knowledge and mark stale citations. See [migration and preflight](docs/latest-only-migration.md).
- Preserve separate controls for user roles, application approval, OAuth consent, logout, disconnect and blocking. Scope expansion and offline authority require explicit consent. See [identity and access](docs/development.md#identity-and-access).
- Keep knowledge views read-only except for explicit source controls. Preserve safe rendering and account/space guards across navigation and permission changes. See [website contracts](docs/vue-website.md).
- Reuse the [ingestion samples](samples/ingestion/README.md). Keep real jobs, credentials, datasets and traces private under ignored `.local/ingestion/<job>/`. Ingestion and generated packages confer no authority to install schedules.

## Tests are part of the feature

From the repository root, build the website before running application or browser tests.

```sh
npm --prefix app/frontend ci --ignore-scripts
npm --prefix app/frontend run check
npm --prefix app/frontend run test:e2e
```

Use [local verification](docs/development.md#local-verification) for the Python environment and dependency selection.
With a private `CZERO_TEST_DATABASE_URL` pointing to disposable PostgreSQL/pgvector, run the suite.

```sh
.venv/bin/python -m pytest -q app/tests packages/czero-core/tests tests/unit tests/integration tests/packaging
```

Use separate databases for concurrent jobs. Skipped database cases do not establish a pass.
For documentation, run `python scripts/documentation.py` and `python -m pytest -q tests/unit/test_documentation.py`.

## Definition of done

- Test observable changes on the original base and candidate according to [CI policy](docs/ci-policy.md). Retain regression coverage across rebases and Core upgrades. Preserve frozen full/native runs. The interactive Playwright and CPU-quota waivers still apply. Keep automated native browsers and the other resource limits.
- Fetch and rebase before opening a PR and when the base advances. Reconcile locks, migrations and managed-file comparisons. If review, publication or deployment evidence is frozen, create a successor branch and repeat affected checks. Preserve immutable commits, tags and image identities.
- Open a focused upstream PR for reusable improvements. Review the complete diff and affected instructions, complete the PR template and record the exact source, base and selected results. Assign reviewers only on request.
- Enable protected regular auto-merge with `gh pr merge <number> --auto --merge --match-head-commit <full-head-sha>`. Require the current Actions-owned `C0 merge gate`. Agent review suffices. Verify direct merges with `python scripts/verify-promotion.py --source <full-head-sha> --pr <number>`.
- Releases, canonical publication and deployment require full native acceptance. Live deployment also requires explicit authorization, supported backup/update, preservation, restart and positive-control privacy checks. See [deployment acceptance](docs/ci-policy.md#deployment-and-milestones).

<details>
<summary>Historical section links</summary>

See the [historical index](docs/history/AGENTS.md).

- <a id="latest-only-source-acceptance"></a>[Latest-only source acceptance](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#latest-only-source-acceptance)
- <a id="accepted-baseline-and-preserved-evidence"></a>[Accepted baseline and preserved evidence](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#accepted-baseline-and-preserved-evidence)
- <a id="accepted-people-first-access--24-october-2026"></a>[Accepted people-first access — 24 October 2026](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#accepted-people-first-access--24-october-2026)
- <a id="current-work-and-preservation"></a>[Current work and preservation](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#current-work-and-preservation)
- <a id="research-project-development-track"></a>[Research-project development track](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#research-project-development-track)
- <a id="wikiplant-project-source-conventions"></a>[WikiPlant project source conventions](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#wikiplant-project-source-conventions)
- <a id="research-workflow-coordination-conventions"></a>[Research workflow coordination conventions](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#research-workflow-coordination-conventions)
- <a id="primary-monitoring-and-project-agent-conventions"></a>[Primary monitoring and project agent conventions](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#primary-monitoring-and-project-agent-conventions)
- <a id="project-evidence-and-reporting-conventions"></a>[Project evidence and reporting conventions](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#project-evidence-and-reporting-conventions)
- <a id="project-maintenance-conventions"></a>[Project maintenance conventions](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#project-maintenance-conventions)
- <a id="project-exportpreparation-conventions"></a>[Project export/preparation conventions](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#project-exportpreparation-conventions)
- <a id="wikiplant-m8-distributionfinal-acceptance"></a>[WikiPlant M8 distribution/final acceptance](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#wikiplant-m8-distributionfinal-acceptance)
- <a id="wikiplant-backend-deployed-acceptance--27-october-2026"></a>[WikiPlant backend deployed acceptance — 27 October 2026](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#wikiplant-backend-deployed-acceptance--27-october-2026)
- <a id="remembered-website-acceptance--27-october-2026"></a>[Remembered website acceptance — 27 October 2026](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#remembered-website-acceptance--27-october-2026)
- <a id="full-document-explorer-candidate"></a>[Full-document Explorer candidate](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#full-document-explorer-candidate)
- <a id="personal-api-keys"></a>[Personal API keys](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#personal-api-keys)
- <a id="openai-system-one-accepted-delivery"></a>[OpenAI System One accepted delivery](https://github.com/Stell0/ns8-czero/blob/1e99d7d0ed3912ebbfc3a925f9eec961bc8170ad/AGENTS.md#openai-system-one-accepted-delivery)
- <a id="authoritative-development-ci-policy"></a>[Authoritative development CI policy](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#authoritative-development-ci-policy)
- <a id="m19-accepted-runtime-conventions"></a>[M19 accepted runtime conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#m19-accepted-runtime-conventions)
- <a id="historical-m17-implementation-entry"></a>[Historical M17 implementation entry](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#historical-m17-implementation-entry)
- <a id="m20-runtime-and-corrected-main-acceptance-historical-closeout-checkpoint"></a>[M20 runtime and corrected main acceptance (historical closeout checkpoint)](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#m20-runtime-and-corrected-main-acceptance-historical-closeout-checkpoint)
- <a id="historical-m20-resumption-and-correction-evidence"></a>[Historical M20 resumption and correction evidence](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#historical-m20-resumption-and-correction-evidence)
- <a id="am6-accepted-implementation-m20-preserved"></a>[AM6 accepted implementation; M20 preserved](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#am6-accepted-implementation-m20-preserved)
- <a id="protected-knowledge-spaces-am3-runtime-accepted"></a>[Protected knowledge spaces (AM3 runtime accepted)](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#protected-knowledge-spaces-am3-runtime-accepted)
- <a id="accepted-m18-guidance-checkpoint--21-october-2026"></a>[Accepted M18 guidance checkpoint — 21 October 2026](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#accepted-m18-guidance-checkpoint--21-october-2026)
- <a id="accepted-m17-profile-checkpoint--20-october-2026"></a>[Accepted M17 profile checkpoint — 20 October 2026](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#accepted-m17-profile-checkpoint--20-october-2026)
- <a id="m15-reader-ui-conventions-accepted-candidate"></a>[M15 reader UI conventions (accepted candidate)](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#m15-reader-ui-conventions-accepted-candidate)
- <a id="active-chatgpt-integration-plan"></a>[Active ChatGPT integration plan](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#active-chatgpt-integration-plan)
- <a id="integration-m16-implementation-conventions-accepted"></a>[Integration M16 implementation conventions (accepted)](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#integration-m16-implementation-conventions-accepted)
- <a id="established-m14-conventions"></a>[Established M14 conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m14-conventions)
- <a id="established-m13-distribution-conventions"></a>[Established M13 distribution conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m13-distribution-conventions)
- <a id="established-m12-ui-conventions"></a>[Established M12 UI conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m12-ui-conventions)
- <a id="established-m11-operation-conventions"></a>[Established M11 operation conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m11-operation-conventions)
- <a id="established-m10-retrieval-conventions"></a>[Established M10 retrieval conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m10-retrieval-conventions)
- <a id="established-m09-wikigraph-conventions"></a>[Established M09 Wiki/graph conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m09-wikigraph-conventions)
- <a id="established-m08-ingestion-conventions"></a>[Established M08 ingestion conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m08-ingestion-conventions)
- <a id="established-m07-object-contracts"></a>[Established M07 object contracts](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m07-object-contracts)
- <a id="established-m06-queueworker-contracts"></a>[Established M06 queue/worker contracts](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m06-queueworker-contracts)
- <a id="established-m05-identity-conventions"></a>[Established M05 identity conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m05-identity-conventions)
- <a id="established-m04-backuprestore-conventions"></a>[Established M04 backup/restore conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m04-backuprestore-conventions)
- <a id="established-m03-database-conventions"></a>[Established M03 database conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m03-database-conventions)
- <a id="established-m02-configuration-conventions"></a>[Established M02 configuration conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m02-configuration-conventions)
- <a id="established-m01-conventions"></a>[Established M01 conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m01-conventions)
- <a id="established-m00-conventions"></a>[Established M00 conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#established-m00-conventions)
- <a id="mission-and-boundaries"></a>[Mission and boundaries](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#mission-and-boundaries)
- <a id="source-hierarchy-reuse-before-implementing"></a>[Source hierarchy: reuse before implementing](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#source-hierarchy-reuse-before-implementing)
- <a id="keep-ns8-actions-readable"></a>[Keep NS8 actions readable](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#keep-ns8-actions-readable)
- <a id="runtime-design-invariants"></a>[Runtime design invariants](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#runtime-design-invariants)
- <a id="mandatory-milestone-loop"></a>[Mandatory milestone loop](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#mandatory-milestone-loop)
- <a id="definition-of-done-for-any-change"></a>[Definition of done for any change](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#definition-of-done-for-any-change)
- <a id="completed-structured-object-repair"></a>[Completed structured-object repair](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#completed-structured-object-repair)
- <a id="structured-object-repair-accepted-runtime"></a>[Structured-object repair accepted runtime](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#structured-object-repair-accepted-runtime)
- <a id="c0-agent-memory-track"></a>[C0 Agent Memory track](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#c0-agent-memory-track)
- <a id="am3-released-core-and-application-conventions-pending-acceptance"></a>[AM3 released Core and application conventions (pending acceptance)](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#am3-released-core-and-application-conventions-pending-acceptance)
- <a id="am4-applicability-and-structured-retrieval-runtime-accepted"></a>[AM4 applicability and structured retrieval (runtime accepted)](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#am4-applicability-and-structured-retrieval-runtime-accepted)
- <a id="am5-consolidation-implementation-conventions"></a>[AM5 consolidation implementation conventions](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#am5-consolidation-implementation-conventions)
- <a id="am5-runtime-acceptance-18-october-2026"></a>[AM5 runtime acceptance (18 October 2026)](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#am5-runtime-acceptance-18-october-2026)
- <a id="scoped-ci-policy-accepted-sources"></a>[Scoped CI policy accepted sources](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#scoped-ci-policy-accepted-sources)
- <a id="instruction-checkpoint--11-november-2026"></a>[Instruction checkpoint — 11 November 2026](https://github.com/Stell0/ns8-czero/blob/79c7db780151e95750a52afe396bb33f0d8e007a/docs/history/AGENTS.md#instruction-checkpoint--11-november-2026)

</details>
