# S07 — Connector completion implementation plan

> For execution, use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. Check off each step against its evidence.

**Goal** — Disposition the Freshdesk FAQ sample and confirm bounded private
GitHub and RSS/Atom ingestion through the existing project workflow. Covers R8
and R9 in the [consolidation audit](../CONSOLIDATION_AUDIT.md#m25--connectors-and-source-coverage).

**Approach** — Keep collection in the external ingestion samples and use current
C0 project source approvals, publication, evidence receipts and readback. Keep
R9b deferred until a real consumer demonstrates a coverage need.

## Starting evidence and dependencies

- [Freshdesk FAQ PR #165](https://github.com/Stell0/ns8-czero/pull/165) contains
  the implementation, standalone package tests and synthetic scan/publish
  coverage. Its earlier full/native pass is frozen. Recheck PR state and current
  main before touching the branch.
- Reuse `samples/ingestion/src/c0_projects/{adapters,private_sources,cli}.py`,
  the existing GitHub client and [project source workflow](projects/SOURCES.md).
  Existing tests exercise bounded collection, exact private consent and resumable
  snapshot publication. [S01](CONS_S01_PLAN.md) supplies M22 diagnostics for
  interpreting incomplete publication and recovery.
- R8 and synthetic R9 work can run independently, in separate jobs and lab spaces.
  R9 uses fixture evidence and can finish independently of S04 grading. Measured
  expansion depends on a demonstrated domain need and separate R9b scope.
- Source owners approve one private repository and one RSS/Atom fixture if using
  real remote fixtures. Obtain documented approval to copy the selected originals
  to the named protected C0 destination. Use repo/feed-read credentials and a
  separate selected-space C0 Editor connection. Admin source approval is a
  separate operation. Store private inputs, state and receipts under an ignored
  private job. The existing test fixtures use synthetic credentials.

## R8 — Refresh and disposition the FAQ candidate

- [ ] Record the current #165 head, build the pinned base and inspect the
  candidate diff against fetched main. Use a successor branch if existing
  reviewed/frozen evidence must remain immutable. Preserve the existing
  selection behavior in `samples/ingestion/src/c0_freshdesk.py` and frozen scan
  binding in `samples/ingestion/src/c0_projects/cli.py`. Resolve only actual
  upstream conflicts or regressions.
- [ ] Run the candidate's
  `tests/unit/ingestion/test_freshdesk.py`,
  `tests/integration/test_freshdesk_sources_http.py` and
  `tests/packaging/test_ingestion_distribution.py` with the
  [disposable verification setup](development.md#local-verification).
  Compare relevant tests against base. Check wheel/sdist content and installation
  outside the checkout, and review the exact diff for credentials, snapshots
  and private job state.
- [ ] Through the existing FAQ CLI and protected publication test, prove the
  approved category set is complete, a repeat scan leaves unchanged identities
  and revisions alone, and a changed FAQ advances only its intended current
  revision. Verify exact citation readback, wrong destination rejection, partial
  scan retention, and replay of the same saved snapshot after timeout. Fix only
  a demonstrated failure and rerun affected tests.
- [ ] Run the classified acceptance on the exact candidate and record the result
  on #165 or its successor. Merge under repository policy if it is the supported
  sample, or close the superseded proposal with the exact supplying source and
  acceptance evidence. Distribution or credentials for a real consumer remain
  separate approvals.

## R9 — Verify repository-bound GitHub and RSS/Atom profiles

- [ ] Begin with the examples in [Project sources](projects/SOURCES.md).
  Give the GitHub profile one numeric repository identity and bounded inputs.
  Bind the existing private-authorization file (mode 0600) to that repository and
  exact protected destination. Give the feed profile explicit HTTPS selection,
  bounded request/page/item limits and stable GUID/Atom identity. Seed isolated
  fixtures for an unchanged item, a changed item and an interrupted scan.
- [ ] Run the existing adapter and publication regressions:

  ```sh
  .venv/bin/python -m pytest -q tests/unit/ingestion/test_project_adapters.py \
    tests/unit/ingestion/test_project_private_sources.py \
    tests/integration/test_project_ingestion_http.py \
    tests/integration/test_project_private_sources_http.py
  ```

- [ ] Exercise the normal project-source CLI in disposable destinations. Approve
  the exact definitions through the existing Admin workflow. Run
  `c0-projects sources scan`, then `sources resume --dry-run` and
  `sources resume --apply` with the same `--config` and saved scan.
  Pass `--private-github-authorization` for private collection and replay.
  Use `sources verify` and open the current original/citation separately. Compare independent full and incremental results over the
  same selected inputs. Confirm identical current membership, content hashes
  and evidence, and unchanged items retain revisions. For remote recovery,
  interrupt collection and run `sources sync --apply` from the persisted partial
  cursor, followed by a completed incremental cycle. Prove prior good records
  survive. Use `sources resume` separately for frozen snapshot replay.
- [ ] Revoke the repository grant or the destination grant after scan and before
  publication in controlled fixtures. Verify a revoked grant, wrong destination,
  mismatched repository identity and unsafe feed redirects fail closed without
  new content or receipts. Check diagnostics, snapshots and sanitized reports
  for credential isolation. For applicable races, coordinate loss of authority
  with publication and read back the protected destination before retry.
- [ ] Accept each adapter when the required positive and negative cases pass
  through the existing job and C0 APIs. Preserve blocked or partial results.
  Stop on missing authority, destination mismatch, citation drift, unexpected
  replacement/deletion or secret leakage. Keep any observed gap scoped to the
  adapter or the existing publication contract in an isolated repair loop.

## Documentation and PRs

Keep the #165 refresh or successor separate from private GitHub/RSS fixtures.
Update the sample's operator README, [project source guide](projects/SOURCES.md)
and [sample inventory](../samples/ingestion/README.md) with bounded, fabricated
examples and the checked scan/retry/verify sequence. Use a focused C0 sample
or test PR for R9. Keep real consumer configuration and credentials in that
consumer's private job. Use the [roadmap](../PLAN.md#roadmap) for acceptance status.
