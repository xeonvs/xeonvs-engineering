# Model Profiles

Use this file only in Codex as the single canonical owner of current concrete model mappings. Keep task-shape policy in `agent_orchestration.md`; Claude Code follows native model and effort selection in `platform_compatibility.md`.

Choose a model only after the task-shape route calls for semantic work. Deterministic command execution, test runs, polling, and status aggregation use tools or scripts without creating a model worker.

## Source Snapshot

Verified on 2026-12-17 against [Codex model selection](https://learn.chatgpt.com/docs/models), [long-running work](https://learn.chatgpt.com/docs/long-running-work), [Codex subagent configuration](https://learn.chatgpt.com/docs/agent-configuration/subagents), and the API model cards for [Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and [Luna](https://developers.openai.com/api/docs/models/gpt-6-luna).

Revalidate this mapping when supported Codex models or reasoning levels change.

## Capability Mapping

### `utility`

- model: `gpt-6-luna`
- `model_reasoning_effort`: `low`
- task scope: read-only
- allow `none` only when the selected model supports it, the task needs almost no reasoning, and regression tests or evaluation preserve quality
- forbid `high`, `xhigh`, `max`, `ultra`, and pro mode by default

### `explorer`

- model: `gpt-6.2-sol`
- `model_reasoning_effort`: `medium`
- task scope: read-only
- use bounded path scope and distilled evidence

### `standard`

- model: `gpt-6.2-sol`
- `model_reasoning_effort`: `medium`
- use the minimum sandbox needed by the bounded work

### `review`

- model: `gpt-6.2-sol`
- `model_reasoning_effort`: `medium`
- normally scope the review to read-only work
- use `high` on Sol when review complexity warrants it. Use the exceptional route when review needs a different model.

### `exceptional_quality`

- choose `gpt-6.3-astra` with `high` effort for unusually difficult, high-consequence semantic work if the active client supports that setting and the user selects it or consents to the escalation
- compare higher fixed effort with the ordinary profile on representative cases when the error cost warrants the extra work

When proposing Astra, explain the concrete risk or quality gap and obtain consent before selecting it. An explicit selection already covers its stated scope. Apply the normal worker profiles to separately delegated work unless the user chose Astra for those workers too. A saved profile change requires authorization for that configuration change.

## Availability And Migration

Resolve both model and effort against the active Codex client, plan, and workspace policy, including any user exclusions. Check effective settings before delegation because a custom agent file can override spawn settings. Preserve supported user pins and the effective supported effort. When the destination lacks `none` or an older profile used `minimal`, use `low` if supported and compare representative tasks.

Use the ordinary profile if the exceptional model is unavailable and the user authorized that route. For an unavailable ordinary role, keep the work with the root when the current permitted model can perform it, or report the unavailable capability. Stock recommendations stay with Sol and Luna for ordinary roles. A user exclusion applies at its stated scope, including to all family variants for a family exclusion and to compatibility choices and inherited worker models. Retain existing custom pins that remain supported and permitted.

## Persistent, Ultra, And API Modes

Persistent mode on a supported Codex client is a separate opt-in for sustained, multi-stage work. It fixes the reasoning effort while active and can use substantially more tokens. Use the native control as documented for the active client and apply the completion and authorization rules in [Agent Orchestration](agent_orchestration.md#monitoring-and-long-running-work).

Ultra uses subagents in parallel. Consider it only for independently delegable work under the normal fan-out, ownership, and permission rules. Max increases fixed reasoning effort. Treat both as separate choices for a supported model/client.

The Responses API separately supports Astra fixed efforts from `low` through `max` and persistent reasoning with effort omitted. Keep Responses reasoning and tool options in the API integration. Use only supported native Codex fields in custom-agent TOML.

## Maintenance Rules

- Keep concrete model slugs out of `agent_orchestration.md` and other runtime references.
- Optional custom-agent templates may repeat the concrete slug they instantiate.
- These recommendations apply to optional project profiles and authorized task-local worker selection. Preserve the user's global model settings.
- Verify that the client exposes each chosen model before writing optional configuration. If a desired model is unavailable, retain the existing file and report the limitation.
- Treat reasoning and model selection as evaluation decisions, not status symbols.
- Preserve an existing profile when current repository evidence shows it is intentional and supported.
