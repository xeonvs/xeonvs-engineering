# Execution Plans

plan_schema_version: 2

Use this file for active, blocked, ready-for-closure, or recently completed execution work. The canonical lifecycle is the installed `engineering-workflow` planning reference.

## Recently Completed

- [x] 2026-12-29: Released [marketplace 1.0.17](https://github.com/xeonvs/xeonvs-engineering/releases/tag/v1.0.17) after [sync PR #36](https://github.com/xeonvs/xeonvs-engineering/pull/36) imported verified engineering-workflow 0.13.0 and tgrep-search 1.3.0 bundles. Verified enabled installations and matching plugin bytes in Codex and Claude Code.
- [x] 2026-12-17: Completed marketplace 1.0.16. [Sync PR #33](https://github.com/xeonvs/xeonvs-engineering/pull/33) imported workflow 0.12.1 unchanged and retained tgrep-search 1.2.0. All 16 tests, provenance, security, CI and release checksum passed. The archive matches the tag. Codex and Claude Code enabled the byte-identical workflow plugin.
- [x] 2026-12-17: Completed Marketplace 1.0.15. [Sync PR #31](https://github.com/xeonvs/xeonvs-engineering/pull/31) imported workflow 0.12.0 and tgrep-search 1.2.0 byte-for-byte. All 16 tests, CI, provenance, security, archive checksum and installed comparisons passed. Both clients enabled both plugins. Claude Code 2.1.345 showed the text card without plugin errors. Its directory check accepted the packaged logos. GitHub accepted log cleanup for 137 older runs.
- [x] 2026-11-17: Completed Verified Plugin Import And Marketplace 1.0.13. [Native sync and PR #28](https://github.com/xeonvs/xeonvs-engineering/pull/28) imported the exact source release trees for engineering-workflow 0.11.0 and tgrep-search 1.1.1. All 16 catalog tests, recorded-source and archive verification, package validation, public-content and secret scans and exact-head CI passed. Both native marketplaces resolve the [released snapshot](https://github.com/xeonvs/xeonvs-engineering/releases/tag/v1.0.13). Both plugins are enabled in Codex and Claude Code and their installed files match the snapshot.
- [x] 2026-10-21: Completed Import tgrep-search 1.1.0 And Release Marketplace 1.0.12. [Native sync/merge PR #26](https://github.com/xeonvs/xeonvs-engineering/pull/26) imported exact source v1.1.0; [catalog release](https://github.com/xeonvs/xeonvs-engineering/releases/tag/v1.0.12) archive checksum is 5fb202fe7504afbc7d486288b976a8879b2705f28e99b3aa49feb6a56e4e1ae1. Sixteen tests, recorded-source verifier, strict Claude validation, exact-head CI, public-tree and redacted tree/all-ref secret gates passed. Engineering-workflow 0.10.0 bytes/provenance unchanged. Updated setup-python v7.0.0 and CI Python 3.15; other Actions verified current. Both native marketplaces resolve released commit ae012575baf84d8587bc59fbcfc19c19cc02014b; enabled tgrep plugins match released content, excluding only Claude-owned .in_use metadata. Checked compact closure completed; no ongoing monitor created.
- [x] 2026-10-12: Completed Import Documentation Workflow 0.10.0 And Release Marketplace 1.0.11.
- [x] 2026-09-23: Completed Import Privacy Review V2 Workflow 0.9.9.
- [x] 2026-09-23: Completed Import GPT-6 Workflow 0.9.8 And Release Marketplace 1.0.8.
- [x] 2026-09-20: Completed Marketplace Repository Audit Fix 1.0.7.
- [x] 2026-09-15: Completed Marketplace Context Discipline 1.0.6.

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
