# S06 — Service identities implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal** — Approve the authority and recovery model, then prove one released
non-human principal in a minimum-permission Support pilot. Covers R13, R14 and
R14b in the [consolidation audit](../CONSOLIDATION_AUDIT.md#m28--service-identities-and-delegated-authorization).

**Approach** — Reuse C0's persisted space authorization and credential lifecycle
checks. Keep authority in Core, supported REST/MCP access in the app and
consumer secret provisioning in Support Bot. R14c remains deferred until a real
consumer establishes a concrete delegation or retention need.

## Starting evidence and dependencies

- Reuse [personal API keys](api-keys.md), their selected-space, expiry,
  replacement, revocation and current-revision controls, and the audited Support
  reader and separate host-writer deployment. Preserve the personal-key and
  OAuth contracts through migration.
- R13 can start in parallel with S01 and S02. R14 starts only after an approved
  threat model. R14b needs released Core and frozen reference-app adoption,
  [S01](CONS_S01_PLAN.md) stabilization and an authorized Support environment.
  Coordinate the fixture and rollback credential with [S02](CONS_S02_PLAN.md).
  Run the pilots sequentially or in separate approved environments.
- Identity and operations owners decide ownership, recovery and credential
  lifecycle policy. The lab administrator approves fixture provisioning and
  supported backup/restore. Support's owner approves the exact app, selected
  space, minimum scope, credential custody and rollback. Use secret references
  and separate disposable databases. Keep bearer values, real identities and
  raw logs outside Git and CI artifacts.

## R13 — Approve the threat model

- [ ] Trace one Support reader from Admin provisioning through REST/MCP
  authentication, Core operation authorization, rotation, revocation and
  restore. Inventory existing authority entry points with
  `packages/czero-core/src/czero_core/{access,api_keys}.py`,
  `app/src/czero_app/api_keys.py`, the credential contracts in
  [Development](development.md#feature-contracts) and
  [hosting contract 1](custom-applications.md). Record identities and
  grants by class only.
- [ ] Review an authority matrix for create, inspect, use, rotate, revoke,
  block and recover. Identify who controls a service after its operator leaves,
  how the service gets its identity and exact selected-space ceiling, which
  roles/scopes it can request, which persisted revisions make it invalid, and
  what safe attribution REST/MCP and restricted audit records retain. First pilot
  uses one selected space and Read. Approve any broader permission independently.
- [ ] Ask the identity and operations owners to decide compromise handling,
  current grant changes during I/O, colliding or retried rotations, aggregate
  privilege from multiple grants, credential use from another instance, and
  rollback across migration. Specify what a pre-revocation backup may restore,
  who can reconcile revocations before writers resume and which recovery tests
  prove the approved policy. State the hosted app trust boundary. Shared module
  Unix ownership provides no strong isolation.
- [ ] Record approval and map each threat to a concrete denial, race,
  compatibility or restore test. Keep unresolved ownership, delegation and
  recovery decisions as blockers. Do not start a migration before this gate.

## R14 — Implement and verify the approved principal

- [ ] Use the disposable test setup from
  [Local verification](development.md#local-verification). Run
  `.venv/bin/python -m pytest -q tests/integration/test_api_keys.py tests/integration/test_api_key_migration.py`
  on the accepted base. Cover personal-key issue, actual role/space narrowing,
  lifecycle session/CSRF rules, rotation/revocation and existing OAuth.
- [ ] Add targeted failing PostgreSQL/REST/MCP cases for the approved principal.
  Cover unprovisioned and blocked identities, unauthorized space and scope,
  no fallback to Shared on a denial, forbidden lifecycle/admin routes, expiry,
  revoke/regrant with captured authority, rotation races with in-flight work,
  stale binding and attribution. Assert rejected requests cause no state change.
- [ ] Implement the smallest persisted principal, credential binding and
  transaction checks in `packages/czero-core`. Reuse current locking and
  revision validation at operation boundaries. Add a versioned migration and
  only the management/API surface approved at R13 in `app`. Use the same
  determinations through REST and MCP and return only safe management metadata
  after one-time issuance. Run the focused tests, then the full project tests.
- [ ] Run the current full Debian/Rocky acceptance with a genuine predecessor
  and an approved disposable restore. Prove migration keeps working personal
  and OAuth credentials for the correct account, and the R13 recovery path
  enforces the expected grants, expiry and revocation after restore. Verify
  exact source, released package and consumer lock, native results and immutable
  image digests before handing off to the adopter.

Stop if any stale credential revives contrary to the approved restore policy,
identity attribution crosses accounts, an old consumer broadens access or a
required native/compatibility check is missing. Preserve failed evidence.

## R14b — Adopt in Support Bot

- [ ] Select the exact released image set and private fixture. Provision one
  expiring service credential and a separate scoped rollback credential under
  the approval from the Support owner. Identify the existing Support reader
  to replace. Keep the host-writer boundary in place.
- [ ] Verify the pilot through the real Support client and saved fixture
  readback, with exact source/version/citation and the new principal attributed.
  Prove write and other-space denial. Rotate and read with the replacement,
  then verify denial using the revoked test credential. Verify rollback with
  the still-authorized rollback credential before retiring it through approved
  cleanup. Record only sanitized results and artifact identities.
- [ ] Accept the adoption only after its read, denial, rotation and recovery
  checks all pass on the pinned pair. On wrong account/space, privilege growth,
  loss of rollback or uncertain authorization, stop further rotation and
  reconcile with the owners.

## Documentation and PRs

Publish the approval and tests in a C0 design PR first. Keep migration and
authorization in a focused Core producer PR with independent security review,
then verify released-consumer adoption in the C0 app. Keep Support credential
wiring and lab acceptance in a separate Support Bot PR. Update the
[API-key guide](api-keys.md), approved recovery instructions and the active
[roadmap](../PLAN.md#roadmap) with the exact supported capabilities and results.
