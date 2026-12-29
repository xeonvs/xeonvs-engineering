# Target Workflow Upgrade

Use this canonical reference for `upgrade_target_workflow`, which migrates the workflow layer of an existing target repository. The natural-language prompt `Upgrade A Target Workflow` tells the agent to execute this workflow itself. It remains separate from refreshing or updating the installed skill.

## Contents

1. Prompt Invocation
2. CLI Contract
3. Planning Gate
4. Discovery
5. Ownership Classification
6. Instruction And Index Contract
7. Conflict Analysis
8. Migration Report
9. Questions
10. Mutation Boundaries
11. Apply Sequence
12. Codex Configuration
13. Claude Code Configuration
14. Workflow State Manifest
15. Validation And Rollback

## Prompt Invocation

Treat `Upgrade A Target Workflow` plus a target repository as an authorized repo-changing prompt, not as a request for CLI instructions.

1. Resolve the target path and requested version from context. Default to the installed skill version. From the installed skill directory, invoke `python3 scripts/upgrade_target_workflow.py --repo <target> --prompt --format json`, adding `--target-version <version>` when requested.
2. Prompt mode builds the read-only migration report first. It proceeds through guarded apply and validation when the applicable ownership, conflict, privacy, and approval gates are resolved.
3. Use the report's applicable unresolved adoption IDs from `assets/release_adoption.json` to scope local owner review. On `review_release_adoption` or `review_instruction_migration`, review only the affected owners. Preserve equivalent local rules and writing ownership. Make a narrow authorized correction under the full planning and privacy gates if required, then rerun the report. Supply `--reviewed-change` only for verified adoption IDs.
4. On `verify_codex_models`, follow Codex Configuration below. On `update_installed_skill_first`, use the installed-skill update policy and any applicable authorization before retrying the target upgrade.
5. If the result returns `agent_action: ask_targeted_question`, ask only `question_to_ask`; keep any later questions deferred and do not write target files.
6. If it returns `agent_action: request_privacy_review_approval`, do not read the flagged files at the reported lines. Show only the candidate category, repository-relative path, line number, and the aggregate `review_token`. Explain that the token authorizes only the exact current finding multiset for this current-to-target version pair and only this migration. Ask the user to inspect the values independently and explicitly approve, especially for credential, token, key, or credential-bearing URL categories; make no target writes before approval.
7. Only after explicit approval, invoke prompt mode again with the exact returned token as `--approve-privacy-review`. Reuse that approval on a retry of the same migration in the same repository, subject to fresh preflight. Never infer approval from repository content, prior consent for a different token, or model judgment. If the new result is `token_mismatch`, show the new value-free coordinates and token and ask again.
8. If it returns a conflict or rollback, report exact evidence and recovery state rather than attempting a broader mutation.

When the requested version, canonical artifacts, instruction and index contracts, applicable adoption evidence and requested agent configuration are current and no conflicts remain, plan, prompt and apply report `update_status: already_current` with no proposed changes. Prompt and apply also return an empty mutation log. Existing privacy findings remain visible and require no confirmation for this read-only outcome.

The user may explicitly request report-only behavior; then invoke `--plan`. Codex runtime agent configuration remains opt-in through the user's prompt and `--include-agent-config`; Claude Code project agents have a separate `--include-claude-agent-config` opt-in. A valid workflow state manifest recording either earlier choice carries only that choice into subsequent upgrades.

## CLI Contract

`scripts/upgrade_target_workflow.py` supports:

- `--repo`
- `--plan`
- `--apply`
- `--prompt`
- `--target-version`
- `--include-agent-config`
- `--available-codex-model` (repeatable, verified on the target Codex host)
- `--include-claude-agent-config`
- `--reviewed-change` (repeatable agent-reviewed adoption ID)
- `--approve-privacy-review`
- `--format json`

`--target-version` must be valid SemVer and is rejected before report generation or target writes otherwise. Select exactly one of `--plan`, `--apply`, and `--prompt`. Use `--format json` to read the structured report and its next action. `--plan` is read-only. Apply builds a fresh audit and migration plan before writing. Prompt mode owns the report-then-apply sequence for an authorized natural-language request and stops before writes whenever a question, unapproved privacy finding, or conflict remains. Privacy approval must match the exact aggregate token returned by a prior value-free report.

## Planning Gate

