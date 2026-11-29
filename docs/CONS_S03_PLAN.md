# S03 — Bring-your-own-assistant acceptance implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal** — Complete R4 with a dated provider compatibility record and R5 with
independent proof of a real due run after token expiry wherever the claimed
surface supports C0, its installed instructions and unattended authentication.

**Starting evidence** — [M23 audit](../CONSOLIDATION_AUDIT.md#m23--byoa-and-release-readiness).
Reuse the shipped Use with AI chooser and consent flow, instance-bound downloads,
[BYOA setup](byoa.md), [plugin packaging](plugin.md) and
[host scheduling](wiki-maintenance.md). Carry forward the historical
ChatGPT private and Claude installed reads and Codex connected read.
Prefer the real-browser [assistant setup skill](../.agents/skills/c0-test-assistant-setup/SKILL.md).

## Dependencies, owners and access

- Independent R4 sessions can prepare and run on the same pinned version with
  separate accounts or browser profiles, grants and spaces. [S01 R2](CONS_S01_PLAN.md)
  gates tests on an installation changed for this purpose. R5 runs only after R4
  confirms the exact installed grant, instruction mechanism and supported host.
  Plan capability and documentation checks while other provider tests run.
- Lab and account owners approve synthetic fixtures, Reader/Editor and optional
  Admin personas, test grants, write scope and cleanup. A human handles vendor
  sign-in/MFA and managed import where needed. Workspace admins authorize
  custom connectors or plugin import and the individual user consents to the
  app's actual scopes and background permission.
- Scheduling approval identifies the exact host, recurrence, account, fixture,
  allowed read or write and cleanup. Save private evidence in owner custody.
  Preserve existing connections throughout testing.

## R4 — First useful read, authorized edit and credential lifecycle

- [ ] **Pin the environment.** Record the C0 source/digests and readiness,
  exact client release and account surface, app registration and selected space,
  and intended scope. Seed a unique synthetic source and a cited test Wiki page
  with known revision. Prepare a sibling inaccessible space. Download the
  package for the lab instance. Record archive digest, expected files and
  installed inventory plus app/URL and account binding. Compare with the
  claim about that surface's actual mechanism.
- [ ] **Walk the published setup in a clean session.** Time through first useful
  result and record steps, interactions and first recoverable failure. Verify
  requested, offered and granted scopes and background choice in the C0
  connected-app entry. In a fresh conversation observe the selected skill or
  record the actual instruction mechanism. Perform a Read with visible exact
  current citation and open it independently in C0.
- [ ] **Verify mutation and boundaries.** With Editor and approved Write,
  read the current Wiki revision, perform one authorized edit with expected
  revision and stable replay key, then read the saved revision independently in
  C0. Retry safely and verify exactly one new revision. Demonstrate denial for
  a Reader and for the sibling space with no revision or content change.
  Check a harmless Manage read only where that route is claimed and approved.
- [ ] **Verify renewal and disconnect separately.** Compare background
  renewal after real IdP logout and token expiry with a session-only control.
  Exercise revocation from C0 and independently verify denial on the revoked
  grant. Disconnect only the intended test connection, confirm its denial,
  then verify the separate retained grant still works. Record timing and
  authoritative C0/host readback for each check.
- [ ] **Record each claimed surface.** Test ChatGPT private archive/skill and
  managed import/binding as separate rows. Test Codex supported MCP setup and
  Claude's installed plugin/connector against the actual account. For Grok and
  Gemini verify availability of custom C0 connectivity, then attempt the cited
  Read and additional supported cases. Record account/workspace prerequisites
  for missing controls. Include the provider, product surface, account type,
  observed controls, setup timing, evidence scope, run date and owner. Use
  `unverified` for an untested available route,
  `blocked` for missing granted access and `not applicable` with a reason
  where a feature is unavailable on the observed surface. Avoid broad vendor claims.

## R5 — Observe a due execution and independent C0 readback

- [ ] Use the existing supported host. Bind the tested account, C0 connector
  and exact skill or equivalent instructions. Set a short-lived synthetic
  scheduled task and verify its saved ID, binding, IANA time zone and next
  occurrence. Arrange a due time after access-token expiry while background
  consent is still valid. Record expiry evidence without saving the token.
  An API-key host can establish its own scheduled behavior. Require an actual
  OAuth grant renewal for a post-expiry OAuth claim.
- [ ] Observe an actual due invocation and verify the cited result and, for an
  approved Write claim, exactly one fixture revision through independent C0
  readback. Observe a separate due invocation using a revoked or otherwise
  denied test grant. Verify scoped rejection and no saved write. Report manual runs and the Support roster
  scheduler as separate evidence. Remove or stop the disposable schedule and
  confirm it no longer has a due occurrence.
- [ ] Keep compilation policies disabled or queue-only under the existing
  [quality gates](CONS_S08_PLAN.md). Use a synthetic Wiki fixture, existing
  scoped operations and the existing host. A schedule or uploaded skill does
  not establish automatic compilation approval.

## Acceptance, stop conditions and PR boundaries

For each claimed route, a dated row identifies the pinned software/package,
observed setup, grant, cited read, edit/denial, lifecycle and scheduled outcome
or the exact compatibility limit. Stop that row on wrong account/space,
uncertain write, leaked credential, missing consent or unexpected scheduled
action. Read back current state before retrying a write. Unsupported vendor
features narrow R15 release claims; independent surfaces can continue.

Use one evidence/guidance PR in C0 for updates to PLAN, release readiness,
BYOA, plugin and host scheduling guides where observed instructions changed.
Record platform constraints without embedding private identifiers or traces.
Open a separate targeted C0 fix PR only for a demonstrated issue. Start with a
reproduction using the real supported surface, exercise the relevant fixture
or package/consent tests from `tests/integration`, and repeat the same user
journey after the fix. Keep vendor administration and approvals with the
responsible account owner.
