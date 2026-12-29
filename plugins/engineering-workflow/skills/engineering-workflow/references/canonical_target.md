# Canonical Target

The workflow layer uses one clear owner per concern and does not absorb repository-specific domain documentation.

## Canonical Files

- `AGENTS.md`: short trigger/path router to canonical owners and required guards
- `PLANS.md`: designated task-state owner in scaffolded targets. Follow `planning_and_backlog.md` for concise tracking and for schema-v2 active plans, traceability, reconciliation, and checked closure when full planning applies.
- `docs/engineering/project_principles.md`: durable cross-cutting engineering rules and ownership boundaries
- `docs/codex/TASKS_BACKLOG.md`: future or inactive work with activation and exit criteria
- `docs/codex/AGENT_EXECUTION_PITFALLS.md`: non-normative incident classes, causes, owner/route/guard links, evidence, and retirement
- `docs/codex/ENGINEERING_WORKFLOW_STATE.yaml`: explicit migration/version/ownership state for listed paths only, including the optional plan-archive graph and atomic active-plan state owned by `planning_and_backlog.md`
- managed navigation indexes: `docs/README.md`, `docs/codex/README.md`, `docs/engineering/README.md`, and lazily created archive indexes
- optional `documentation_roots`, `documentation_indexes`, `adopted_change_ids`, and `adoption_evidence` in the state manifest: explicit discovery/index configuration and verified release adoption bound to local instruction/writing owners; no broad directory ownership

## Optional Files

- `docs/codex/agent_practices_adoption.md`: one-time adoption note for a mature repository
- `docs/codex/exec_plan_migration_note.md`: mapping when old plan topology remains historical
- `.codex/config.toml` and `.codex/agents/*.toml`: optional Codex configuration and runtime profiles with explicit authorization
- `.claude/agents/workflow-{utility,explorer,reviewer}.md`: optional project agents with separate explicit authorization

## Ownership

- `managed`: state manifest, manifest-listed path, or explicit managed section
- `shared`: exact canonical workflow/config path that may contain repository-owned content
- `protected`: domain, product, architecture, QA, security, release, or operational documentation
- `external_source_of_truth`: repository overview or external tracker/document owner
- `historical`: explicitly supported plan/backlog archive path
- `unknown`: ownership is not proven and remains protected

Do not infer ownership from broad directory prefixes. A file under `docs/codex/` or `docs/engineering/` is not managed merely because of its directory.

## Outside The Workflow Layer

- domain semantics and product policy
- architecture manuals
- release, launch, operational, QA, and security runbooks or policy
- benchmark artifacts
- external tracker records
- unrelated archived research

Route those sources from `AGENTS.md` when useful; do not rewrite, absorb, or restate them without explicit authorization.

For documentation maps, upkeep, existing writing owners, and exact approved restructuring use `documentation_navigation.md`. For installation policy and a target update proposal use `skill_update.md`; a newer installation alone does not authorize changing this repository.
