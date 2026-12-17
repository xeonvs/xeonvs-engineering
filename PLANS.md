# Execution Plans

plan_schema_version: 2

Use this file for active, blocked, ready-for-closure, or recently completed execution work. The canonical lifecycle is the installed `engineering-workflow` planning reference.

## Active Plan: Marketplace 1.0.15

Status: active
Owner: root
Last Updated: 2026-12-17

### Goal

Review catalog guidance, update release automation, verify safe Claude icon references, import both annotated source releases through native sync, and verify exact provenance and archive bytes.

### Plan Origin

plan_mode_approved

### Requested Scope

Review catalog guidance, update release automation, verify safe Claude icon references, import both annotated source releases through native sync, and verify exact provenance and archive bytes. Complete coordinated publication, native updates in both clients, acceptance on the delivered packages, and scoped post-release cleanup.

### Requirement Traceability

| Requirement | Complete outcome | Source | Work queue | Acceptance or validation | Status |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | Audited instructions, tested functionality, compatible Claude icon and verified Action pins | approved plan | WQ-01 | Local tests, client validation and reviewed package diff | done |
| REQ-002 | Immutable releases and local delivery | approved plan | WQ-02 | Security, exact candidate CI, source parity, archive and enabled installs | in_progress |
| REQ-003 | Delivered client checks and scoped cleanup | user choices | WQ-03 | Claude card, installed target scenarios and final inventory | pending |

### Explicit Non-Goals

- Public directory submission, global model configuration, migration of real user projects, history rewrites and scheduled monitoring.

### Constraints

- Self-review every commit and review the combined change before pushing. Run final public-tree and redacted Gitleaks checks. Preserve unrelated work, released tags, downloads, CI records and installed plugins.
- Root coordinates integration. Independent workers use bounded inputs and GPT-6.2 Sol. Keep ordinary roles on Sol and Luna. Escalate to Astra by user selection or consent only. Respect model exclusions and prior agent opt-ins.

### Inputs And Sources

- User-approved December release plan and follow-up decisions.
- https://learn.chatgpt.com/docs/models and https://learn.chatgpt.com/docs/long-running-work
- https://github.com/microsoft/tgrep/compare/v1.2.7...v1.3.2
- https://code.claude.com/docs/en/plugins/manifest-reference

### User Decisions And Answers

- Test on disposable copies. Inspect the actual custom marketplace in Claude Code and report its rendering separately from directory validation.
- After verification remove available completed-run logs older than 30 days, temporary Actions artifacts and caches, and task-owned temporary local materials.

### Completed Baseline State

- [x] WQ-00 — Clean main with 1.0.14 delivering workflow 0.11.1 and search 1.1.1. Current Claude validator reports ICON_MISSING for both packages.

### Current Work Queue

- [x] WQ-01 — Implement and verify REQ-001 with focused and final checks. `done`
- [ ] WQ-02 — Review, publish and verify REQ-002 through both source tags and catalog sync. `in_progress`
- [ ] WQ-03 — Verify REQ-003 on installed packages, reconcile and clean up. `pending`

### Locked Decisions

- Target workflow 0.12.0, search 1.2.0 and marketplace 1.0.15 after tag checks. Release sources first, then import immutable bundles and update through native clients.
- Preserve privacy preflight and rollback. Validate fresh and mature targets, custom archives, model availability, repeat execution and drift. Keep deterministic work on direct tools.

### Verification

- Validate source and generated packages, current Action SHAs, tests, client manifests and published checksums. Compare installed content, inspect the custom Claude card and reconcile cleanup counts.

### Latest Validation Results

- 2026-12-17 — All 16 tests, catalog validation and recorded provenance passed on the pre-import catalog. The new icon validation binds both clients to the same approved PNG.

### Risks And Recovery

- Inspect remote state before retries. Preserve prior releases and protect customized targets. Unavailable client rendering is a reported host limitation. Limit irreversible cleanup to eligible objects after verification.

### Resume Point

- WQ-02 — Publish reviewed candidates after security checks, then verify immutable imports and native updates.

### Plan Fidelity Check

- [x] Outcomes, sources, constraints, decisions and checks are mapped.
- [x] Resume point identifies the first unfinished work.

### Reconciliation Check

- [x] Initial scope matches the observed baseline.
- [ ] Reconcile delivery and cleanup.

### Closure Gate

- [ ] All requirements are terminal and verified.
- [ ] Final release evidence and handoff agree.

### Post-Close Delivery

- Publish the reviewed closure record after release acceptance.

### Handoff Notes

- Continue from the current resume point.

## Recently Completed

