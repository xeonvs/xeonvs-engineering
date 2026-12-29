#!/usr/bin/env python3
from __future__ import annotations

import argparse
import difflib
import hashlib
import hmac
import json
import os
import re
import stat
import subprocess
import tomllib
import uuid
from collections import Counter
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import (
    CANONICAL_FILES,
    PRIVACY_REVIEW_CONTRACT_VERSION,
    STATE_MANIFEST_PATH,
    audit_repo,
    find_stale_completed_state,
    parse_manifest_path_list,
    parse_manifest_path_scalar,
    scan_privacy_text,
    scan_public_tree_with_fingerprints,
    validate_plan_schema,
)
from documentation_navigation import NavigationError, check_documentation, planned_documentation_index_writes
from instruction_contract import check_instruction_contract
from plan_lifecycle import (
    INDEX_END,
    INDEX_START,
    LifecycleError,
    check_explicit_archive_graph,
    check_plan_lifecycle,
    closure_issues,
    planned_explicit_index_writes,
    planned_index_writes,
    resolve_archive_layout,
)
from release_adoption import (
    SELECTIVE_PLANNING_ID,
    UPGRADE_PLAN_END,
    UPGRADE_PLAN_START,
    WRITING_OWNER_NAMES,
    assess_target_adoption,
    load_descriptor,
    plan_guidance,
    recorded_adoption_evidence,
)

SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = SKILL_ROOT / "assets" / "templates"
AGENT_TEMPLATE_ROOT = SKILL_ROOT / "assets" / "agents"
CLAUDE_AGENT_TEMPLATE_ROOT = SKILL_ROOT / "assets" / "claude_agents"
CLAUDE_AGENT_NAMES = ("workflow-utility", "workflow-explorer", "workflow-reviewer")
CANONICAL_SOURCE_REPO = "https://github.com/xeonvs/codex-engineering-workflow"
PLANNING_CONTRACT_VERSION = 3
PLAN_MARKER_START = UPGRADE_PLAN_START
PLAN_MARKER_END = UPGRADE_PLAN_END
STOCK_PLAN_HEADER = "# Execution Plans\n\nplan_schema_version: 2\n"
PRIOR_PLAN_GUIDANCE = (
    "Use a full active plan for every repository-changing task. Read-only work is exempt. "
    "Keep mutable sections current as part of useful work; do not add activity-only rewrites or a second trajectory. "
    "The canonical lifecycle contract is the installed `engineering-workflow` reference "
    "`references/planning_and_backlog.md`."
)
TARGET_VERSION_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
LEGACY_PRISTINE_HASHES = {
    "AGENTS.md": {
        # 0.12.0 and 0.12.1 generated routers, in every supported repo-map variant.
        "eda9210bec4ab9827f560ceae68b16e07a60f60ca52f8805266e99d5d88011cd",
        "5309d5e1df6d9eba0e09bb1b909bf25afb7239d87490e7bfe32e723de8c941dd",
        "64638df4069576614f81a089aa28c4e5be3298155f64bd7782ab3e926780c5d6",
        "e8f668ea569052d04d0f0e95da17bbbae7deee09ba70af1faed99f3aae147627",
        "b16ac2e89846bb30feb1221a1ab268f60e1a9312edd0042f22e81690ecb8640b",
        "337167e0767ff21ff425b3d3dd319c4c582b1c926a0b64be8cfcc0ce55f70a88",
        "998d6b735b43fce689950d5944a1ba76265e3108aa7f9f78600c9bfb374c0f6d",
        "1522a0ecbcb7c4de490a6579c7556d62f8353b12f7dda2a63a298cc83b07e736",
        # 0.10.0, 0.11.0 and 0.11.1 routers lack the model, validation and publication routes.
        "c8cff4390c9364c4dde1f98aa921292d4dcd6123d5d347fe99c0c75279ef2073",
        "1aa25498482d87b745608c4a5f62986bef5ef89a0fdffe79a007173ae4dd4ffc",
        "c76193d179615bed4d69e16d770541b0d2fb64b027c6434400058d4969cb83a1",
        "eb50f5dc7226f8f1d535b783f4b54d32a025b96f97fbb29336cc9e73ceb3a0e8",
        "6680c47663561a9adc435ae166300320707e056761cf3f4c3dcdb3fd6895d65b",
        "6ad5a8c346ab691263c7f47b49f193e5a1cdd8d083a5d5ac66d7af321eb53da9",
        "20daca35e233c223afb4306fe1132b0aafb5924ebc985b4baa0832f40b7081ed",
        "0fa0ce409751c7a2c983d452cbe69008b7d06c93737ed09bef8508df669ee1c4",
        "6acd2afe705caeb008a2716b4e6eb3cc244154eab474455d4de90cea4e396978",
        "cd2754e9246029bd8b2460f8303d0f500c0cdb4cd286d0ba0a9f575bba3ad9e5",
        "5c797e83d8a36fb4f4a9115d1831b0972b3bc9e6ac998569b052547aac5451b9",
        "71d7b5b9a5b29bc1aa01739e949aa7f99c618a943099732f7d553e127d91d757",
        # Prior rendered routes require target-local context-discipline updates.
        "1883b577319477c0ca8eb831b08f2d02d6506467327865195436a4a59d2fb6db",
        "60d59685282564c6128fac1d0f7af7315b917193bdff5ffc65cbca262fa14d12",
        "b91a2f76ed0e735bd5bb32502b5b891da002c2e047b2856e760933a7fb0c01f0",
        "45c833ff612c36521bddc67b75d91b96492f452bf7b20c5159649ab96228e6f1",
        "e1108fac31610c6152594713dc4718433cabebe9e9438ab19b3b976024249810",
        "cb5680f03322d35accd82791cd1dd13f3f555f7ae32f59106d12a2c0bde3f8db",
        "7e9a00526bfaca2ba52ada47b1b5c4841ef7fe234081a8a18f4d735b284e7850",
        "369752216cdf90a551f5ea473fcd8803667c53cf9d41e313605e80cbcba22f21",
        "a8d95f1fa60b6d1e5e2adebf26003bae3cfeb1528f375e4b2579adc25ad58024",
        "8677f495bb2c8017d3cd4e76ab87e5a4390a3d4e8d2127b8c8450c92f1fbc5b7",
        "ab74ed6dfce15e498efe3a55e8282b9b7e02e0e4aab43853dfb3caa51d567001",
        "8a13b033b75df46fa8a008528a6351d5a47c79dbc6d97db15f34ceca60aeaa03",
        "a278e6ba650f8f78b7379ab72a0f6d5c10bfedea672aed6c9e1b017c05d886da",
        "c27a53d5105daae7e45ffb078d6441f19ee4285600a0fed9df776656f13bbb12",
        "6382547ce3e2d80a07aadf5dad93dba89dbdf8ab986a14674d49f802bc857037",
        "93dc99b298ff407c9e2d33b6fc1070fbdcb0d1073f4ec8726f6713409524c3a1",
        "67da11f6ca4e95c17aa057dc4d2a52b777b6a006186d001196efcdcf44476350",
        "c1f4ce431c370b1a272f56801553113ddedbc5caa2ad958468751ec8b3fa0925",
        "9ce8b3222996e2f81c66b1223ff75b1167e2a80371847107ea62806654d8d207",
        "e44b438b46b27a75c769bbd3b65c8f75531119babeb4f03a8118a3296a23ef88",
        "783b9e342105ec7618fbd0a75baaa7c60800d8066d1cc9125ec20542428d507f",
        "80fef49bbb670fe41ab055df4a286db1e5264a46d2a9513f6c229e18f3e8e93b",
        "cc1e93e5ecf382d71c16212fcb7b94dacb604616e716f6d4d476c112e0392070",
        # Exact rendered 0.9.10 routers need the documentation/update routes.
        "51eb63a9e33b764c7bf4930f4f4b485da7fe183b50afd53c6340e7c0acf9ad73",
        "fc0bd39401db17f5cdd7b843080a1bdb12c57b65e0e9481f48b4013f8f6c8c04",
        "1ebf928a084550b82db7ee08c4b957b1ac546f080993bb844534c8172085dcfa",
        "7cf91dead93547e332ac46b72f90633f09f5c1b9aec44b5c4284d7bfa53249fc",
    },
    CANONICAL_FILES["principles"]: {
        # 0.12.0 and 0.12.1 generated planning guidance.
        "967dcb84bf2e8ba604f8e8b73e8fd24abe8ed4178311e1bb5140888e723fdff9",
        # Prior pristine local owner requires the new context-discipline meaning.
        "772fc56ebe9993be8a2d20849fc5cc314510e92729300d1f6f4be5182003970e",
        "c4ebd34d0e9606a1b3daf5bdece510cd9b3052d40469123ff086938b49904973",
        "c37b57e9c654e36c5e4269b0e9f43b736d25ba11b9894d4784c24a95c9fe47fe",
        "cb72c47c3d9d7165eaeedfcded0d222a1d558ec90440887bf8569862b307b5aa",
        "9c54b3d5b7cddee93c9de05e75035f0750527bc0e86fe985b2cda95ede9ceb9f",
        "3aecc1a616fd3e9fca15febef9199e001548d3c40e6c256bef706a37a59f8d78",
    },
    CANONICAL_FILES["pitfalls"]: {
        "87fc6d71cfef930f8198b7846628b86232e9131e966a52b49aa3f73d6b0f07c3",
        "09e5fcaca31eed41ab466df1393c49d805d2445a5e62759383551d8ed2baca5c",
    },
}

# Exact agent-template bytes shipped from 0.9.7 through 0.11.1.
PRIOR_AGENT_TEMPLATE_HASHES = {
    "utility": {
        "6a05605dffa4d4c3743393db364da474258a8fa60cf17c830c74d0469d628c6d",
        "2f32f34a8c23d66c037abd0d1466f1eebc41ee52fd5e1e422470b7fbead4c210",
        "40431d11ff23ef2a295d5f4e6a4303c99d43af79ddc052cf1003a896c2faf1ed",
    },
    "explorer": {
        "cb6babe87671c22bbf33b29d0ada42e7500ce665fba6fd99536877035897bcd7",
        "cf28d059b8bc28123a038d2f4c40fe24fe45e5623d2ee73c0e2b81f0a1d381b4",
        "d3809be66e50a4c594b865921f438c3ebfc4595529fcd5c35a14a56ac047aeb7",
    },
    "reviewer": {
        "f340a16260e15d21e595f08fe2149571873a6b184256c227fd3b5365e1d426df",
        "6182122fcec3d18b14acdabb644b750e58c5d2264d8b7a68eaf54644ef6db133",
        "e9490fb1a0857e4eb86cd71d7e6bc472336a21efb56f8b7f9b257713fc3c1b4c",
    },
}
PRIOR_CLAUDE_AGENT_TEMPLATE_HASHES = {
    "workflow-utility": {"8203a37549a6face81c6db37678752a4d237876e8cf3d269a7b606aa4709cbdb"},
    "workflow-explorer": {"74de5d3163b9239ca7ea957704b7b5bcd2f7733cf3963dc678f575b42b252f3b"},
    "workflow-reviewer": {"0bf1b825f92e4d4f88c139356e9353d6cf086aefb3e7ba63854c5e269c22d8b2"},
}


