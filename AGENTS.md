# Agent Instructions

This repository is a public catalog only. It contains self-contained, immutable plugin bundles released by their own repositories; it does not own their runtime source.

Use `PLANS.md` as active execution state. Keep the catalog limited to metadata, documented provenance, and byte-verified copies of released plugin bundles. Do not add credentials, local paths, private repository references, generated indexes, automatic installation behavior, hooks, MCP servers, or unrelated code.

## Planning

Use a concise entry in `PLANS.md` for bounded changes. Read-only work needs no entry. Reassess on scope changes. Before dependent edits or a likely pause, confirm that the record preserves exact requirements, constraints, ordered obligations and the next action. Replace superseded decisions when requirements change and distinguish requested, implemented, verified and user-accepted state. On recovery reconcile with primary evidence before repeating any action.

For an explicit full-plan mandate, an approved plan, scaffolding, workflow migration, approved documentation restructuring, publication or high risk, materialize a complete schema v2 plan as the first write on that route. Retain an existing formal plan for this task. Run the workflow's `plan_lifecycle.py check --require-active --repo-root .` and confirm semantic coverage before implementation. Close formal plans through the lifecycle after verification. Reconcile concise entries in place.

## Maintainer workflow

- For delegation, context recovery, or large transient output, load the installed
  `engineering-workflow` orchestration and planning references. Keep intent,
  decisions, integration state, blockers, and the next action with the root;
  place detailed durable knowledge in `PLANS.md` or its repository owner. Give
  workers bounded self-contained inputs and require compact findings, checks,
  blockers, and accessible evidence paths. Read raw logs only for a concrete
  unresolved question.
- For sync-policy or validator changes, inspect the matching script and tests;
  for catalog imports, inspect provenance and the exact generated bundle diff;
  for documentation-only changes, inspect affected instructions and links.
  Do not load every maintainer source for a narrow question.
- Known local fixture tests are authorized when the request includes
  implementation. Select an affected suite while iterating. For final catalog
  or code changes, run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover
  -s tests -v`, `python3 scripts/validate_catalog.py`, and
  `python3 scripts/sync_upstreams.py --verify-recorded`. The last check fetches
  recorded public upstream revisions. Do not run the full suite again solely
  for a documentation-only update; preserve applicable package evidence.
- Reuse current evidence when inputs are unchanged. Do not repeat expensive
  checks merely because a later step or handoff occurred.
- A PR-only task ends after local validation, diff review, PR creation, and
  readback of its URL, base, and head. It does
  not imply CI polling, approval, merge, release, or local skill installation;
  those are separate explicitly authorized actions.
