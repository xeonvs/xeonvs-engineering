# Planning And Backlog

Use this canonical reference for planning, task-state recovery, `PLANS.md`, `docs/codex/TASKS_BACKLOG.md`, and plan/backlog archives.

Stable contract markers:

- `plan_schema_version: 2`
- `planning_contract_version: 3`
- `repo_change_plan: proportional`
- `plan_mode_exit_materialization: required`
- `direct_execution_materialization: required`
- `compressed_active_plan: forbidden`
- `closure_transition: checked`
- `archive_indexing: atomic`
- `archive_ownership: explicit_or_default`
- `active_plan_state: atomic`

## Contents

1. Planning Boundary
2. Materialization Gates
3. Requirement And Queue State
4. Full Active Plan Schema
5. Current Operational State
6. Evidence And Durable Knowledge
7. Continuity And Recovery Reconciliation
8. Closure State Machine
9. Compact And Archive Dispositions
10. Index Policy
11. Backlog Lifecycle
12. Failure And Recovery

## Planning Boundary

Keep read-only work read-only. Before making changes, resolve local planning, task ownership, and closure rules in the repository instructions and their linked owners. A required full plan takes precedence over a lightweight entry. Reassess when scope or risk changes.

- **Direct work.** For a bounded reversible change with no prescribed owner or continuity need, inspect affected state, implement, review, and verify. No durable plan or lifecycle check is required.
- **Concise tracking.** If the repository designates a task-state owner, use it for all changes, including small edits. Naming `PLANS.md` or another owner does not alone require schema v2, lifecycle checks, or an archive. Follow the local format and closure policy. When ordered obligations or a likely pause make continuity material, record them before the dependent edit. Preserve exact inputs and acceptance criteria, material constraints, uncompleted obligations, and the next safe action. Confirm that the saved text is sufficient to continue. Only if continuity requires a record and there is no designated owner, keep a short protected task-owned note and reconcile it at delivery.
- **Full planning.** Use a complete active `PLANS.md` plan when explicitly required by the repository or user, when executing a user-approved plan, and for scaffolding, workflow migration, approved documentation restructuring, publication, and high-risk work. Keep an existing active formal plan for this task through recovery and closure. An active plan for different work cannot satisfy this task's requirement.

Plan Mode is one possible plan source, not a prerequisite. On the full route, materialize the approved plan, or derive the same full schema under direct execution, as the first repository write on that route. This applies before editing implementation, configuration, tests, templates, generated artifacts, repository metadata, or documentation. Preserve every outcome, constraint, source, decision, rejected alternative, validation requirement, risk, recovery path, and exact resume point.

## Materialization Gates

Record exactly one `Plan Origin`: `plan_mode_approved`, `direct_execution`, `resumed`, `backlog_promotion`, or `external_handoff`.

On the full route before implementation, use `assets/templates/PLANS.md.tmpl`:

1. Assign stable `REQ-###` identifiers to requested outcomes.
2. Map each requirement to one or more ordered `WQ-##` items.
3. Map acceptance criteria to verification.
4. Complete the Plan Fidelity Check.
5. Set `Resume Point` to the first safe unfinished item.
6. From the installed skill directory, run `python3 scripts/plan_lifecycle.py check --require-active --repo-root <target>`. Confirm that the recognized active plan covers the current task's requirements and queue. The check validates structure and managed state. Confirm semantic coverage separately and correct either kind of mismatch before implementation.

Compacting is a completed-work disposition. Keep the full schema and checks where the full route applies.

## Requirement And Queue State

Plan status is one of `active`, `blocked`, `ready_for_closure`, or `done`.

Requirement and queue status is one of `pending`, `in_progress`, `blocked`, `done`, or `out_of_scope`. `out_of_scope` requires a recorded user decision or higher-priority boundary. Values such as `resolved_for_release_handoff`, `almost_done`, or prose aliases are invalid because they hide unfinished work.

The first non-terminal queue item is the current item. The Resume Point names it and its next safe action. A blocked plan records the condition, owner, attempted recovery, and next safe diagnostic action.

## Current Operational State

Maintain mutable operational sections as part of useful work, not through a separate periodic plan-maintenance loop. When a verified fact changes a requirement, decision, queue item, blocker, evidence boundary, recovery step, or resume prerequisite, update the affected existing section before a dependent action and before an explicit handoff. Do not postpone critical state in expectation of a guaranteed warning before automatic compaction or failure. Batch closely related changes from one semantic stage into one local plan edit when that remains safe. If nothing material changed, do not rewrite the plan, touch `Last Updated`, add a record that everything is still aligned, or run a semantic sweep merely to look for possibly stale lines.

A new verified fact supersedes an older statement only for the same subject and applicable scope, content, and environment. Recency does not increase authority or resolve a contradiction by itself. Preserve requirements, constraints, user and locked decisions with necessary rationale, useful negative findings, current queue and blockers, applicable validation evidence and provenance, recovery, and the exact resume point.