def _content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _is_pristine_legacy(relative: str, text: str) -> bool:
    return _content_hash(text) in LEGACY_PRISTINE_HASHES.get(relative, set())


def _is_pristine_prior_agent(name: str, text: str) -> bool:
    return _content_hash(text) in PRIOR_AGENT_TEMPLATE_HASHES[name]


def _codex_agent_template(name: str) -> str:
    return (AGENT_TEMPLATE_ROOT / f"{name}.toml.tmpl").read_text(encoding="utf-8")


def _is_pristine_prior_claude_agent(name: str, text: str) -> bool:
    return _content_hash(text) in PRIOR_CLAUDE_AGENT_TEMPLATE_HASHES[name]


def _agent_config_selected(root: Path, explicitly_selected: bool) -> bool:
    if explicitly_selected:
        return True
    if _first_symlink_component(root, STATE_MANIFEST_PATH):
        return False
    state = _read(root / STATE_MANIFEST_PATH)
    try:
        declared, shared_paths = parse_manifest_path_list(state, "shared_paths")
    except ValueError:
        return False
    expected = {".codex/config.toml"} | {f".codex/agents/{name}.toml" for name in ("utility", "explorer", "reviewer")}
    return (
        re.search(r"(?m)^schema_version:\s*2\s*$", state) is not None
        and re.search(r"(?m)^skill_name:\s*engineering-workflow\s*$", state) is not None
        and re.search(r"(?m)^mode:\s*upgrade_target_workflow\s*$", state) is not None
        and re.search(r"(?m)^runtime_agent_config_managed:\s*true\s*$", state) is not None
        and declared
        and expected.issubset(shared_paths)
    )


def _claude_agent_config_selected(root: Path, explicitly_selected: bool) -> bool:
    if explicitly_selected:
        return True
    if _first_symlink_component(root, STATE_MANIFEST_PATH):
        return False
    state = _read(root / STATE_MANIFEST_PATH)
    try:
        declared, shared_paths = parse_manifest_path_list(state, "shared_paths")
    except ValueError:
        return False
    expected = {f".claude/agents/{name}.md" for name in CLAUDE_AGENT_NAMES}
    return (
        re.search(r"(?m)^schema_version:\s*2\s*$", state) is not None
        and re.search(r"(?m)^skill_name:\s*engineering-workflow\s*$", state) is not None
        and re.search(r"(?m)^mode:\s*upgrade_target_workflow\s*$", state) is not None
        and re.search(r"(?m)^runtime_claude_agent_config_managed:\s*true\s*$", state) is not None
        and declared
        and expected.issubset(shared_paths)
    )