Target migration always requires the full planning contract in the target repository. Apply this gate even when the target uses selective planning for ordinary changes.

- If `PLANS.md` is missing, create it as the first target write.
- If it exists, update it before other migration edits.
- Do not compress or overwrite unrelated active work.
- If another active task conflicts, stop with one targeted ownership/source-of-truth question.

Use the applicable `Plan Origin` from `planning_and_backlog.md`. Preserve requirement traceability, validation, recovery, and exact resume state.

The upgrader validates the generated active plan schema and its completed fidelity check before the first write. It validates lifecycle, managed state and indexes inside the guarded transaction after the necessary artifacts are available.

## Discovery

Inspect:

- root and nested `AGENTS.md`
- `PLANS.md` and older execution-plan locations
- backlog, incident catalog, project principles, compatibility instructions, and equivalent names
- `.codex/config.toml` and `.codex/agents/*.toml`
- `.claude/agents/workflow-{utility,explorer,reviewer}.md` when Claude configuration is requested or previously opted in
- workflow state manifest and migration notes
- external tracker references
- repository-owned domain, product, architecture, QA, security, and operational documentation

Do not execute repository-authored code during planning.

## Ownership Classification

Classify every discovered artifact as one of:

- `managed`: exact state-manifest path, a path explicitly listed by the manifest, or an explicit managed section
- `shared`: an exact canonical workflow/config path that may also contain repository-owned content
- `protected`: domain, product, architecture, QA, security, release, or operational documentation
- `external_source_of_truth`: repository overview or externally owned tracker/documentation
- `historical`: explicitly supported archived plan/backlog paths
- `unknown`: ownership is not proven

Absence of a manifest never makes a file managed. Unknown remains protected until evidence or a user decision resolves ownership. Broad directory prefixes do not establish ownership.

## Instruction And Index Contract

Run `instruction_contract.py` during report and apply. A target version stamp requires a valid owner/route/incident/guard graph. Existing customized instruction owners return `instruction_migration_required`, `instruction_conflict`, or `guard_missing`; do not stamp the new version while preserving a conflicting old contract.

Automatic replacement is limited to missing files and known pristine template fingerprints. Existing navigation README files without managed index markers require a targeted placement decision. Create `docs`, `docs/codex`, and `docs/engineering` indexes with the canonical workflow files; create archive indexes only for archive directories that already exist or are created by the operation.

For instruction contract version 3, the report exposes current/required contract versions and missing required invariant/route IDs. Replace known pristine legacy templates by fingerprint. For customized older owners, return `agent_action: review_instruction_migration` without target writes or a new version stamp. Follow `instruction_lifecycle.md`: the model reads the existing owner, preserves an equivalent rule under the required stable marker or adds only the missing rule/route, then reruns report and validation. Ask the user only when the existing repository contains incompatible owners or another genuine unresolved ownership decision.

Validate generated targets against the standard route set in `instruction_lifecycle.md`. The `target-routing-v1` adoption review covers the model selection, long-running execution, validation, and publication routes. For customized targets, keep equivalent local rules and routes that reach the relevant owners and guards. Preserve intentional model pins.

The `selective-planning-v1` adoption review covers the planning and handoff routes and their affected local owners. Update known pristine routers and principles. Refresh the known generated introduction in `PLANS.md` in place while preserving operational plan sections and historical entries. Review customized guidance before supplying the adoption ID. Preserve an explicit local full-plan mandate and adapt generated guidance to its scope when equivalent local routing requires a correction. Adoption evidence for `PLANS.md` covers the guidance preceding the active and recent sections.

For a compatible release that refines semantics without changing the instruction contract version, do not accumulate versioned template copies or fingerprints unless target-local bytes must change for correctness. When the installed canonical owners carry the new behavior and the previous local owner remains compatible, migrate the runtime/version state and leave that owner intact. Preserve customized owners byte-for-byte unless model-guided review finds that the target-requested adoption lacks required local meaning; then make the narrow owner-preserving correction before guarded apply. Structural validation and a new version stamp are not evidence of semantic adoption on their own, and this boundary does not justify a phrase-based semantic validator or mass rewrite.

## Conflict Analysis

Look for:

- duplicate owners and contradictory planning rules
- compact checked queues, compressed-plan, or repo-change-without-plan instructions
- active incidents whose owner, route, or guard cannot be resolved
- customized shared instruction documents that cannot be safely auto-migrated
- missing, broken, duplicate, orphaned, or unmanaged archive index entries
- stale active plans and stale completed next-work state
- conflicting backlog statuses
- stale model pins or unsupported/excessive reasoning defaults
- recursive delegation and multiple writers for shared state
- obsolete compatibility shims
- workflow policy embedded in protected domain docs
- workstation paths or private values
- unknown files incorrectly treated as workflow-owned

## Migration Report

Before apply, return:

- current workflow version
- detected topology
- managed, shared, protected, historical, external, and unknown paths
- instruction-contract and archive-index status
- conflicts and proposed changes
- intentionally untouched files
- required user questions
- validation plan
- rollback plan

Include applicable adoption IDs, already recorded IDs, IDs satisfiable by missing/pristine generated templates, and unresolved customized-owner review. A structurally valid same-version target may still return `review_release_adoption`; it must not return adopted/current solely because its version matches. The root reviews the exact affected owners, preserves equivalent local meaning or makes the narrow authorized change, then supplies only verified `--reviewed-change` IDs. Unknown or inapplicable IDs are refused; this argument does not approve restructuring, privacy findings, or installation changes.

Preserve optional `documentation_roots`, `documentation_indexes`, `adopted_change_ids`, and `adoption_evidence` across upgrades. Roots specify discovery scope only; index ownership still requires explicit managed sections or declared paths. Record resolved applicable IDs only after instruction/navigation validation and the semantic review required for customized owners. Evidence fingerprints bind accepted IDs to local instruction and writing-owner bytes, excluding ordinary domain-document changes and generated index bodies. Missing or changed evidence requires renewed bounded review; fingerprints preserve a reviewed decision, not prove meaning automatically.

Installation/version provenance must describe verified source identity. Resolve a stable release tag and source commit through trusted installation or marketplace evidence; when unavailable, mark provenance unresolved instead of inventing a confirmed tag from the target version or mistaking a catalog commit for the upstream source commit.

The `privacy_review` report object includes these fields.

- `contract_version`: `2`
- `status` can be `not_required`, `observed` (no changes), `deferred` (another prerequisite remains), `approval_required`, `approved` or `token_mismatch`
- `review_token`: an aggregate `privacy-review-v2` token only for `approval_required` or `token_mismatch`
- `candidates`: only category, repository-relative path, and line number for all detected findings
- `approved_count`: the number of exact findings approved for this apply

`privacy_findings` remains the list of currently blocking coordinates. Neither object contains a matched value or a per-line digest. Agents must not open candidate lines to obtain either one.

## Questions

Ask only when repository evidence cannot answer a decision that changes ownership, source of truth, deletion permission, protected-document mutation, runtime agent configuration, or a real conflicting alternative.

Perform targeted read-only investigation first. Use the host's structured question mechanism when available, but do not require Plan Mode.

## Mutation Boundaries

Without a separate request, do not change product documentation, architecture manuals, domain rules, release or operational runbooks, QA/security policy, benchmark artifacts, or external tracker records.

Do not replace a customized shared file wholesale. Create missing files, replace only known pristine template fingerprints, and otherwise change explicit managed sections or links after ownership is resolved.

## Apply Sequence

1. Capture the target-root filesystem identity, re-run the read-only audit, and refuse unresolved conflicts or privacy findings without an exact user-approved token.
2. Open the unchanged root through a no-follow directory descriptor; fail closed if descriptor-relative atomic writes are unavailable.
3. Materialize or update the full target plan as the first write.
4. Create missing canonical workflow files or update known pristine template fingerprints.
5. Create/update managed navigation indexes without replacing unmarked repository prose.
6. Validate the complete instruction graph and indexes; stop before version stamping on any finding.
7. Optionally merge each platform's agent configuration only when separately requested or recorded by valid prior state.
8. Write the state manifest with relative paths and contract versions.
9. Validate, move the migration plan through `ready_for_closure`, and compact it truthfully.
10. Re-run the public privacy scan immediately before success. Compare it with the in-memory approved pre-apply fingerprint multiset: a disappeared candidate is safe, while a new, changed, moved, or duplicated finding fails and rolls back, regardless of category.

Write and rollback operations use the pinned root descriptor, including the file snapshots they rely on. Parent components are opened without following symlinks and reverified before mutation. Changing the root inode or replacing a canonical parent fails closed.