When a requirement changes, replace the superseded operational decision in the existing task owner before the dependent edit. Keep the exact new text, values, or interfaces needed to resume, associated constraints and acceptance criteria, and whether the edit is still pending. Distinguish the requested outcome, observed implementation, applicable verification, and any recorded user acceptance. Record acceptance only when it is evidenced. This distinction adds no approval gate unless the task or a governing rule requires one.

After exploration, retain the conclusion and the evidence or rationale needed to use, review, or recover it; do not preserve every discarded hypothesis or the whole tool trajectory unless that history is itself required evidence. Keep historical evidence historical rather than rewriting it as current state, and do not create another mandatory archive for history that has no continuing decision, recovery, or audit value. Update a changed fact in its existing owner instead of copying it into a second operational history. Reuse requirement and queue identifiers and links instead of restating the same result in several long sections.

Native memory, session summaries, and task lists can supplement the applicable task-state record and verified evidence. Preserve applicable host facilities and user-owned history without adding a mirror or comparison entry after every step.

## Evidence And Durable Knowledge

Keep the root conversation context as a working representation of the task, not as its only durable memory. It should contain the current intent, accepted decisions, implementation and integration state, unresolved blockers, and the next safe action needed for model judgment.

Treat raw command output, search matches, temporary stack traces, intermediate diagnostics, and large test logs as transient evidence. They may be summarized, stored outside the root context, or reread when needed. Before discarding or shortening them, preserve any required failure evidence, result provenance, and the conclusion needed to verify or recover the task.

Bound output before it enters root context: prefer status summaries, diff statistics, selected hunks, or focused log queries while the complete source remains available in the repository or a protected artifact. If transport truncates, identify and read only the missing task-relevant portion instead of replaying the whole output.

Treat user constraints, accepted decisions, architectural invariants, important verified facts, current implementation state, unresolved blockers, and ordered remaining work as durable knowledge. Record a material change before dependent work in its existing owner: task state and links in the designated task owner, architectural rationale in the repository's architecture owner, and specialized operational or validation facts in their appropriate durable artifact. Do not copy the same rule or fact into several owners.

Do not create a repository artifact merely to retain every transient observation. Use a protected task-owned artifact when output volume, privacy, recovery, or an explicit evidence requirement justifies it, and link or summarize only the portion needed by the plan and current model decision.

## Full Active Plan Schema

Every full active plan contains:

- `Goal`;
- `Plan Origin`;
- `Requested Scope`;
- `Requirement Traceability`;
- `Explicit Non-Goals`;
- `Constraints`;
- `Inputs And Sources`;
- `User Decisions And Answers`;
- `Completed Baseline State`;
- `Current Work Queue`;
- `Locked Decisions`;
- `Verification`;
- `Latest Validation Results`;
- `Risks And Recovery`;
- `Resume Point`;
- `Plan Fidelity Check`;
- `Reconciliation Check`;
- `Closure Gate`;
- `Post-Close Delivery`;
- `Handoff Notes`.

The plan must allow another agent to resume without reconstructing scope or decisions from chat or memory.

## Continuity And Recovery Reconciliation

For a full plan, the fidelity check confirms complete requirements, sources, decisions, queue coverage, validation coverage, compatible non-goals, and an exact resume point. Implementation stops while any fidelity condition is unchecked.

During continuous work by the same root with the current task context available, an ordinary milestone or subagent return requires reconciling the result and only the affected requirements, queue, validation, risks, and resume state. The event alone does not require rereading the entire plan, backlog, indexes, instruction owners, and evidence, or repeating the repository audit. A subagent return does not transfer task or plan ownership to a new root.

After actual context compaction that lost material task context, an interruption with uncertain outcome, a new session, or handoff to another root, inspect current repository state and relevant durable artifacts before changing code. Read the current full active plan for the task when it exists and preserve its schema and pending obligations. Otherwise, use the designated concise entry or the existing protected continuity note. Reconcile the latest request with observed results. Recover the current state and first safe action; do not reconstruct the complete chat or execution trajectory or repeat closed research by default. Consult focused transient logs only when those sources leave a concrete uncertainty. Long-lived chat or global memory alone does not prove that the current task context is intact.

Changed requirements, material repository or external drift, concurrent edits, unavailable context, or an operation with uncertain terminal state expands reconciliation only as needed to resolve that uncertainty. An unchanged `HEAD` does not prove dirty content or an external system is unchanged. Verify terminal evidence before retrying and never repeat a side-effecting action blindly.

The complete initial Plan Fidelity Check remains required. It is not reset after every step: recheck affected conditions when their requirements, decisions, queue mapping, validation basis, risks, or resume basis change, and check the complete final state again at truthful closure.