class MigrationConflict(RuntimeError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _validate_target_version(value: str) -> str:
    if not TARGET_VERSION_RE.fullmatch(value):
        raise MigrationConflict("invalid_target_version", "Target workflow version must be valid SemVer")
    return value


PrivacyFingerprint = tuple[str, str, int, str]


def _public_privacy_finding(finding: dict[str, int | str]) -> dict[str, int | str]:
    return {
        "type": finding["type"],
        "path": finding["path"],
        "line": finding["line"],
    }


def _privacy_fingerprint(finding: dict[str, int | str]) -> PrivacyFingerprint:
    return (
        str(finding["type"]),
        str(finding["path"]),
        int(finding["line"]),
        str(finding["line_sha256"]),
    )


def _privacy_review_token(
    findings: Counter[PrivacyFingerprint],
    current_workflow_version: str,
    target_version: str,
) -> str:
    canonical_findings = [list(fingerprint) for fingerprint in sorted(findings.elements())]
    payload = {
        "contract_version": PRIVACY_REVIEW_CONTRACT_VERSION,
        "current_workflow_version": current_workflow_version,
        "target_version": target_version,
        "findings": canonical_findings,
    }
    digest = hashlib.sha256(
        json.dumps(payload, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("utf-8")
    ).hexdigest()
    return f"privacy-review-v{PRIVACY_REVIEW_CONTRACT_VERSION}:{digest}"


def _evaluate_privacy_review(
    root: Path,
    current_workflow_version: str,
    target_version: str,
    approved_token: str | None,
    *,
    inactive_status: str | None = None,
) -> tuple[dict[str, Any], list[dict[str, int | str]], Counter[PrivacyFingerprint]]:
    detailed = scan_public_tree_with_fingerprints(root)
    candidates = [_public_privacy_finding(finding) for finding in detailed]
    empty: Counter[PrivacyFingerprint] = Counter()
    if not detailed:
        return (
            {
                "contract_version": PRIVACY_REVIEW_CONTRACT_VERSION,
                "status": "not_required",
                "review_token": None,
                "candidates": [],
                "approved_count": 0,
            },
            [],
            empty,
        )
    if inactive_status is not None:
        return (
            {
                "contract_version": PRIVACY_REVIEW_CONTRACT_VERSION,
                "status": inactive_status,
                "review_token": None,
                "candidates": candidates,
                "approved_count": 0,
            },
            [],
            empty,
        )
    fingerprints = Counter(_privacy_fingerprint(finding) for finding in detailed)
    expected_review = _privacy_review_token(
        fingerprints,
        current_workflow_version,
        target_version,
    )
    if approved_token is not None and hmac.compare_digest(approved_token, expected_review):
        return (
            {
                "contract_version": PRIVACY_REVIEW_CONTRACT_VERSION,
                "status": "approved",
                "review_token": None,
                "candidates": candidates,
                "approved_count": sum(fingerprints.values()),
            },
            [],
            fingerprints,
        )
    status = "token_mismatch" if approved_token is not None else "approval_required"
    return (
        {
            "contract_version": PRIVACY_REVIEW_CONTRACT_VERSION,
            "status": status,
            "review_token": expected_review,
            "candidates": candidates,
            "approved_count": 0,
        },
        candidates,
        empty,
    )


def _new_privacy_findings(
    root: Path,
    approved: Counter[PrivacyFingerprint],
) -> list[dict[str, int | str]]:
    """Return only findings not covered by the exact approved pre-apply multiset."""
    remaining = approved.copy()
    blocking: list[dict[str, int | str]] = []
    for finding in scan_public_tree_with_fingerprints(root):
        fingerprint = _privacy_fingerprint(finding)
        if remaining[fingerprint] > 0:
            remaining[fingerprint] -= 1
        else:
            blocking.append(_public_privacy_finding(finding))
    return blocking


def _directory_identity(path: Path) -> tuple[int, int]:
    try:
        details = os.stat(path, follow_symlinks=False)
    except OSError as exc:
        raise MigrationConflict("root_identity_changed", "Target repository identity is no longer available") from exc
    if not stat.S_ISDIR(details.st_mode):
        raise MigrationConflict("root_identity_changed", "Target repository path is no longer the audited directory")
    return details.st_dev, details.st_ino


class _SecureRoot:
    """Perform target reads and writes through a pinned, no-follow root descriptor."""

    def __init__(self, root: Path, expected_identity: tuple[int, int]):
        required = (os.open, os.mkdir, os.unlink, os.rmdir, os.stat)
        if (
            not hasattr(os, "O_DIRECTORY")
            or not hasattr(os, "O_NOFOLLOW")
            or any(function not in os.supports_dir_fd for function in required)
        ):
            raise MigrationConflict(
                "secure_filesystem_unavailable",
                "This platform cannot enforce descriptor-relative no-follow migration writes",
            )
        self.root = root
        self.expected_identity = expected_identity
        self.created_directories: list[str] = []
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        try:
            self._root_fd = os.open(root, flags)
        except OSError as exc:
            raise MigrationConflict("root_identity_changed", "Target repository root changed after audit") from exc
        try:
            opened = os.fstat(self._root_fd)
            if (opened.st_dev, opened.st_ino) != expected_identity:
                raise MigrationConflict("root_identity_changed", "Target repository root changed after audit")
            self.assert_identity()
        except Exception:
            os.close(self._root_fd)
            raise

    def __enter__(self) -> _SecureRoot:
        return self

    def __exit__(self, _exc_type, _exc, _traceback) -> None:
        os.close(self._root_fd)

    def assert_identity(self) -> None:
        if _directory_identity(self.root) != self.expected_identity:
            raise MigrationConflict("root_identity_changed", "Target repository root changed after audit")
        opened = os.fstat(self._root_fd)
        if (opened.st_dev, opened.st_ino) != self.expected_identity:
            raise MigrationConflict("root_identity_changed", "Pinned target repository identity changed")

    @staticmethod
    def _parts(relative: str) -> tuple[str, ...]:
        normalized = Path(relative.replace("\\", "/"))
        if (
            normalized.is_absolute()
            or not normalized.parts
            or re.match(r"^[A-Za-z]:/", normalized.as_posix())
            or any(part in {"", ".", ".."} for part in normalized.parts)
        ):
            raise MigrationConflict("unsafe_target_path", "Migration path must be normalized and relative")
        return normalized.parts

    def _open_parent(self, relative: str, *, create: bool) -> tuple[int, str]:
        parts = self._parts(relative)
        current = os.dup(self._root_fd)
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        try:
            traversed: list[str] = []
            for part in parts[:-1]:
                traversed.append(part)
                self.assert_identity()
                try:
                    following = os.open(part, flags, dir_fd=current)
                except FileNotFoundError:
                    if not create:
                        raise
                    os.mkdir(part, mode=0o755, dir_fd=current)
                    created = Path(*traversed).as_posix()
                    if created not in self.created_directories:
                        self.created_directories.append(created)
                    following = os.open(part, flags, dir_fd=current)
                except OSError as exc:
                    raise MigrationConflict(
                        "unsafe_target_path",
                        "Migration parent is missing, replaced, or symbolic",
                    ) from exc
                os.close(current)
                current = following
            return current, parts[-1]
        except Exception:
            os.close(current)
            raise

    def _verify_parent(self, relative: str, parent_fd: int) -> None:
        verification, _leaf = self._open_parent(relative, create=False)
        try:
            actual = os.fstat(parent_fd)
            reopened = os.fstat(verification)
            if (actual.st_dev, actual.st_ino) != (reopened.st_dev, reopened.st_ino):
                raise MigrationConflict("target_path_changed", "Migration parent changed during apply")
        finally:
            os.close(verification)

    def exists(self, relative: str) -> bool:
        try:
            parent, leaf = self._open_parent(relative, create=False)
        except FileNotFoundError:
            return False
        try:
            try:
                details = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                return False
            if stat.S_ISLNK(details.st_mode):
                raise MigrationConflict("unsafe_target_path", "Migration target is symbolic")
            return True
        finally:
            os.close(parent)

    def read_bytes(self, relative: str, *, missing_ok: bool = False) -> bytes | None:
        try:
            parent, leaf = self._open_parent(relative, create=False)
        except FileNotFoundError:
            if missing_ok:
                return None
            raise MigrationConflict("missing_target_path", "Required migration path is missing")
        descriptor: int | None = None
        try:
            try:
                descriptor = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
            except FileNotFoundError:
                if missing_ok:
                    return None
                raise MigrationConflict("missing_target_path", "Required migration path is missing")
            except OSError as exc:
                raise MigrationConflict("unsafe_target_path", "Migration target is not a safe regular file") from exc
            details = os.fstat(descriptor)
            if not stat.S_ISREG(details.st_mode):
                raise MigrationConflict("unsafe_target_path", "Migration target is not a regular file")
            chunks: list[bytes] = []
            while True:
                chunk = os.read(descriptor, 1024 * 1024)
                if not chunk:
                    break
                chunks.append(chunk)
            return b"".join(chunks)
        finally:
            if descriptor is not None:
                os.close(descriptor)
            os.close(parent)

    def read_text(self, relative: str, *, missing_ok: bool = False) -> str:
        data = self.read_bytes(relative, missing_ok=missing_ok)
        if data is None:
            return ""
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise MigrationConflict("invalid_target_text", "Migration target text is not UTF-8") from exc

    def write_bytes(self, relative: str, data: bytes) -> None:
        parent, leaf = self._open_parent(relative, create=True)
        descriptor: int | None = None
        temporary = f".{leaf}.{uuid.uuid4().hex}.tmp"
        try:
            try:
                existing = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                existing = None
            if existing is not None and not stat.S_ISREG(existing.st_mode):
                raise MigrationConflict("unsafe_target_path", "Migration target is not a regular file")
            file_mode = stat.S_IMODE(existing.st_mode) if existing is not None else 0o644
            descriptor = os.open(
                temporary,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                file_mode,
                dir_fd=parent,
            )
            offset = 0
            while offset < len(data):
                offset += os.write(descriptor, data[offset:])
            os.fsync(descriptor)
            os.close(descriptor)
            descriptor = None
            self.assert_identity()
            self._verify_parent(relative, parent)
            try:
                os.replace(temporary, leaf, src_dir_fd=parent, dst_dir_fd=parent)
            except TypeError as exc:
                raise MigrationConflict(
                    "secure_filesystem_unavailable",
                    "Descriptor-relative atomic replacement is unavailable",
                ) from exc
            os.fsync(parent)
        except Exception:
            if descriptor is not None:
                os.close(descriptor)
            try:
                os.unlink(temporary, dir_fd=parent)
            except OSError:
                pass
            raise
        finally:
            os.close(parent)

    def write_text(self, relative: str, text: str) -> None:
        self.write_bytes(relative, text.encode("utf-8"))

    def unlink(self, relative: str) -> None:
        try:
            parent, leaf = self._open_parent(relative, create=False)
        except FileNotFoundError:
            return
        try:
            try:
                details = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                return
            if not stat.S_ISREG(details.st_mode):
                raise MigrationConflict("unsafe_target_path", "Rollback target is not a regular file")
            self.assert_identity()
            self._verify_parent(relative, parent)
            os.unlink(leaf, dir_fd=parent)
        finally:
            os.close(parent)

    def rmdir(self, relative: str) -> None:
        try:
            parent, leaf = self._open_parent(relative, create=False)
        except FileNotFoundError:
            return
        try:
            try:
                details = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                return
            if not stat.S_ISDIR(details.st_mode):
                raise MigrationConflict("unsafe_target_path", "Rollback directory is no longer a directory")
            self.assert_identity()
            self._verify_parent(relative, parent)
            os.rmdir(leaf, dir_fd=parent)
        finally:
            os.close(parent)


def _read(path: Path, *, exact: bool = False) -> str:
    if path.is_symlink():
        try:
            return os.readlink(path)
        except OSError:
            return ""
    if any(parent.is_symlink() for parent in path.parents):
        return ""
    try:
        return path.read_bytes().decode("utf-8") if exact else path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def _template(name: str, replacements: dict[str, str] | None = None) -> str:
    text = (TEMPLATE_ROOT / name).read_text(encoding="utf-8")
    for key, value in (replacements or {}).items():
        text = text.replace("{{ " + key + " }}", value)
    return text


def _workflow_templates(exists: Callable[[str], bool]) -> dict[str, str]:
    paths = (("README.md", "README.md"), ("src", "src/"), ("tests", "tests/"))
    entries = [f"- `{label}`" for path, label in paths if exists(path)]
    if not entries:
        entries.append("Add the first project entry points here when they exist.")
    return {
        "AGENTS.md": _template("AGENTS.md.tmpl", {"repo_map": "\n".join(entries)}),
        CANONICAL_FILES["principles"]: _template("project_principles.md.tmpl"),
        CANONICAL_FILES["backlog"]: _template("TASKS_BACKLOG.md.tmpl"),
        CANONICAL_FILES["pitfalls"]: _template("AGENT_EXECUTION_PITFALLS.md.tmpl"),
    }


def _refresh_plan_guidance(text: str, current_guidance: str) -> str:
    previous_guidance = plan_guidance(text)
    if previous_guidance == PRIOR_PLAN_GUIDANCE:
        return text.replace(PRIOR_PLAN_GUIDANCE, current_guidance, 1)
    if not text.strip():
        return STOCK_PLAN_HEADER + "\n" + current_guidance + "\n"
    if not previous_guidance and text.startswith(STOCK_PLAN_HEADER):
        return STOCK_PLAN_HEADER + "\n" + current_guidance + "\n" + text.removeprefix(STOCK_PLAN_HEADER)
    return text


def _source_commit() -> str:
    repo_root = SKILL_ROOT.parents[1]
    completed = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    value = completed.stdout.strip()
    return value if completed.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}", value) else "unresolved"


def _source_provenance() -> tuple[str, str]:
    """Resolve local immutable release evidence; no transport or guessed source identity."""
    from update_installed_skill import is_canonical_upstream

    repo_root = SKILL_ROOT.parents[1]

    def git(*arguments: str) -> str | None:
        result = subprocess.run(["git", "-C", str(repo_root), *arguments], capture_output=True, text=True, check=False)
        return result.stdout.strip() if result.returncode == 0 else None

    remote = git("remote", "get-url", "origin")
    identity = re.search(r"(?m)^\s*version:\s*(\S+)\s*$", (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8"))
    if not remote or not is_canonical_upstream(remote) or not identity:
        return "unresolved", "unresolved"
    ref = f"v{identity.group(1)}"
    commit = git("rev-parse", "--verify", f"{ref}^{{commit}}")
    relative = SKILL_ROOT.relative_to(repo_root).as_posix()
    dirty = git("status", "--porcelain", "--untracked-files=all", "--", relative)
    if (
        git("cat-file", "-t", ref) != "tag"
        or not commit
        or not re.fullmatch(r"[0-9a-f]{40}", commit)
        or dirty != ""
        or git("rev-parse", f"{ref}:{relative}") != git("rev-parse", f"HEAD:{relative}")
    ):
        return "unresolved", "unresolved"
    return ref, commit


def _optional_documentation_state(existing: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for key in ("documentation_roots", "documentation_indexes", "adopted_change_ids"):
        try:
            present, values = parse_manifest_path_list(existing, key)
        except ValueError as exc:
            raise MigrationConflict("invalid_documentation_state", str(exc)) from exc
        if present:
            if len(values) != len(set(values)):
                raise MigrationConflict("invalid_documentation_state", f"{key} contains duplicate values")
            result[key] = values
    return result


def _release_adoption(root: Path, target_version: str, reviewed: list[str] | None = None) -> dict[str, Any]:
    if _first_symlink_component(root, STATE_MANIFEST_PATH):
        return {
            "adoption_status": "blocked_unsafe_state",
            "pending_change_ids": [],
            "resolved_change_ids": [],
            "template_change_ids": [],
            "reviewed_change_ids": [],
        }
    try:
        _optional_documentation_state(_read(root / STATE_MANIFEST_PATH))
        applicable = [
            change
            for change in load_descriptor()["changes"]
            if _semver_tuple(change["introduced_in"]) <= _semver_tuple(target_version)
        ]
        known = {change["id"] for change in applicable}
        reviewed_ids = set(reviewed or [])
        if reviewed_ids - known:
            raise ValueError("Reviewed change IDs are unknown or inapplicable")
        version = ".".join(map(str, _semver_tuple(target_version)))
        stored_adoption = assess_target_adoption(root, version)
        recorded = set(stored_adoption["resolved_change_ids"])
        adoption = assess_target_adoption(root, version, recorded | reviewed_ids) if reviewed_ids else stored_adoption
    except ValueError as exc:
        raise MigrationConflict("invalid_reviewed_change", str(exc)) from exc
    templates = _workflow_templates(lambda path: _present(root / path))
    generated = True
    for path in ("AGENTS.md", CANONICAL_FILES["principles"]):
        if _present(root / path):
            existing = _read(root / path, exact=True)
            if existing != templates[path] and not _is_pristine_legacy(path, existing):
                generated = False
                break
    writing_owners = {
        path
        for change in adoption["changes"]
        for path in change.get("existing_owners", [])
        if Path(path).name in WRITING_OWNER_NAMES
    }
    additional_owners = {
        path
        for identifier, snapshot in adoption["owner_snapshot"].items()
        if identifier != SELECTIVE_PLANNING_ID
        for path, digest in snapshot.items()
        if digest is not None and path not in templates
    }
    pending_ids = set(adoption["pending_change_ids"])
    automatic = (
        pending_ids - {SELECTIVE_PLANNING_ID} if generated and not writing_owners and not additional_owners else set()
    )
    if generated and SELECTIVE_PLANNING_ID in pending_ids:
        local_owners = adoption["owner_snapshot"][SELECTIVE_PLANNING_ID]
        generated_guidance = plan_guidance(_template("PLANS.md.tmpl"))
        existing_guidance = plan_guidance(_read(root / "PLANS.md", exact=True))
        if existing_guidance in {"", PRIOR_PLAN_GUIDANCE, generated_guidance} and all(
            digest is None or path in templates or path == "PLANS.md" for path, digest in local_owners.items()
        ):
            automatic.add(SELECTIVE_PLANNING_ID)
    resolved = recorded | reviewed_ids | automatic | {change["id"] for change in adoption["runtime_changes"]}
    pending = sorted(set(adoption["pending_change_ids"]) - automatic)
    status = "review_required" if pending else "resolved"
    if not adoption["descriptor_covers_target"]:
        status = "runtime_upgrade_required"
    return {
        **adoption,
        "adoption_status": status,
        "recorded_adoption_status": stored_adoption["adoption_status"],
        "pending_change_ids": pending,
        "resolved_change_ids": sorted(resolved),
        "template_change_ids": sorted(automatic),
        "reviewed_change_ids": sorted(reviewed_ids),
        "semantic_review_performed": bool(reviewed_ids),
    }


def _semver_tuple(value: str) -> tuple[int, int, int]:
    return tuple(int(part) for part in value.split("-", 1)[0].split("+", 1)[0].split("."))


def _documentation_validation(
    root: Path, target_version: str, changed_paths: list[str] | None = None
) -> dict[str, Any]:
    result = check_documentation(root, changed_paths=changed_paths)
    declared, _ = parse_manifest_path_list(_read(root / STATE_MANIFEST_PATH), "documentation_roots")
    if not declared and _semver_tuple(target_version) < (0, 10, 0):
        legacy_drift = [item for item in result["errors"] if item["code"] == "index_stale"]
        result["warnings"].extend(legacy_drift)
        result["errors"] = [item for item in result["errors"] if item["code"] != "index_stale"]
        result["success"] = not result["errors"]
    return result


def _manifest_version(state_text: str) -> str | None:
    match = re.search(r"(?m)^skill_version:\s*[\"']?([^\s\"']+)", state_text)
    return match.group(1) if match else None


def _present(path: Path) -> bool:
    return path.exists() or path.is_symlink()


def _first_symlink_component(root: Path, relative: str) -> str | None:
    current = root
    for part in Path(relative).parts:
        current = current / part
        if current.is_symlink():
            return current.relative_to(root).as_posix()
    return None


def _existing_active_conflict(plans_text: str) -> str | None:
    for section in re.finditer(
        r"(?ms)^## Active Plan:\s*(?P<title>[^\n]+)\n(?P<body>.*?)(?=^## |\Z)",
        plans_text,
    ):
        title = section.group("title").strip()
        if title.startswith("Engineering Workflow Upgrade"):
            continue
        status = re.search(
            r"(?m)^Status:\s*(planned|in_progress|active|blocked|ready_for_closure)\s*$", section.group("body")
        )
        if status:
            return f"Unrelated active plan must remain owned by its current task: {title}"
    return None


def _scan_contract_conflicts(
    root: Path, documents: list[str], include_agent_config: bool = False, include_claude_agent_config: bool = False
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    patterns = (
        ("compressed_plan_rule", re.compile(r"\b(?:lightweight|compact|short)\s+(?:active\s+)?plan\b", re.IGNORECASE)),
        ("compact_queue_rule", re.compile(r"\bcompact(?:\s+checked)?\s+queue(?:\s+item)?\b", re.IGNORECASE)),
        (
            "repo_change_without_plan",
            re.compile(r"\b(?:small|minor|quick)\s+changes?\b.{0,80}\b(?:without|no)\s+(?:a\s+)?plan\b", re.IGNORECASE),
        ),
    )
    canonical_mutation_paths = {
        "PLANS.md",
        "AGENTS.md",
        *CANONICAL_FILES.values(),
        STATE_MANIFEST_PATH,
    }
    if include_agent_config:
        canonical_mutation_paths.add(".codex/config.toml")
        canonical_mutation_paths.update(f".codex/agents/{name}.toml" for name in ("utility", "explorer", "reviewer"))
    if include_claude_agent_config:
        canonical_mutation_paths.update(f".claude/agents/{name}.md" for name in CLAUDE_AGENT_NAMES)
    reported_symlinks = set()
    for relative in sorted(canonical_mutation_paths):
        symlink_component = _first_symlink_component(root, relative)
        if symlink_component and symlink_component not in reported_symlinks:
            reported_symlinks.add(symlink_component)
            findings.append(
                {
                    "type": "canonical_symlink",
                    "path": symlink_component,
                    "requires_decision": "true",
                }
            )
    agents_dir = root / ".codex" / "agents"
    if include_agent_config and agents_dir.is_dir() and not _first_symlink_component(root, ".codex/agents"):
        for path in agents_dir.glob("*.toml"):
            if path.is_symlink():
                findings.append(
                    {
                        "type": "canonical_symlink",
                        "path": path.relative_to(root).as_posix(),
                        "requires_decision": "true",
                    }
                )
    for rel in documents:
        text = _read(root / rel)
        for kind, pattern in patterns:
            if pattern.search(text):
                finding = {"type": kind, "path": rel}
                if rel in set(CANONICAL_FILES.values()):
                    finding["requires_decision"] = "true"
                findings.append(finding)
    plans = root / "PLANS.md"
    if plans.exists():
        stale = find_stale_completed_state(_read(plans))
        findings.extend({"type": "stale_completed_state", "path": "PLANS.md", "detail": item} for item in stale)
        conflict = _existing_active_conflict(_read(plans))
        if conflict:
            findings.append({"type": "unrelated_active_plan", "path": "PLANS.md", "detail": conflict})

    config = root / ".codex" / "config.toml"
    if include_agent_config and config.exists() and not _first_symlink_component(root, ".codex/config.toml"):
        text = _read(config)
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            findings.append({"type": "invalid_codex_config", "path": ".codex/config.toml"})
        else:
            agents = data.get("agents", {}) if isinstance(data, dict) else {}
            if isinstance(agents, dict) and agents.get("max_depth") not in {None, 1}:
                findings.append({"type": "conflicting_max_depth", "path": ".codex/config.toml"})
            if isinstance(agents, dict) and isinstance(agents.get("max_depth"), int) and agents.get("max_depth", 0) > 1:
                findings.append({"type": "recursive_delegation", "path": ".codex/config.toml"})
            if (
                "agents" in data
                and isinstance(agents, dict)
                and agents.get("max_depth") is None
                and not re.search(r"(?m)^\[agents\][ \t]*(?:#.*)?$", text)
            ):
                findings.append({"type": "unsupported_inline_agents", "path": ".codex/config.toml"})
    return findings


def _topology(root: Path, documents: list[str]) -> dict[str, Any]:
    nested_agents = sorted(path for path in documents if path.endswith("/AGENTS.md"))
    agents_dir = root / ".codex" / "agents"
    agent_configs = (
        sorted(path.relative_to(root).as_posix() for path in agents_dir.glob("*.toml"))
        if agents_dir.is_dir() and not _first_symlink_component(root, ".codex/agents")
        else []
    )
    return {
        "root_agents": _present(root / "AGENTS.md"),
        "nested_agents": nested_agents,
        "plans": _present(root / "PLANS.md"),
        "backlog": _present(root / CANONICAL_FILES["backlog"]),
        "pitfalls": _present(root / CANONICAL_FILES["pitfalls"]),
        "principles": _present(root / CANONICAL_FILES["principles"]),
        "codex_config": _present(root / ".codex" / "config.toml"),
        "agent_configs": agent_configs,
        "state_manifest": _present(root / STATE_MANIFEST_PATH),
        "legacy_plan_locations": [
            value for value in ("docs/exec-plans", "docs/archive/plans") if (root / value).exists()
        ],
    }


def _migration_indexes(root: Path, extra_files: set[str]) -> dict[str, bytes]:
    writes = planned_index_writes(root, extra_files=extra_files)
    layout = resolve_archive_layout(root)
    if layout.explicit and check_explicit_archive_graph(root, layout)["required"]:
        writes.update(planned_explicit_index_writes(root, layout, pending_indexes=writes))
    return writes


def _proposed_changes(
    root: Path, include_agent_config: bool, include_claude_agent_config: bool = False
) -> list[dict[str, str]]:
    changes: list[dict[str, str]] = []
    plans_action = "update" if _present(root / "PLANS.md") else "create"
    changes.append({"path": "PLANS.md", "action": plans_action, "reason": "materialize full migration plan first"})
    templates = _workflow_templates(lambda path: _present(root / path))
    for relative, content in templates.items():
        if not _present(root / relative):
            changes.append({"path": relative, "action": "create", "reason": "missing canonical shared workflow file"})
            continue
        existing = _read(root / relative, exact=True)
        if _is_pristine_legacy(relative, existing) and existing != content:
            changes.append(
                {"path": relative, "action": "update", "reason": "known pristine legacy template fingerprint"}
            )
    try:
        index_writes = _migration_indexes(root, set(templates))
    except LifecycleError:
        # The report classifies malformed archive layouts and unmanaged indexes separately.
        index_writes = {}
    for relative, data in index_writes.items():
        if _read(root / relative, exact=True).encode("utf-8") != data:
            changes.append(
                {
                    "path": relative,
                    "action": "update" if _present(root / relative) else "create",
                    "reason": "maintain navigation-only managed index",
                }
            )
    changes.append(
        {
            "path": STATE_MANIFEST_PATH,
            "action": "update" if _present(root / STATE_MANIFEST_PATH) else "create",
            "reason": "record exact managed, shared, and protected paths",
        }
    )
    if include_agent_config:
        config = _read(root / ".codex/config.toml", exact=True)
        try:
            merged, _ = _merge_codex_config(config)
        except MigrationConflict:
            # A conflicting configuration is reported separately and cannot be changed.
            merged = config
        if merged != config:
            changes.append(
                {
                    "path": ".codex/config.toml",
                    "action": "structural_merge",
                    "reason": "explicit runtime agent configuration request",
                }
            )
        for name in ("utility", "explorer", "reviewer"):
            path = f".codex/agents/{name}.toml"
            if not _present(root / path):
                changes.append(
                    {"path": path, "action": "create", "reason": "explicit optional agent configuration request"}
                )
            else:
                existing = _read(root / path, exact=True)
                if existing != _codex_agent_template(name) and _is_pristine_prior_agent(name, existing):
                    changes.append(
                        {"path": path, "action": "update", "reason": "known pristine prior agent template fingerprint"}
                    )
    if include_claude_agent_config:
        for name in CLAUDE_AGENT_NAMES:
            path = f".claude/agents/{name}.md"
            template = (CLAUDE_AGENT_TEMPLATE_ROOT / f"{name}.md.tmpl").read_text(encoding="utf-8")
            if not _present(root / path):
                changes.append(
                    {"path": path, "action": "create", "reason": "explicit Claude agent configuration request"}
                )
            elif (
                _is_pristine_prior_claude_agent(name, _read(root / path, exact=True))
                and _read(root / path, exact=True) != template
            ):
                changes.append(
                    {
                        "path": path,
                        "action": "update",
                        "reason": "known pristine prior Claude agent template fingerprint",
                    }
                )
    return changes


def build_migration_report(
    repo: Path,
    target_version: str,
    include_agent_config: bool = False,
    approved_privacy_review: str | None = None,
    include_claude_agent_config: bool = False,
    reviewed_change_ids: list[str] | None = None,
    *,
    available_codex_models: tuple[str, ...] = (),
    _defer_privacy_review: bool = False,
) -> dict[str, Any]:
    target_version = _validate_target_version(target_version)
    root = repo.resolve()
    if not root.is_dir():
        raise MigrationConflict("missing_repository", "Target repository does not exist")
    include_agent_config = _agent_config_selected(root, include_agent_config)
    include_claude_agent_config = _claude_agent_config_selected(root, include_claude_agent_config)
    audit = audit_repo(root)
    documents = sorted(
        {
            entry["path"]
            for entry in audit["workflow_artifacts"]
            if Path(entry["path"]).suffix.lower() in {".md", ".txt", ".rst"}
        }
        | {path for path in CANONICAL_FILES.values() if _present(root / path)}
    )
    conflicts = _scan_contract_conflicts(
        root,
        documents,
        include_agent_config=include_agent_config,
        include_claude_agent_config=include_claude_agent_config,
    )
    state_text = _read(root / STATE_MANIFEST_PATH)
    if state_text and not _first_symlink_component(root, STATE_MANIFEST_PATH):
        try:
            _manifest_archive_contract(state_text)
            _optional_documentation_state(state_text)
        except MigrationConflict as exc:
            conflicts.append(
                {
                    "type": exc.code,
                    "path": STATE_MANIFEST_PATH,
                    "requires_decision": "true",
                    "detail": str(exc),
                }
            )
    instruction_contract = audit["instruction_contract"]
    if not instruction_contract["success"]:
        existing_instruction_paths = [
            relative
            for relative in ("AGENTS.md", CANONICAL_FILES["principles"], CANONICAL_FILES["pitfalls"])
            if (root / relative).is_file()
        ]
        customized = [
            relative
            for relative in existing_instruction_paths
            if not _is_pristine_legacy(relative, _read(root / relative, exact=True))
        ]
        if customized:
            finding = {
                "type": instruction_contract["status"],
                "path": ",".join(customized),
                "detail": "customized instruction owners require model-guided semantic migration",
            }
            if instruction_contract["status"] == "instruction_conflict":
                finding["requires_decision"] = "true"
            conflicts.append(finding)
    for relative_dir in (
        "docs",
        "docs/codex",
        "docs/engineering",
        "docs/archive",
        "docs/archive/plans",
        "docs/archive/backlog",
    ):
        readme = root / relative_dir / "README.md"
        if readme.is_file():
            text = _read(readme)
            if INDEX_START not in text or INDEX_END not in text:
                conflicts.append(
                    {
                        "type": "index_migration_required",
                        "path": readme.relative_to(root).as_posix(),
                        "requires_decision": "true",
                        "detail": "existing README has no managed index marker block",
                    }
                )
    blocking_types = {
        "unrelated_active_plan",
        "invalid_codex_config",
        "instruction_migration_required",
        "instruction_conflict",
        "guard_missing",
        "index_migration_required",
    }
    if include_agent_config:
        blocking_types.update({"conflicting_max_depth", "unsupported_inline_agents"})
    questions = []
    for finding in conflicts:
        if finding["type"] == "unrelated_active_plan":
            questions.append("How should the workflow migration be linked to the unrelated active PLANS.md task?")
        elif include_agent_config and finding["type"] == "conflicting_max_depth":
            questions.append("Should the existing explicit agents.max_depth decision be preserved or changed?")
        elif include_agent_config and finding["type"] == "unsupported_inline_agents":
            questions.append("How should the existing inline or dotted agents configuration be structurally migrated?")
        elif finding["type"] == "canonical_symlink":
            questions.append(f"Should the canonical symlink at {finding['path']} be retained, retargeted, or replaced?")
        elif finding["type"] == "instruction_conflict":
            questions.append(
                f"Which canonical owners and routes should replace the customized instruction contract in {finding['path']}?"
            )
        elif finding["type"] == "index_migration_required":
            questions.append(
                f"Where may the managed navigation block be inserted in {finding['path']} without replacing repository-owned prose?"
            )
        elif finding["type"] in {"ambiguous_archive_ownership", "invalid_archive_ownership"}:
            questions.append(
                "Which complete plan archive path, ordered managed index graph, and active-plan state should own lifecycle closure?"
            )
        elif finding.get("requires_decision") == "true":
            questions.append(f"Which source should own the contradictory planning rule in {finding['path']}?")
    proposed = _proposed_changes(root, include_agent_config, include_claude_agent_config)
    required_codex_models = sorted(
        {
            tomllib.loads(_codex_agent_template(Path(change["path"]).stem))["model"]
            for change in proposed
            if change["path"].startswith(".codex/agents/")
        }
    )
    try:
        documentation_writes = (
            planned_documentation_index_writes(root) if _semver_tuple(target_version) >= (0, 10, 0) else {}
        )
        for relative, content in documentation_writes.items():
            if not _present(root / relative) or _read(root / relative).encode("utf-8") != content:
                proposed.append(
                    {
                        "path": relative,
                        "action": "update" if _present(root / relative) else "create",
                        "reason": "explicit managed documentation navigation",
                    }
                )
    except NavigationError as exc:
        conflicts.append(
            {
                "type": "index_migration_required",
                "path": ".",
                "requires_decision": "true",
                "detail": "Documentation navigation requires an explicit ownership/path decision",
            }
        )
        questions.append(f"How should the documentation navigation conflict {exc.code} be resolved?")
    adoption = _release_adoption(root, target_version, reviewed_change_ids)
    if adoption["pending_change_ids"]:
        conflicts.append(
            {
                "type": "release_adoption_review_required",
                "path": "AGENTS.md",
                "detail": "Customized local documentation and instruction owners require bounded review",
            }
        )
        blocking_types.add("release_adoption_review_required")
    if adoption["adoption_status"] == "runtime_upgrade_required":
        conflicts.append(
            {
                "type": "runtime_upgrade_required",
                "path": "AGENTS.md",
                "detail": "The installed skill does not cover the requested release",
            }
        )
        blocking_types.add("runtime_upgrade_required")
    proposed = list({item["path"]: item for item in proposed}.values())
    touched = {item["path"] for item in proposed}
    preserved_agent_configs = []
    if include_agent_config:
        for name in PRIOR_AGENT_TEMPLATE_HASHES:
            path = f".codex/agents/{name}.toml"
            if (
                path not in touched
                and _present(root / path)
                and _read(root / path, exact=True) != _codex_agent_template(name)
            ):
                preserved_agent_configs.append(path)
    if include_claude_agent_config:
        for name in CLAUDE_AGENT_NAMES:
            path = f".claude/agents/{name}.md"
            if (
                path not in touched
                and _present(root / path)
                and _read(root / path, exact=True)
                != (CLAUDE_AGENT_TEMPLATE_ROOT / f"{name}.md.tmpl").read_text(encoding="utf-8")
            ):
                preserved_agent_configs.append(path)
    ownership = audit["ownership"]
    protected = set(ownership["protected"] + ownership["unknown"] + ownership["external_source_of_truth"])
    protected.difference_update(
        item["path"] for item in proposed if item["reason"] == "known pristine prior Claude agent template fingerprint"
    )
    protected = sorted(protected)
    current_workflow_version = (
        _manifest_version(state_text) if not _first_symlink_component(root, STATE_MANIFEST_PATH) else None
    ) or "unknown"
    report = {
        "success": not any(
            item["type"] in blocking_types or item.get("requires_decision") == "true" for item in conflicts
        ),
        "mode": "plan",
        "repository": ".",
        "target_version": target_version,
        "current_workflow_version": current_workflow_version,
        "detected_topology": _topology(root, documents),
        "ownership": ownership,
        "managed_paths": ownership["managed"],
        "shared_paths": ownership["shared"],
        "protected_paths": protected,
        "historical_paths": ownership["historical"],
        "conflicts": conflicts,
        "instruction_contract": instruction_contract,
        "release_adoption": adoption,
        "documentation_navigation": _documentation_validation(root, target_version),
        "archive_indexes": check_plan_lifecycle(root)["archive_indexes"],
        "proposed_changes": proposed,
        "preserved_agent_configs": preserved_agent_configs,
        "required_codex_models": required_codex_models,
        "untouched_files": sorted(path for path in protected if path not in touched),
        "required_user_questions": questions,
        "validation_plan": [
            "validate full PLANS.md schema and traceability",
            "validate instruction owners, routes, incident links, and guards",
            "validate documentation indexes and archive coverage",
            "parse workflow manifest and optional TOML",
            "verify protected files remain byte-identical",
            "scan changed public text for private paths and credential-like values",
        ],
        "rollback_plan": "Restore every pre-migration file snapshot in reverse mutation order; preserve a PLANS.md failure note if recovery is needed.",
        "include_agent_config": include_agent_config,
        "include_claude_agent_config": include_claude_agent_config,
    }
    inactive_privacy_status = None
    if _already_current(report, include_agent_config, root):
        report["proposed_changes"] = []
        report["update_status"] = "already_current"
        inactive_privacy_status = "observed"
    else:
        blocker = _migration_blocker(report, available_codex_models)
        report.update(blocker)
        if blocker or _defer_privacy_review:
            inactive_privacy_status = "deferred"
    privacy_review, privacy_findings, _approved_fingerprints = _evaluate_privacy_review(
        root,
        current_workflow_version,
        target_version,
        approved_privacy_review,
        inactive_status=inactive_privacy_status,
    )
    report["privacy_findings"] = privacy_findings
    report["privacy_review"] = privacy_review
    return report


def _optional_agent_config_is_current(root: Path, include_agent_config: bool, topology: dict[str, Any]) -> bool:
    if not include_agent_config:
        return True
    config = root / ".codex/config.toml"
    expected_agents = {f".codex/agents/{name}.toml" for name in ("utility", "explorer", "reviewer")}
    state_text = _read(root / STATE_MANIFEST_PATH)
    if not config.is_file() or _first_symlink_component(root, ".codex/config.toml"):
        return False
    existing = _read(config)
    try:
        merged, _diff = _merge_codex_config(existing)
    except MigrationConflict:
        return False
    present_agents = set(topology["agent_configs"])
    return (
        merged == existing
        and expected_agents.issubset(present_agents)
        and re.search(r"(?m)^runtime_agent_config_managed:\s*true\s*$", state_text) is not None
    )


def _optional_claude_agent_config_is_current(root: Path, include_claude_agent_config: bool) -> bool:
    if not include_claude_agent_config:
        return True
    state = _read(root / STATE_MANIFEST_PATH)
    return re.search(r"(?m)^runtime_claude_agent_config_managed:\s*true\s*$", state) is not None and all(
        _present(root / f".claude/agents/{name}.md") and not _first_symlink_component(root, f".claude/agents/{name}.md")
        for name in CLAUDE_AGENT_NAMES
    )


def _already_current(report: dict[str, Any], include_agent_config: bool, root: Path) -> bool:
    topology = report["detected_topology"]
    state_text = _read(root / STATE_MANIFEST_PATH)
    required_artifacts = ("root_agents", "plans", "backlog", "pitfalls", "principles", "state_manifest")
    pristine_update_pending = any(
        change.get("reason")
        in {
            "known pristine legacy template fingerprint",
            "known pristine prior agent template fingerprint",
            "known pristine prior Claude agent template fingerprint",
        }
        for change in report["proposed_changes"]
    )
    return (
        report["success"]
        and not report["conflicts"]
        and report["current_workflow_version"] == report["target_version"]
        and all(topology[name] for name in required_artifacts)
        and report["instruction_contract"]["success"]
        and report["archive_indexes"]["success"]
        and report["documentation_navigation"]["success"]
        and report["release_adoption"]["adoption_status"] == "resolved"
        and report["release_adoption"]["recorded_adoption_status"] == "resolved"
        and re.search(rf"(?m)^planning_contract_version:[ \t]*{PLANNING_CONTRACT_VERSION}[ \t]*$", state_text)
        is not None
        and not (
            set(report["release_adoption"]["resolved_change_ids"])
            - set(_optional_documentation_state(state_text).get("adopted_change_ids", []))
        )
        and not pristine_update_pending
        and _optional_agent_config_is_current(root, include_agent_config, topology)
        and _optional_claude_agent_config_is_current(root, report["include_claude_agent_config"])
    )


def _already_current_result(report: dict[str, Any], *, mode: str) -> dict[str, Any]:
    return {
        **report,
        "success": True,
        "mode": mode,
        "update_status": "already_current",
        "created_files": [],
        "changed_files": [],
        "mutation_log": [],
        "config_diff": "",
        "validation_result": {
            "success": True,
            "plan_schema": True,
            "instruction_contract": True,
            "archive_indexes": True,
            "privacy": None if report["privacy_review"]["candidates"] else True,
            "toml": True,
        },
    }


def _migration_blocker(report: dict[str, Any], available_codex_models: tuple[str, ...]) -> dict[str, Any]:
    if report["required_user_questions"]:
        return {
            "update_status": "question_required",
            "agent_action": "ask_targeted_question",
            "question_to_ask": report["required_user_questions"][0],
        }
    if report["release_adoption"]["adoption_status"] == "runtime_upgrade_required":
        return {"update_status": "runtime_upgrade_required", "agent_action": "update_installed_skill_first"}
    if report["release_adoption"]["pending_change_ids"]:
        return {"update_status": "release_adoption_review_required", "agent_action": "review_release_adoption"}
    if not report["success"]:
        reviewable_instruction_types = {"instruction_migration_required", "guard_missing"}
        non_instruction_blockers = {
            "unrelated_active_plan",
            "invalid_codex_config",
            "instruction_conflict",
            "index_migration_required",
        }
        if report["include_agent_config"]:
            non_instruction_blockers.update({"conflicting_max_depth", "unsupported_inline_agents"})
        if report["instruction_contract"]["status"] in reviewable_instruction_types and not any(
            finding["type"] in non_instruction_blockers or finding.get("requires_decision") == "true"
            for finding in report["conflicts"]
        ):
            return {"update_status": "instruction_migration_required", "agent_action": "review_instruction_migration"}
        return {"update_status": "conflict", "agent_action": "stop_on_conflict"}
    missing_models = sorted(set(report["required_codex_models"]).difference(available_codex_models))
    if missing_models:
        return {
            "update_status": "codex_model_availability_required",
            "agent_action": "verify_codex_models",
            "unverified_codex_models": missing_models,
        }
    return {}


def _migration_plan(
    target_version: str,
    include_agent_config: bool,
    *,
    include_claude_agent_config: bool = False,
    done: bool = False,
    result: str = "Not run yet.",
) -> str:
    status = "ready_for_closure" if done else "active"
    checkbox = "x" if done else " "
    req_status = "done" if done else "in_progress"
    today = datetime.now(timezone.utc).date().isoformat()
    resume = (
        "No unfinished migration queue item remains." if done else "Start with WQ-02, the first unfinished queue item."
    )
    return f"""{PLAN_MARKER_START}
## Active Plan: Engineering Workflow Upgrade {target_version}

Status: {status}
Owner: root
Last Updated: {today}
plan_schema_version: 2

### Goal

Upgrade only the target repository workflow layer to engineering-workflow {target_version} while preserving repository-owned documentation and configuration.

### Plan Origin

direct_execution

### Requested Scope

- Materialize the full migration plan before any other target write.
- Add missing canonical workflow structure, exact ownership state, and each platform's optional agent configuration only when separately selected.

### Requirement Traceability

| Requirement | Complete outcome | Source | Work queue | Acceptance or validation | Status |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | Full migration plan is the first target write. | engineering-workflow contract | WQ-01 | Plan schema validates. | done |
| REQ-002 | Workflow-owned structure and manifest reach {target_version} without modifying protected docs. | migration report | WQ-02 | Protected snapshots agree and manifest parses. | {req_status} |
| REQ-003 | Runtime agent configuration follows each platform's explicit selection. | user invocation | WQ-03 | Codex config is {"structurally merged" if include_agent_config else "untouched"}; Claude agents are {"installed or preserved" if include_claude_agent_config else "untouched"}. | {req_status} |

### Explicit Non-Goals

- Do not rewrite product, domain, architecture, operations, QA, release, security, or external-tracker sources.

### Constraints

- Unknown ownership remains protected; no shared file is replaced wholesale; rollback must remain bounded.

### Inputs And Sources

- Canonical source: {CANONICAL_SOURCE_REPO}
- Read-only target audit and migration report generated before apply.

### User Decisions And Answers

- Codex runtime agent configuration requested: {"yes" if include_agent_config else "no"}.
- Claude Code project agents requested: {"yes" if include_claude_agent_config else "no"}.

### Completed Baseline State

- [x] WQ-00 — Target topology, ownership, conflicts, privacy signals, and proposed changes were audited without executing repository code.

### Current Work Queue

- [x] WQ-01 — Materialize this full plan for REQ-001 as the first write. `done`
- [{checkbox}] WQ-02 — Apply and validate canonical workflow/manifest changes for REQ-002. `{req_status}`
- [{checkbox}] WQ-03 — Preserve or structurally merge runtime configuration for REQ-003. `{req_status}`

### Locked Decisions

- Protected and unknown files remain untouched unless a later explicit decision changes ownership.

### Verification

- REQ-001: structural plan validation.
- REQ-002: manifest, ownership, privacy, and protected-file checks.
- REQ-003: TOML parse and exact configuration diff for Codex when selected; native Claude agent paths and exact-template preservation when selected.

### Latest Validation Results

- {today}: {result}

### Risks And Recovery

- Risk: partial migration. Recovery: restore captured file snapshots in reverse mutation order and record the exact failure.

### Resume Point

- {resume}

### Plan Fidelity Check

- [x] Outcomes, source URL, invocation decision, constraints, queue, validation, recovery, and resume state are preserved without compression.

### Reconciliation Check

- [{"x" if done else " "}] Requirements, queue, validation, working tree, manifest, and statuses agree; completed text has no stale next-work state.

### Closure Gate

- [{"x" if done else " "}] Every requirement and queue item is terminal, validation is current, and no promoted backlog or index state is stale.
- [{"x" if done else " "}] Resume Point contains no unfinished in-scope work and compact closure can be applied atomically.

### Post-Close Delivery

- Target workflow migration only; commit, push, CI, release, and deployment are outside this operation.

### Handoff Notes

- {"Migration complete; no unfinished in-scope work remains." if done else "Continue only from the first unfinished queue item after reconciling target state."}
{PLAN_MARKER_END}
"""


def _put_plan_first(existing: str, plan: str) -> str:
    if PLAN_MARKER_START in existing and PLAN_MARKER_END in existing:
        return (
            re.sub(
                re.escape(PLAN_MARKER_START) + r".*?" + re.escape(PLAN_MARKER_END),
                plan.strip(),
                existing,
                count=1,
                flags=re.DOTALL,
            ).rstrip()
            + "\n"
        )
    if not existing.strip():
        return "# Execution Plans\n\n" + plan
    lines = existing.splitlines(keepends=True)
    if lines and lines[0].startswith("# "):
        return lines[0].rstrip() + "\n\n" + plan + "\n" + "".join(lines[1:]).lstrip()
    return "# Execution Plans\n\n" + plan + "\n" + existing


def _close_migration_plan(existing: str, target_version: str) -> str:
    without = re.sub(
        re.escape(PLAN_MARKER_START) + r".*?" + re.escape(PLAN_MARKER_END) + r"\s*",
        "",
        existing,
        count=1,
        flags=re.DOTALL,
    )
    without = re.sub(
        r"(?mi)^plan_schema_version:[ \t]*`?\d+`?[ \t]*\r?$",
        "plan_schema_version: 2",
        without,
        count=1,
    )
    if "plan_schema_version: 2" not in without:
        lines = without.splitlines()
        if lines and lines[0].startswith("# "):
            without = lines[0] + "\n\nplan_schema_version: 2\n\n" + "\n".join(lines[1:]).lstrip()
        else:
            without = "# Execution Plans\n\nplan_schema_version: 2\n\n" + without.lstrip()
    entry = (
        f"- [x] {datetime.now(timezone.utc).date().isoformat()}: "
        f"Upgraded the repository workflow contract to {target_version} and validated instruction routing, indexes, ownership, and privacy."
    )
    recent = re.search(r"(?m)^## Recently Completed\s*$", without)
    if recent:
        insertion = recent.end()
        without = without[:insertion] + "\n\n" + entry + without[insertion:]
    else:
        without = without.rstrip() + "\n\n## Recently Completed\n\n" + entry + "\n"
    return without.rstrip() + "\n"


def _merge_codex_config(text: str) -> tuple[str, str]:
    try:
        parsed = tomllib.loads(text) if text.strip() else {}
    except tomllib.TOMLDecodeError as exc:
        raise MigrationConflict("invalid_codex_config", "Existing .codex/config.toml is invalid TOML") from exc
    agents = parsed.get("agents", {}) if isinstance(parsed, dict) else {}
    if isinstance(agents, dict) and agents.get("max_depth") not in {None, 1}:
        raise MigrationConflict("conflicting_max_depth", "Existing agents.max_depth requires an explicit decision")
    if isinstance(agents, dict) and agents.get("max_depth") == 1:
        return text, ""
    header = re.search(r"(?m)^\[agents\][ \t]*(?:#.*)?$", text)
    if "agents" in parsed and isinstance(agents, dict) and header is None:
        raise MigrationConflict(
            "unsupported_inline_agents", "Inline or dotted agents configuration requires an explicit migration decision"
        )
    if header:
        updated = text[: header.end()] + "\nmax_depth = 1" + text[header.end() :]
    else:
        separator = "" if not text else ("\n" if text.endswith("\n") else "\n\n")
        updated = text + separator + "[agents]\nmax_depth = 1\n"
    diff = "".join(
        difflib.unified_diff(
            text.splitlines(keepends=True),
            updated.splitlines(keepends=True),
            fromfile="a/.codex/config.toml",
            tofile="b/.codex/config.toml",
            n=0,
        )
    )
    return updated, diff


def _yaml_quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _manifest_archive_contract(existing: str) -> tuple[str, list[str]]:
    default_path = "docs/archive/plans"
    default_indexes = [
        "docs/archive/plans/README.md",
        "docs/archive/README.md",
        "docs/README.md",
    ]
    if not existing:
        return default_path, default_indexes
    try:
        path_present, archive_path = parse_manifest_path_scalar(existing, "plan_archive_path")
        indexes_present, archive_indexes = parse_manifest_path_list(existing, "plan_archive_indexes")
        active_present, _ = parse_manifest_path_scalar(existing, "active_plan", allow_null=True)
    except ValueError as exc:
        raise MigrationConflict("invalid_archive_ownership", str(exc)) from exc
    fields = (path_present, indexes_present, active_present)
    if not any(fields):
        return default_path, default_indexes
    if not all(fields) or archive_path is None or not archive_indexes:
        raise MigrationConflict(
            "ambiguous_archive_ownership",
            "Existing archive ownership must declare plan_archive_path, plan_archive_indexes, and active_plan together",
        )
    if len(set(archive_indexes)) != len(archive_indexes):
        raise MigrationConflict("ambiguous_archive_ownership", "Existing plan_archive_indexes contains duplicates")
    return archive_path, archive_indexes


def _manifest_text(
    target_version: str,
    protected_paths: list[str],
    shared_paths: list[str],
    include_agent_config: bool,
    existing_manifest: str = "",
    include_claude_agent_config: bool = False,
    adopted_change_ids: list[str] | None = None,
    owner_evidence: dict[str, str] | None = None,
) -> str:
    archive_path, archive_indexes = _manifest_archive_contract(existing_manifest)
    documentation_state = _optional_documentation_state(existing_manifest)
    if _semver_tuple(target_version) >= (0, 10, 0):
        documentation_state.setdefault("documentation_roots", ["docs"])
        documentation_state.setdefault("documentation_indexes", [])
    source_ref, source_commit = _source_provenance()
    applied = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    lines = [
        "schema_version: 2",
        "skill_name: engineering-workflow",
        f"skill_version: {_yaml_quote(target_version)}",
        f"applied_at: {_yaml_quote(applied)}",
        "mode: upgrade_target_workflow",
        f"source_repo: {_yaml_quote(CANONICAL_SOURCE_REPO)}",
        f"source_ref: {_yaml_quote(source_ref)}",
        f"source_commit: {_yaml_quote(source_commit)}",
        "managed_paths:",
        f"  - {STATE_MANIFEST_PATH}",
    ]
    lines.extend(f"  - {_yaml_quote(path)}" for path in archive_indexes)
    if documentation_state.get("documentation_indexes"):
        _, prior_managed = parse_manifest_path_list(existing_manifest, "managed_paths")
        lines.extend(
            f"  - {_yaml_quote(path)}"
            for path in documentation_state["documentation_indexes"]
            if path in prior_managed and path not in archive_indexes
        )
    lines.append("shared_paths:")
    lines.extend(f"  - {_yaml_quote(path)}" for path in sorted(shared_paths))
    lines.append("protected_paths:")
    lines.extend(f"  - {_yaml_quote(path)}" for path in sorted(protected_paths))
    if not protected_paths:
        lines[-1] = "protected_paths: []"
    lines.extend(
        [
            f"plan_archive_path: {_yaml_quote(archive_path)}",
            "plan_archive_indexes:",
        ]
    )
    lines.extend(f"  - {_yaml_quote(path)}" for path in archive_indexes)
    lines.extend(
        [
            'active_plan: "PLANS.md"',
            f"runtime_agent_config_managed: {'true' if include_agent_config else 'false'}",
            f"runtime_claude_agent_config_managed: {'true' if include_claude_agent_config else 'false'}",
            "instruction_contract_version: 3",
            f"planning_contract_version: {PLANNING_CONTRACT_VERSION}",
            "orchestration_contract_version: 3",
        ]
    )
    if adopted_change_ids is not None:
        documentation_state["adopted_change_ids"] = sorted(set(adopted_change_ids))
    for key, values in documentation_state.items():
        lines.append(f"{key}:" if values else f"{key}: []")
        lines.extend(f"  - {_yaml_quote(value)}" for value in values)
    evidence = owner_evidence if owner_evidence is not None else recorded_adoption_evidence(existing_manifest)
    if evidence or _semver_tuple(target_version) >= (0, 10, 0):
        lines.append("adoption_evidence:" if evidence else "adoption_evidence: {}")
        lines.extend(f"  {identifier}: {_yaml_quote(digest)}" for identifier, digest in sorted(evidence.items()))
    return "\n".join(lines) + "\n"


def apply_migration(
    repo: Path,
    target_version: str,
    include_agent_config: bool = False,
    approved_privacy_review: str | None = None,
    include_claude_agent_config: bool = False,
    reviewed_change_ids: list[str] | None = None,
    *,
    available_codex_models: tuple[str, ...] = (),
) -> dict[str, Any]:
    root = repo.resolve()
    expected_root_identity = _directory_identity(root)
    report = build_migration_report(
        root,
        target_version,
        include_agent_config,
        approved_privacy_review,
        include_claude_agent_config,
        reviewed_change_ids,
        available_codex_models=available_codex_models,
        _defer_privacy_review=True,
    )
    include_agent_config = report["include_agent_config"]
    include_claude_agent_config = report["include_claude_agent_config"]
    if report.get("update_status") == "already_current":
        return _already_current_result(report, mode="apply")
    if report.get("agent_action"):
        return {**report, "success": False, "mode": "apply", "mutation_log": []}
    try:
        secure_root = _SecureRoot(root, expected_root_identity)
    except MigrationConflict as exc:
        return {
            **report,
            "success": False,
            "mode": "apply",
            "update_status": exc.code,
            "errors": [{"code": exc.code, "message": str(exc)}],
            "mutation_log": [],
            "validation_result": {"success": False, "privacy": None},
        }

    with secure_root as secure:
        snapshots: dict[str, bytes | None] = {}
        mutation_log: list[str] = []
        created: list[str] = []
        changed: list[str] = []
        config_diff = ""
        final_privacy_findings: list[dict[str, int | str]] = []
        template_transitions: dict[str, str] = {}
        previous_guidance = ""
        migrated_guidance = ""

        try:
            protected_snapshots = {}
            for relative in report["protected_paths"]:
                data = secure.read_bytes(relative, missing_ok=True)
                if data is not None:
                    protected_snapshots[relative] = data
            secure.assert_identity()
            privacy_review, privacy_findings, approved_fingerprints = _evaluate_privacy_review(
                root,
                report["current_workflow_version"],
                target_version,
                approved_privacy_review,
            )
            secure.assert_identity()
            current_version = _manifest_version(secure.read_text(STATE_MANIFEST_PATH, missing_ok=True)) or "unknown"
            if current_version != report["current_workflow_version"]:
                raise MigrationConflict("target_state_changed", "Workflow version changed during migration preflight")
        except MigrationConflict as exc:
            return {
                **report,
                "success": False,
                "mode": "apply",
                "update_status": exc.code,
                "errors": [{"code": exc.code, "message": str(exc)}],
                "mutation_log": [],
                "validation_result": {"success": False, "privacy": None},
            }

        report["privacy_findings"] = privacy_findings
        report["privacy_review"] = privacy_review
        if privacy_findings:
            return {
                **report,
                "success": False,
                "mode": "apply",
                "update_status": "privacy_review_required",
                "mutation_log": [],
                "validation_result": {"success": False, "privacy": False},
            }

        initial_plan = _migration_plan(
            target_version,
            include_agent_config,
            include_claude_agent_config=include_claude_agent_config,
        )
        initial_plan_issues = validate_plan_schema(
            initial_plan, declared_external_sources=True, require_fidelity_passed=True
        )
        if initial_plan_issues:
            return {
                **report,
                "success": False,
                "mode": "apply",
                "update_status": "invalid_generated_plan",
                "errors": [{"code": "invalid_generated_plan", "message": "; ".join(initial_plan_issues)}],
                "mutation_log": [],
                "validation_result": {"success": False, "plan_schema": False, "privacy": True},
            }

        def read(relative: str) -> str:
            return secure.read_text(relative, missing_ok=True)

        def write(relative: str, text: str) -> None:
            current = secure.read_bytes(relative, missing_ok=True)
            if current == text.encode("utf-8"):
                return
            if relative not in snapshots:
                snapshots[relative] = current
            before = snapshots[relative]
            secure.write_text(relative, text)
            mutation_log.append(relative)
            (created if before is None else changed).append(relative)

        try:
            plans = read("PLANS.md")
            if SELECTIVE_PLANNING_ID in report["release_adoption"]["resolved_change_ids"]:
                previous_guidance = plan_guidance(plans)
                plan_with_guidance = _refresh_plan_guidance(plans, plan_guidance(_template("PLANS.md.tmpl")))
                if plan_with_guidance != plans:
                    plans = plan_with_guidance
                    migrated_guidance = plan_guidance(plans)
                    template_transitions["PLANS.md"] = _content_hash(migrated_guidance)
            write("PLANS.md", _put_plan_first(plans, initial_plan))

            templates = _workflow_templates(secure.exists)
            for relative, generated_text in templates.items():
                if not secure.exists(relative) or _is_pristine_legacy(relative, read(relative)):
                    write(relative, generated_text)
                    template_transitions[relative] = hashlib.sha256(generated_text.encode("utf-8")).hexdigest()

            try:
                for relative, data in _migration_indexes(root, set(templates)).items():
                    write(relative, data.decode("utf-8"))
                navigation_writes = (
                    planned_documentation_index_writes(root) if _semver_tuple(target_version) >= (0, 10, 0) else {}
                )
                for relative, data in navigation_writes.items():
                    if read(relative).encode("utf-8") != data:
                        write(relative, data.decode("utf-8"))
            except (LifecycleError, NavigationError) as exc:
                raise MigrationConflict(exc.code, str(exc)) from exc

            instruction_result = check_instruction_contract(
                root, require_standard_routes="AGENTS.md" in template_transitions
            )
            if not instruction_result["success"]:
                raise MigrationConflict(
                    instruction_result["status"],
                    "Generated instruction contract did not validate",
                )
            documentation_result = _documentation_validation(root, target_version, mutation_log)
            if not documentation_result["success"]:
                raise MigrationConflict("documentation_validation_failed", "Managed documentation navigation failed")
            if include_agent_config:
                existing_config = read(".codex/config.toml")
                merged, config_diff = _merge_codex_config(existing_config)
                if merged != existing_config:
                    write(".codex/config.toml", merged)
                for name in ("utility", "explorer", "reviewer"):
                    relative = f".codex/agents/{name}.toml"
                    existing_agent = read(relative)
                    template = _codex_agent_template(name)
                    if not secure.exists(relative) or (
                        existing_agent != template and _is_pristine_prior_agent(name, existing_agent)
                    ):
                        model = tomllib.loads(template)["model"]
                        if model not in available_codex_models:
                            raise MigrationConflict(
                                "codex_model_availability_required", f"Model availability is unverified: {model}"
                            )
                        write(relative, template)

            if include_claude_agent_config:
                for name in CLAUDE_AGENT_NAMES:
                    relative = f".claude/agents/{name}.md"
                    existing_agent = read(relative)
                    template = (CLAUDE_AGENT_TEMPLATE_ROOT / f"{name}.md.tmpl").read_text(encoding="utf-8")
                    if not secure.exists(relative) or (
                        _is_pristine_prior_claude_agent(name, existing_agent) and existing_agent != template
                    ):
                        write(relative, template)

            shared_paths = [path for path in CANONICAL_FILES.values() if secure.exists(path)]
            if include_agent_config:
                shared_paths.extend(
                    f".codex/agents/{name}.toml"
                    for name in ("utility", "explorer", "reviewer")
                    if secure.exists(f".codex/agents/{name}.toml")
                )
                if secure.exists(".codex/config.toml"):
                    shared_paths.append(".codex/config.toml")
            if include_claude_agent_config:
                shared_paths.extend(
                    f".claude/agents/{name}.md"
                    for name in CLAUDE_AGENT_NAMES
                    if secure.exists(f".claude/agents/{name}.md")
                )
            final_adoption = assess_target_adoption(
                root,
                ".".join(map(str, _semver_tuple(target_version))),
                report["release_adoption"]["resolved_change_ids"],
            )
            for identifier, snapshot in report["release_adoption"].get("owner_snapshot", {}).items():
                expected_snapshot = dict(snapshot)
                current_snapshot = final_adoption["owner_snapshot"][identifier]
                for path, digest in template_transitions.items():
                    if path in expected_snapshot or path in current_snapshot:
                        expected_snapshot[path] = digest
                if current_snapshot != expected_snapshot:
                    raise MigrationConflict(
                        "adoption_owner_changed", "Reviewed instruction owners changed during migration"
                    )
            manifest = _manifest_text(
                target_version,
                report["protected_paths"],
                sorted(set(shared_paths)),
                include_agent_config,
                read(STATE_MANIFEST_PATH),
                include_claude_agent_config=include_claude_agent_config,
                adopted_change_ids=report["release_adoption"]["resolved_change_ids"],
                owner_evidence=final_adoption["owner_evidence"],
            )
            if scan_privacy_text(manifest):
                raise MigrationConflict("unsafe_manifest", "Generated manifest contains private data")
            write(STATE_MANIFEST_PATH, manifest)

            plan_issues = validate_plan_schema(read("PLANS.md"), declared_external_sources=True)
            if plan_issues:
                raise MigrationConflict("invalid_generated_plan", "; ".join(plan_issues))
            if include_agent_config:
                tomllib.loads(read(".codex/config.toml"))
                for name in ("utility", "explorer", "reviewer"):
                    tomllib.loads(read(f".codex/agents/{name}.toml"))

            for relative, expected in protected_snapshots.items():
                if secure.read_bytes(relative, missing_ok=True) != expected:
                    raise MigrationConflict("protected_file_changed", "A protected file changed during migration")

            final_result = "Plan schema, ownership manifest, privacy, protected-file, and optional TOML checks passed."
            final_plan = _migration_plan(
                target_version,
                include_agent_config,
                include_claude_agent_config=include_claude_agent_config,
                done=True,
                result=final_result,
            )
            write("PLANS.md", _put_plan_first(read("PLANS.md"), final_plan))
            final_plan_issues = validate_plan_schema(read("PLANS.md"), declared_external_sources=True)
            final_plan_issues.extend(closure_issues(read("PLANS.md"), require_ready=True))
            if final_plan_issues:
                raise MigrationConflict("invalid_generated_plan", "; ".join(final_plan_issues))
            lifecycle_result = check_plan_lifecycle(root)
            if not lifecycle_result["success"]:
                raise MigrationConflict(
                    "invalid_generated_lifecycle",
                    json.dumps(lifecycle_result["errors"], sort_keys=True),
                )
            write("PLANS.md", _close_migration_plan(read("PLANS.md"), target_version))
            closed_manifest, active_count = re.subn(
                r"(?m)^active_plan:\s*[^#\n]*?(?:\s+#.*)?$",
                "active_plan: null",
                read(STATE_MANIFEST_PATH),
                count=1,
            )
            if active_count != 1:
                raise MigrationConflict("invalid_archive_ownership", "Generated manifest has no active_plan state")
            write(STATE_MANIFEST_PATH, closed_manifest.rstrip() + "\n")
            closed_lifecycle = check_plan_lifecycle(root)
            if not closed_lifecycle["success"]:
                raise MigrationConflict(
                    "invalid_closed_lifecycle",
                    json.dumps(closed_lifecycle["errors"], sort_keys=True),
                )

            secure.assert_identity()
            final_privacy_findings = _new_privacy_findings(root, approved_fingerprints)
            secure.assert_identity()
            if final_privacy_findings:
                raise MigrationConflict(
                    "privacy_review_required",
                    "Final pre-success privacy scan found public content requiring review",
                )
        except Exception as exc:
            code = exc.code if isinstance(exc, MigrationConflict) else type(exc).__name__
            rollback_errors: list[str] = []
            for relative, data in reversed(list(snapshots.items())):
                if relative == "PLANS.md":
                    continue
                try:
                    if data is None:
                        secure.unlink(relative)
                    else:
                        secure.write_bytes(relative, data)
                except Exception as restore_error:
                    rollback_errors.append(type(restore_error).__name__)
            for relative in reversed(secure.created_directories):
                try:
                    secure.rmdir(relative)
                except Exception as restore_error:
                    rollback_errors.append(type(restore_error).__name__)
            try:
                failure = _migration_plan(
                    target_version,
                    include_agent_config,
                    include_claude_agent_config=include_claude_agent_config,
                    result=f"Apply failed and non-plan files were restored: {type(exc).__name__}.",
                )
                plans = read("PLANS.md")
                if migrated_guidance and plan_guidance(plans) == migrated_guidance:
                    plans = plans.replace(migrated_guidance, previous_guidance, 1)
                secure.write_text("PLANS.md", _put_plan_first(plans, failure))
            except Exception as plan_error:
                rollback_errors.append(type(plan_error).__name__)
            rollback_failed = bool(rollback_errors)
            update_status = (
                "rollback_failed"
                if rollback_failed
                else ("privacy_review_required" if code == "privacy_review_required" else "rolled_back")
            )
            failure_privacy_review = report["privacy_review"]
            failure_privacy_findings = final_privacy_findings or report["privacy_findings"]
            if code == "privacy_review_required" and not rollback_failed:
                failure_privacy_review, remaining_findings, _ignored = _evaluate_privacy_review(
                    root,
                    report["current_workflow_version"],
                    target_version,
                    approved_privacy_review,
                )
                if remaining_findings:
                    failure_privacy_findings = remaining_findings
                else:
                    update_status = "rolled_back"
            return {
                **report,
                "privacy_findings": failure_privacy_findings,
                "privacy_review": failure_privacy_review,
                "success": False,
                "mode": "apply",
                "update_status": update_status,
                "errors": [{"code": code, "message": str(exc)}],
                "rollback_errors": rollback_errors,
                "mutation_log": mutation_log,
                "config_diff": config_diff,
                "validation_result": {
                    "success": False,
                    "privacy": code != "privacy_review_required",
                },
            }

        return {
            **report,
            "success": True,
            "mode": "apply",
            "update_status": "updated",
            "created_files": sorted(set(created)),
            "changed_files": sorted(set(changed)),
            "mutation_log": mutation_log,
            "config_diff": config_diff,
            "validation_result": {
                "success": True,
                "plan_schema": True,
                "instruction_contract": True,
                "archive_indexes": True,
                "privacy": True,
                "toml": True,
            },
        }


def execute_prompt_upgrade(
    repo: Path,
    target_version: str,
    include_agent_config: bool = False,
    approved_privacy_review: str | None = None,
    include_claude_agent_config: bool = False,
    reviewed_change_ids: list[str] | None = None,
    *,
    available_codex_models: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Run report-first migration for an authorized natural-language target-upgrade request."""
    report = build_migration_report(
        repo,
        target_version,
        include_agent_config,
        approved_privacy_review,
        include_claude_agent_config,
        reviewed_change_ids,
        available_codex_models=available_codex_models,
        _defer_privacy_review=True,
    )
    if report.get("agent_action"):
        return {
            **report,
            "success": False,
            "mode": "prompt",
            "report_reviewed": True,
            "mutation_log": [],
        }

    if report.get("update_status") == "already_current":
        return {
            **_already_current_result(report, mode="prompt"),
            "agent_action": "complete_and_validate",
            "report_reviewed": True,
        }

    applied = apply_migration(
        repo,
        target_version,
        report["include_agent_config"],
        approved_privacy_review,
        include_claude_agent_config,
        reviewed_change_ids,
        available_codex_models=available_codex_models,
    )
    if applied.get("agent_action"):
        agent_action = applied["agent_action"]
    elif applied.get("update_status") == "privacy_review_required":
        agent_action = (
            "request_privacy_review_approval"
            if applied.get("privacy_review", {}).get("status") in {"approval_required", "token_mismatch"}
            else "report_privacy_findings"
        )
    elif applied.get("success"):
        agent_action = "complete_and_validate"
    else:
        agent_action = "report_failure_and_recovery"
    return {
        **applied,
        "mode": "prompt",
        "agent_action": agent_action,
        "report_reviewed": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Plan, apply, or prompt-orchestrate a conservative workflow migration."
    )
    parser.add_argument("--repo", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--prompt", action="store_true")
    parser.add_argument("--target-version", default="0.13.0")
    parser.add_argument("--reviewed-change", action="append", default=[])
    parser.add_argument("--include-agent-config", action="store_true")
    parser.add_argument(
        "--available-codex-model",
        action="append",
        default=[],
        help="Report a model and prescribed effort verified on the target Codex host. Repeat for each model.",
    )
    parser.add_argument("--include-claude-agent-config", action="store_true")
    parser.add_argument(
        "--approve-privacy-review",
        help="Approve only the exact value-free privacy review token returned by a prior report.",
    )
    parser.add_argument("--format", choices=("json", "text"), default="text")
    args = parser.parse_args()

    try:
        if args.prompt:
            result = execute_prompt_upgrade(
                Path(args.repo),
                args.target_version,
                args.include_agent_config,
                args.approve_privacy_review,
                args.include_claude_agent_config,
                args.reviewed_change,
                available_codex_models=tuple(args.available_codex_model),
            )
        elif args.apply:
            result = apply_migration(
                Path(args.repo),
                args.target_version,
                args.include_agent_config,
                args.approve_privacy_review,
                args.include_claude_agent_config,
                args.reviewed_change,
                available_codex_models=tuple(args.available_codex_model),
            )
        else:
            result = build_migration_report(
                Path(args.repo),
                args.target_version,
                args.include_agent_config,
                args.approve_privacy_review,
                args.include_claude_agent_config,
                args.reviewed_change,
                available_codex_models=tuple(args.available_codex_model),
            )
    except MigrationConflict as exc:
        selected_mode = "prompt" if args.prompt else ("apply" if args.apply else "plan")
        result = {"success": False, "mode": selected_mode, "errors": [{"code": exc.code, "message": str(exc)}]}
    if args.format == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"{result.get('mode')}: {'ok' if result.get('success') else 'failed'}")
        if result.get("update_status"):
            print(f"Status: {result['update_status']}")
        if result.get("required_codex_models"):
            print("Required Codex models: " + ", ".join(result["required_codex_models"]))
        if result.get("unverified_codex_models"):
            print("Unverified Codex models: " + ", ".join(result["unverified_codex_models"]))
        for path in result.get("preserved_agent_configs", []):
            print(f"Preserve customized agent: {path}")
        for item in result.get("proposed_changes", []):
            print(f"{item['action']}: {item['path']}")
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
