# Documentation and plugin release checklist

## Current status

C0 remains a development candidate: no stable NS8 module release or public OpenAI listing is claimed. Documentation, source/native acceptance, independent Core publication, released-consumer adoption, installed runtime, packaged-skill web use and unattended host execution are separate gates. Use [PLAN](../PLAN.md) for exact accepted sources and installed image identities.

The 29 November audit recorded App 0.70.0 with released Core 0.55.0 and
schema `0048_consent_flows`.
See the [audited source and installed evidence](../CONSOLIDATION_AUDIT.md#source-publication-and-installation)
and the [verified development image](installation-candidate.md). The earlier
[0.1.0-testing.1 prerelease](https://github.com/Stell0/ns8-czero/releases/tag/0.1.0-testing.1)
remains valid at its own source. The [feature audit](documentation-review.md)
preserves an earlier documentation checkpoint.

The source plugin supplies setup, research, requested knowledge maintenance,
protected-project discovery and compiler guidance. [Plugin setup](plugin.md)
describes the distribution routes. The [provider evidence matrix](../CONSOLIDATION_AUDIT.md#m23--byoa-and-release-readiness)
records historical ChatGPT private skill and Claude installed-plugin reads,
and connected Codex reads. Managed import, authorized writes and due
post-expiry runs remain claim-specific acceptance gates.

Compiler coordination and the external host have bounded disposable evidence.
[M6 quality results](knowledge-compilation/RESULTS.md) failed the declared gates.
[Compiler operations](knowledge-compilation/OPERATIONS.md) and
[recurring maintenance](wiki-maintenance.md) define the policy and host limits.
Use the [remaining-work table](../CONSOLIDATION_AUDIT.md#remaining-work) for
the outstanding release, account and scheduling decisions.

## Historical M21 checklist

The table below preserves the M21 checkpoint. Its Pending entries are historical observations, not a claim that all later runtime/native/deployment work remains unstarted. Consult PLAN and the current status above before using them as release decisions.

<details>
<summary>Original M21 status and required evidence</summary>

### M21 status

M21 implementation is in progress. **Documentation and skills release readiness is not yet accepted.** M19 runtime passes its recorded acceptance; reviewed closeout PR30 is merged as `0a9bbb3` and main39643655916 passes. The entry gate is complete. No stable NS8 release or public OpenAI listing is claimed.

Current package inventory follows the source manifest and [installation guide](plugin.md). [M2 compiler acceptance](knowledge-compilation/M2.md) is separate from the outstanding web installation and rollout gates below.

Historical M21 checkpoint: plugin template 1.1.0. The self-service follow-up targeted app0.50.0 with published Core0.31.1/schema0019: default Shared Reader admission, persistent blocking, bounded connection approval and generated instance-specific downloads. The dedicated installation still runs the accepted predecessor until final candidate validation and deployment. Use [PLAN](../PLAN.md) for actual verified sources/digests, not an untested version number in this checklist.

## Required evidence

| Gate | Required result | Status |
| --- | --- | --- |
| Current documentation | Correct current guidance, usable navigation, retained archive links, sanitized examples | Local links and independent read-only review pass; final checks pending |
| Developer skills | Five routed skills with valid references and available prerequisites | Five metadata/reference checks and standalone fork references pass |
| Package | Valid manifest/app binding, license, deterministic ZIP/checksums, two-instance separation, no secrets/hooks/inline MCP | Local package/schema checks pass; first web upload found ZIP-layout error, corrected single-plugin retry pending |
| Independent behavior | Actual disposable MCP/database checks of citations, ambiguity, denial, injection, ingestion, conflict/retry and read-back | Pending |
| Cold-start walkthrough | Tester needs only the published guides/package, no private maintainer runbook | Read-only independent walkthrough passes after three corrections; actual account actions pending |
| Private Creator on web | Actual installed packaged workflows, correct app/account and positive/negative cases | Pending |
| Managed import on web | Actual GitHub import/app binding and installed workflows under intended role | Pending |
| Runtime acceptance | Exact full/released-Core/image/both-native checks and actual artifacts; guide tested in real browsers | Pending |
| Dedicated deployment | Supported targeted candidate update, preserved data/clients/settings, live guide/client/restart/journal checks | Pending |
| Reviewed main and closeout | Regular merge, actual main/publication and separate checked documentation marker | Pending |

Record immutable documentation/source and package hashes, tested ChatGPT surface/workspace features, dates, actual outcomes and limitations. Keep raw traces, instance mappings and credentials private; publish sanitized summaries. A package validator, replay fixture or desktop run cannot establish ChatGPT web installation or skill behavior. Missing account/workspace permissions leave the corresponding gate incomplete.

</details>

## Release scope

This milestone prepares documentation and skill artifacts for distribution. It does not publish an OpenAI directory listing, enable a workspace-wide rollout or tag a stable NS8 module. Platform/IdP/proxy compatibility, deployment log policy, unresolved vendor findings and real-provider retrieval quality remain explicit software release/maintenance obligations. Record their current disposition rather than erasing historical limits or presenting a successful scan as zero findings.

## Keeping guidance current

Update user/admin instructions when visible behavior changes. Update technical reference links and skill workflows when interfaces change, and revalidate generated packages. Version plugin content deliberately; replacing a private workspace plugin or syncing a repository is an external action with its own intended audience. Keep its registered app identity stable across content-only updates.

Run link/anchor checks and skill/package checks for edits, then the applicable CI policy. Review upstream OpenAI UI/format instructions against official documentation before publishing setup changes; record actual tested routes and account prerequisites. Preserve the historical evidence archive and frozen runtime references while keeping transient counts out of normal setup instructions.