Completed sections must not retain stale next-work, resume, current-milestone, active-blocker, or open-status wording. Represent real remaining work as a non-terminal requirement, backlog item, external issue, or explicit Post-Close Delivery boundary.

## Closure State Machine

For a full plan, satisfy any local delivery prerequisites before lifecycle closure. From the installed skill directory, run `python3 scripts/plan_lifecycle.py check --repo-root <target>` before closure. Use `python3 scripts/plan_lifecycle.py close --repo-root <target> --disposition compact` for compact closure, or select `archive` when the plan should be retained. The lifecycle command updates the active plan and the associated state.

The valid path is:

`active|blocked → active → ready_for_closure → done`

`ready_for_closure` requires:

- all in-scope requirements and queue items are `done` or justified `out_of_scope`;
- applicable validation evidence exists for the final content under `validation_safety.md`; an evidence date is provenance, not a proxy for the version of every checked input;
- Plan Fidelity, Reconciliation, and Closure Gate contain no unchecked conditions;
- omissions, review feedback, backlog, and index state agree;
- Resume Point says no unfinished in-scope work;
- Post-Close Delivery truthfully classifies requested commit, push, CI, or release work as completed or out of scope.

The close command changes the archived copy to `Status: done`. An archived v2 plan may not contain an actionable Resume Point. Schema-v1 archives remain historical and are indexed as legacy; do not rewrite them merely to satisfy v2.

## Compact And Archive Dispositions

`compact` is the default. Replace the active plan with one durable `Recently Completed` entry and keep at most ten entries unless repository policy says otherwise.

Use `archive` only when rationale, decision history, recovery design, validation evidence, or explicit retention has future value. Store it at `docs/archive/plans/YYYY-MM-DD-<slug>.md`. The archive operation and all index/root-plan changes are one transaction.

Write relative Markdown destinations from the location of the root `PLANS.md`. During archive closure the lifecycle recalculates those paths only in the archived copy, using the actual archive directory. This includes links in earlier completion entries, inline images and reference definitions. Labels, titles, fragments, external URLs, code examples and the root plan keep their original meaning. Use the navigation check on the new archive and review unsupported syntax separately. Compact closure leaves destinations untouched.

Post-close delivery does not masquerade as unfinished implementation. If a later external result invalidates the closed outcome, create or reopen a corrective active plan rather than rewriting historical evidence.

## Index Policy

Every documentation directory created by the skill receives a navigation-only README in the same transaction:

- `docs/README.md`;
- `docs/codex/README.md`;
- `docs/engineering/README.md`;
- `docs/archive/README.md`;
- `docs/archive/plans/README.md`;
- `docs/archive/backlog/README.md`.

Create archive directories lazily when their first record is retained. Do not create empty archive trees only to hold indexes. Managed index content is bounded by `<!-- engineering-workflow:index:start -->` and `<!-- engineering-workflow:index:end -->`. Preserve text outside those markers; an existing unmarked README requires a migration decision rather than replacement.

Each archive record appears exactly once in its category index, every link resolves, and the archive root links every existing category. Existing `docs/exec-plans` remains protected unless explicit ownership says otherwise.

The optional workflow-state archive contract is all-or-nothing: `plan_archive_path` names the plan archive directory, `plan_archive_indexes` lists its managed index graph from the leaf archive index to each parent navigation index, and `active_plan` is `PLANS.md` while an active plan exists or `null` after closure. New state manifests declare the canonical `docs/archive/plans` graph. Legacy manifests with none of these keys retain that canonical default; a partial, conflicting, unsafe, symbolic, or unmanaged declaration fails closed. Never infer a custom archive owner from a directory name or a broad path classification.

When the explicit graph is present, start or resume a formal plan by setting `active_plan: PLANS.md`. Concise tracking does not claim that formal state. Compact or archive closure updates root plan state and clears `active_plan` in the same atomic transaction. Archive closure also writes the completed plan to the declared directory and updates every declared managed index without creating a competing default archive tree. A missing declared index may be created only when that exact path is listed in `managed_paths`; existing text outside managed index markers remains repository-owned.

## Backlog Lifecycle

Use `docs/codex/TASKS_BACKLOG.md` only for inactive future work. A backlog item has an activation trigger, next safe action, and exit criterion. On activation, mark it promoted and link the current task entry or full plan required by the planning route. After closure, remove it by default when durable information exists elsewhere; archive only future-useful rationale or explicit history.

## Failure And Recovery

Plan closure prepares all resulting bytes before mutation, refuses symbolic or escaping paths, writes through same-directory temporary files, and restores original bytes if any write fails. It never overwrites an existing archive path.

On closure failure, keep the active plan truthful and report the exact failed transition. On a later external failure, start corrective work from current evidence rather than mutating the archived record.