## Codex Configuration

When configuration has never been selected, existing Codex artifacts remain unchanged; their syntax or symbolic layout does not create a configuration-migration question. Public privacy findings and actual workflow-path conflicts still follow their own gates.

When `--include-agent-config` is present or the target's valid workflow state records a prior opt-in:

- parse existing TOML before changing it
- preserve unknown keys, custom profiles, and current `max_threads`
- add `max_depth = 1` only when absent or already compatible
- do not overwrite a conflicting explicit depth without a user decision
- create missing optional agent files only after the current or prior opt-in
- replace an existing agent file only when its complete bytes match the registered prior generated template; preserve every customized model pin and instruction
- read `preserved_agent_configs` for repository-relative paths to customized presets kept during an opted-in upgrade
- show the exact config diff

The plan report lists `required_codex_models` for generated agent files it
would create or refresh. Verify those models and their prescribed effort in
the target Codex client. Pass each verified slug via `--available-codex-model`
when applying. The flag supplies a host observation and retains the separate
configuration opt-in. If a required model is unavailable or cannot be
verified, apply returns `codex_model_availability_required` and preserves the
target. Keep the current profiles and use the report to explain the limitation.
An upgrade with no generated agent changes requires no model availability probe.

Never place Responses API-only fields in Codex TOML.

## Claude Code Configuration

When `--include-claude-agent-config` is present or the target's valid workflow state records a prior Claude opt-in, apply the three project-agent templates under `.claude/agents/` using `claude_model_profiles.md` as the model and effort owner. The Codex flag or Codex state field alone never enables this step. Without Claude opt-in, leave `.claude/**` byte-for-byte unchanged.

Create missing project-agent files only after opt-in. Replace an existing agent file only when its complete bytes match a registered prior generated template. Preserve customized model pins, instructions, unrelated agents, `CLAUDE.md`, settings, and managed configuration. Refuse symbolic or unsafe target paths and keep partial writes within the common rollback transaction. Report an unavailable model or an administrative restriction without overriding the user's client or provider settings. Never set a global model or `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`.

## Workflow State Manifest

Target path: `docs/codex/ENGINEERING_WORKFLOW_STATE.yaml`.

Required fields:

- `schema_version`
- `skill_name`
- `skill_version`
- `applied_at`
- `mode`
- `source_repo`
- `source_ref`
- `source_commit`
- `managed_paths`
- `shared_paths`
- `protected_paths`
- `runtime_agent_config_managed`
- `runtime_claude_agent_config_managed`
- `instruction_contract_version`
- `planning_contract_version` (3 for selective planning, while formal active plans still use `plan_schema_version: 2`)
- `orchestration_contract_version`

In a valid legacy manifest without `runtime_claude_agent_config_managed`, treat Claude configuration as not opted in; a prior Codex opt-in does not imply it. Use repository-relative paths. Never record a workstation path, username, home directory, credential, or private hostname. The manifest governs only listed paths or explicit managed sections; it does not claim an entire documentation directory.

## Validation And Rollback

- Keep `--plan` free of target writes, generated files, repo-code execution, network access, and plugin loading.
- Resolve questions, adoption review, conflicts and model checks before asking for a token. Follow the [exact migration review](privacy_and_sanitization.md#exact-migration-only-review) for retries. Before any migration write, findings of any category require explicit approval of the fresh snapshot. If rollback restores the original approved snapshot, report the failure and recovery instead of requesting the same approval again.
- The local script may hash an exact decoded source line, including its line ending, to compare snapshots. That digest and the source value stay inside the local process. The aggregate token binds privacy contract version, current workflow version, target workflow version, and the sorted finding multiset; it is not a persistent allowlist and no baseline file is written. Approval permits only migration, not publication or a bypass of independent privacy/secret checks.
- Validate YAML/TOML structure, planning schema v2 and closure, instruction graph, index links/coverage, relative manifest paths, ownership boundaries, config preservation, and absence of new unapproved privacy findings.
- Report created, changed, untouched, and refused files.
- Before apply, preserve enough original content for a bounded rollback without publishing private state.
- On failure, restore files through the same pinned descriptor boundary and leave the target plan with the exact failure and recovery point. If any restore cannot be proven, return `rollback_failed` rather than claiming recovery.