- [x] 2026-11-17: Completed Verified Plugin Import And Marketplace 1.0.13. [Native sync and PR #28](https://github.com/xeonvs/xeonvs-engineering/pull/28) imported the exact source release trees for engineering-workflow 0.11.0 and tgrep-search 1.1.1. All 16 catalog tests, recorded-source and archive verification, package validation, public-content and secret scans and exact-head CI passed. Both native marketplaces resolve the [released snapshot](https://github.com/xeonvs/xeonvs-engineering/releases/tag/v1.0.13). Both plugins are enabled in Codex and Claude Code and their installed files match the snapshot.
- [x] 2026-10-21: Completed Import tgrep-search 1.1.0 And Release Marketplace 1.0.12. [Native sync/merge PR #26](https://github.com/xeonvs/xeonvs-engineering/pull/26) imported exact source v1.1.0; [catalog release](https://github.com/xeonvs/xeonvs-engineering/releases/tag/v1.0.12) archive checksum is 5fb202fe7504afbc7d486288b976a8879b2705f28e99b3aa49feb6a56e4e1ae1. Sixteen tests, recorded-source verifier, strict Claude validation, exact-head CI, public-tree and redacted tree/all-ref secret gates passed. Engineering-workflow 0.10.0 bytes/provenance unchanged. Updated setup-python v7.0.0 and CI Python 3.15; other Actions verified current. Both native marketplaces resolve released commit ae012575baf84d8587bc59fbcfc19c19cc02014b; enabled tgrep plugins match released content, excluding only Claude-owned .in_use metadata. Checked compact closure completed; no ongoing monitor created.
- [x] 2026-10-12: Completed Import Documentation Workflow 0.10.0 And Release Marketplace 1.0.11.
- [x] 2026-09-23: Completed Import Privacy Review V2 Workflow 0.9.9.
- [x] 2026-09-23: Completed Import GPT-6 Workflow 0.9.8 And Release Marketplace 1.0.8.
- [x] 2026-09-20: Completed Marketplace Repository Audit Fix 1.0.7.
- [x] 2026-09-15: Completed Marketplace Context Discipline 1.0.6.
- [x] 2026-09-13: Completed Marketplace 1.0.5 Source Refresh.
- [x] 2026-09-13: Completed Proportional Marketplace Maintenance.
- [x] 2026-09-12: Completed Xeonvs Engineering 1.0.4 Brand And Plugin Icons.

## Completed Work

### xeonvs-engineering 1.0.1 — initial unified marketplace

- **Status:** completed
- **Release classification:** no-release closure (the artifact-bearing marketplace release is `v1.0.1`)
- **Goal:** publish one portable marketplace named `xeonvs-engineering` with
  current versioned public packages `engineering-workflow` and `tgrep-search`;
  later package updates create a Dependabot-style, review-required Draft PR.
- **Scope:** identical local-bundle catalogs for Codex and Claude Code; exact
  provenance; deterministic identity, byte, package, and public-content
  validation; sync automation; Draft review; immutable GitHub release; native
  direct-skill guidance for OpenCode and other agents.
- **1.0.1 release source inputs:** `engineering-workflow` **0.9.1** from
  `xeonvs/codex-engineering-workflow` immutable annotated tag `v0.9.1` at
  `80c6a39eab44f9a78f492adb91811b447da6c73d`. `tgrep-search` **1.0.1** comes
  from immutable release tag `v1.0.1` at
  `e316614144d14efb7bdf63f49ff820a12bdedc84`.
- **Non-goals:** alter either upstream repository; import arbitrary unversioned
  changes; include binaries, installers, hooks, MCP servers, telemetry,
  credentials, local indexes, or a separate OpenCode marketplace.
- **Security boundary:** automation treats upstream contents as untrusted data,
  accepts only configured public repositories and source policies, imports only
  a named bundle after manifest/version validation, and opens one Draft PR. It
  never merges, tags, publishes, or changes an installed skill.

| ID | State | Work and acceptance evidence |
| --- | --- | --- |
| XM-01 | done | Initial public catalog repository exists. |
| XM-02 | done | Codex/Claude catalogs, verified bundles, provenance, hygiene checks, and source-byte parity exist; stale `engineering-workflow` 0.8.2 import was corrected to 0.9.1. |
| XM-03 | done | PR #2 was reviewed and hosted CI passed. PR #3 added portable cache exclusions and a release-time archive assertion; signed immutable catalog release [`v1.0.1`](https://github.com/xeonvs/xeonvs-engineering/releases/tag/v1.0.1) was published with a clean archive. |
| XM-04 | done | Codex registered the catalog from `v1.0.1`, installed and discovered `tgrep-search@xeonvs-engineering` version `1.0.1`, and read it back enabled. The superseded direct local skill was then removed after the marketplace-managed installation was read back; no other agent installation changed. |
| XM-05 | done | The bounded weekday/manual sync workflow is merged and validated. It detects eligible newer versioned packages and can create or refresh exactly one review-required Draft PR; it never merges, tags, publishes, or changes an installed skill. |

## Completion

Completed on 2026-09-09. Marketplace release [`v1.0.1`](https://github.com/xeonvs/xeonvs-engineering/releases/tag/v1.0.1) contains only intended source assets and checksummed bundles; at that release boundary both catalogs resolved the verified packages recorded above. The sync workflow remains review-only and can produce one Draft PR for a newer eligible source package. Codex installed and discovered enabled `tgrep-search@xeonvs-engineering` `1.0.1`; the superseded direct local skill was removed after managed-install readback, and no unrelated agent installation changed.

This is a documentation and closure record only. It changes no shipped plugin bundle, provenance, or marketplace artifact contract, so it does not create a new marketplace release.
