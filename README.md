# Xeonvs Engineering Marketplace

<p align="center">
  <img src="assets/logo.svg" alt="Xeonvs Engineering" width="160">
</p>

A public, curated marketplace of independently versioned engineering plugins
maintained by [xeonvs](https://github.com/xeonvs). It is a portable catalog for
Codex and Claude Code: each catalog entry points to the same self-contained,
reviewed local bundle held in this repository.

## Available plugins

<!-- BEGIN GENERATED PLUGIN VERSIONS -->
| Plugin | Version | Purpose | Canonical source |
| --- | --- | --- | --- |
| [`engineering-workflow`](plugins/engineering-workflow/) | 0.11.1 | Audit, plan, migrate, validate, and maintain repository engineering workflows. | [`xeonvs/codex-engineering-workflow`](https://github.com/xeonvs/codex-engineering-workflow) |
| [`tgrep-search`](plugins/tgrep-search/) | 1.1.1 | Search local source trees efficiently with the tgrep trigram index. | [`xeonvs/tgrep-search`](https://github.com/xeonvs/tgrep-search) |
<!-- END GENERATED PLUGIN VERSIONS -->

## Install

```bash
# Codex
codex plugin marketplace add xeonvs/xeonvs-engineering
codex plugin add engineering-workflow@xeonvs-engineering
codex plugin add tgrep-search@xeonvs-engineering

# Claude Code
claude plugin marketplace add xeonvs/xeonvs-engineering
claude plugin install engineering-workflow@xeonvs-engineering
claude plugin install tgrep-search@xeonvs-engineering
```

Both packages are optional and may be installed independently. Existing direct
installations of `engineering-workflow` remain supported; this marketplace does
not replace or restructure its mature source repository.

For OpenCode, copy the complete skill directory from the upstream repository
or a catalog bundle into `.opencode/skills`, `.agents/skills`, or
`.claude/skills`. See [OpenCode skill discovery](https://opencode.ai/docs/skills/#discovery)
for project and global locations. For other agents, use their documented
skill discovery paths.

## Trust and updates

`PROVENANCE.json` records each bundle's source policy, resolved immutable commit,
source path, and deterministic bundle digest. Imports accept only the latest
stable annotated SemVer tag of an allowlisted source. Both clients install the
bundled files from the catalog revision they resolve. The recorded upstream
commit identifies the exact source of those files.

Upstream source changes must first be merged and released as an annotated tag;
catalog synchronization imports only that released tag. Do not invent future
provenance or hand-edit vendored bundles. After source releases exist, the
scheduled or explicitly requested synchronizer produces the byte-verified
update and its review-required PR. Preparing a source PR does not require
waiting for its release or starting a synchronization run.

`python3 scripts/validate_catalog.py` validates catalog identity, plugin
manifests, local bundle checksums, and public-content hygiene. CI also runs
`python3 scripts/sync_upstreams.py --verify-recorded` to prove that the
vendored bytes still match their immutable recorded source commits.

A Claude plugin manifest can declare `icon` using the same packaged PNG as
the Codex logo. Anthropic's directory uses this field for its listings, and
Claude Code ignores it at load time. See the
[plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference#directory-listing-fields).

On weekdays, **Synchronize upstream plugins** detects a newer eligible stable
tag, imports its real bundle and provenance, and creates or updates one Draft
PR. The PR is deliberately review-required: automation never merges, tags, or
publishes a marketplace release. Its PR branch is bot-owned and is refreshed
from `main` with a SHA-pinned force-with-lease, so it never incorporates an
unreviewed predecessor. Run the workflow manually to request a focused
synchronization.
