#!/usr/bin/env python3
"""Initialize and validate skills-first Agent Plugin packages."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import ipaddress
import json
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import parse_qsl, urlsplit

import jsonschema
import yaml


PLUGIN_SCHEMA_URL = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MCP_SCHEMA_URL = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
PLUGIN_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_SCHEMA_PATH = (
    PLUGIN_ROOT / "skills" / "agent-plugin-maintainer" / "assets" / "plugin.schema.json"
)
MCP_SCHEMA_PATH = (
    PLUGIN_ROOT / "skills" / "agent-plugin-maintainer" / "assets" / "mcp.schema.json"
)
REGISTRATION_PATHS = (
    "marketplace.json",
    ".agents/plugins/marketplace.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".cursor-plugin/marketplace.json",
    ".github/plugin/marketplace.json",
    "gemini-extension.json",
)
PLUGIN_MANIFEST_FIELDS = {
    "$schema",
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
SENSITIVE_NAME = re.compile(r"(?i)(token|password|passwd|secret|api[_-]?key|authorization)")
SENSITIVE_VALUE = re.compile(r"(?i)(bearer\s+\S{12,}|(?:api[_-]?key|token|secret|password)\s*[:=]\s*['\"]?\S{12,})")
PLUGIN_VARIABLE = re.compile(r"\$\{PLUGIN_(?:ROOT|DATA)\}")
REVERSE_DOMAIN = re.compile(
    r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+",
    re.IGNORECASE,
)
HTTP_HEADER_NAME = re.compile(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+")
INVALID_HTTP_HEADER_VALUE = re.compile(r"[\x00-\x08\x0A-\x1F\x7F]")
REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


class DuplicateJsonKey(ValueError):
    pass


class UniqueSafeLoader(yaml.SafeLoader):
    pass


def _construct_unique_mapping(
    loader: UniqueSafeLoader, node: yaml.nodes.MappingNode, deep: bool = False
) -> dict[Any, Any]:
    loader.flatten_mapping(node)
    result: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"duplicate key {key!r}",
                key_node.start_mark,
            )
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueSafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKey(f"duplicate key {key!r}")
        result[key] = value
    return result


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_json_object)


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _relative(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _is_link_or_reparse(path: Path) -> bool:
    try:
        metadata = path.lstat()
    except OSError:
        return False
    return stat.S_ISLNK(metadata.st_mode) or bool(
        getattr(metadata, "st_file_attributes", 0) & REPARSE_POINT
    )


def _contained_path(root: Path, path: Path, strict: bool = True) -> Path:
    resolved_root = root.resolve(strict=True)
    resolved_path = path.resolve(strict=strict)
    try:
        resolved_path.relative_to(resolved_root)
    except ValueError as exc:
        raise ValueError("resolves outside the plugin root") from exc
    return resolved_path


def _issue(
    issues: list[dict[str, str]], severity: str, code: str, path: str, message: str
) -> None:
    issues.append(
        {"severity": severity, "code": code, "path": path, "message": message}
    )


def _validate_package_tree(root: Path, issues: list[dict[str, str]]) -> None:
    pending = [root]
    while pending:
        directory = pending.pop()
        try:
            children = sorted(directory.iterdir(), key=lambda item: item.name.casefold())
        except OSError as exc:
            _issue(
                issues,
                "error",
                "package-tree-unreadable",
                _relative(directory, root),
                f"Cannot inspect package path: {exc}.",
            )
            continue

        for child in children:
            if child.parent == root and child.name.casefold() == ".git":
                continue
            if _is_link_or_reparse(child):
                try:
                    _contained_path(root, child)
                except (OSError, ValueError) as exc:
                    _issue(
                        issues,
                        "error",
                        "package-path-escape",
                        _relative(child, root),
                        f"Package path {exc}.",
                    )
                continue
            try:
                if child.is_dir():
                    pending.append(child)
                elif not child.is_file():
                    _issue(
                        issues,
                        "error",
                        "package-path-not-regular",
                        _relative(child, root),
                        "Package entries must be regular files or directories.",
                    )
            except OSError as exc:
                _issue(
                    issues,
                    "error",
                    "package-path-unreadable",
                    _relative(child, root),
                    f"Cannot inspect package path: {exc}.",
                )


def _schema(path: Path) -> dict[str, Any]:
    value = _load_json(path)
    if not isinstance(value, dict):
        raise ValueError("schema root must be a JSON object")
    jsonschema.Draft202012Validator.check_schema(value)
    return value


def _schema_issues(
    instance: Any, schema: dict[str, Any], label: str
) -> list[tuple[str, str]]:
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(
        validator.iter_errors(instance),
        key=lambda error: (tuple(str(part) for part in error.absolute_path), error.message),
    )
    return [
        (
            f"{label}/{('/'.join(str(part) for part in error.absolute_path))}".rstrip("/"),
            error.message,
        )
        for error in errors
    ]


def _skill_name_valid(value: str) -> bool:
    return bool(
        1 <= len(value) <= 64
        and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value)
        and not any(reserved in value for reserved in ("anthropic", "claude"))
    )


def _frontmatter(text: str) -> dict[str, Any]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must begin with YAML frontmatter delimited by ---")
    closing = next(
        (index for index in range(1, len(lines)) if lines[index].strip() == "---"),
        None,
    )
    if closing is None:
        raise ValueError("SKILL.md YAML frontmatter has no closing --- delimiter")
    value = yaml.load("\n".join(lines[1:closing]), Loader=UniqueSafeLoader)
    if not isinstance(value, dict):
        raise ValueError("SKILL.md frontmatter must be a YAML mapping")
    return value


def _validate_skill(
    root: Path, skill_dir: Path, issues: list[dict[str, str]]
) -> None:
    relative_skill = _relative(skill_dir, root)
    try:
        resolved_skill = _contained_path(root, skill_dir)
    except (OSError, ValueError) as exc:
        _issue(
            issues,
            "error",
            "skill-path-escape",
            relative_skill,
            f"Skill directory {exc}.",
        )
        return

    skill_file = resolved_skill / "SKILL.md"
    try:
        resolved_file = _contained_path(root, skill_file)
        if not resolved_file.is_file():
            raise ValueError("SKILL.md must resolve to a regular file")
        text = resolved_file.read_text(encoding="utf-8")
        metadata = _frontmatter(text)
    except (OSError, UnicodeError, ValueError, TypeError, yaml.YAMLError) as exc:
        _issue(
            issues,
            "error",
            "invalid-skill-frontmatter",
            f"{relative_skill}/SKILL.md",
            str(exc),
        )
        return

    name = metadata.get("name")
    if not isinstance(name, str) or not _skill_name_valid(name):
        _issue(
            issues,
            "error",
            "invalid-skill-name",
            f"{relative_skill}/SKILL.md",
            "name must be 1-64 lowercase alphanumeric/hyphen characters, without leading, trailing, or consecutive hyphens.",
        )
    elif name != skill_dir.name:
        _issue(
            issues,
            "error",
            "skill-name-directory-mismatch",
            f"{relative_skill}/SKILL.md",
            "frontmatter name must match the skill directory name.",
        )

    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip():
        _issue(
            issues,
            "error",
            "missing-skill-description",
            f"{relative_skill}/SKILL.md",
            "description must be a non-empty string.",
        )
    elif len(description) > 1024:
        _issue(
            issues,
            "error",
            "skill-description-too-long",
            f"{relative_skill}/SKILL.md",
            "description exceeds the 1024-character Agent Skills limit.",
        )

    license_value = metadata.get("license")
    if license_value is not None and not isinstance(license_value, str):
        _issue(
            issues,
            "error",
            "invalid-skill-license",
            f"{relative_skill}/SKILL.md",
            "license must be a string when present.",
        )

    compatibility = metadata.get("compatibility")
    if compatibility is not None and (
        not isinstance(compatibility, str)
        or not compatibility.strip()
        or len(compatibility) > 500
    ):
        _issue(
            issues,
            "error",
            "invalid-skill-compatibility",
            f"{relative_skill}/SKILL.md",
            "compatibility must be a non-empty string of at most 500 characters.",
        )

    skill_metadata = metadata.get("metadata")
    if skill_metadata is not None and (
        not isinstance(skill_metadata, dict)
        or any(
            not isinstance(key, str) or not isinstance(value, str)
            for key, value in skill_metadata.items()
        )
    ):
        _issue(
            issues,
            "error",
            "invalid-skill-metadata",
            f"{relative_skill}/SKILL.md",
            "metadata must be a mapping of string keys to string values.",
        )

    allowed_tools = metadata.get("allowed-tools")
    if allowed_tools is not None and not isinstance(allowed_tools, str):
        _issue(
            issues,
            "error",
            "invalid-allowed-tools",
            f"{relative_skill}/SKILL.md",
            "allowed-tools must be a string when present.",
        )

    line_count = len(text.splitlines())
    if line_count > 500:
        _issue(
            issues,
            "error",
            "skill-over-hard-line-budget",
            f"{relative_skill}/SKILL.md",
            "SKILL.md exceeds the 500-line package limit; move supporting detail into references/.",
        )
    elif line_count > 300:
        _issue(
            issues,
            "warning",
            "skill-over-recommended-line-budget",
            f"{relative_skill}/SKILL.md",
            "SKILL.md exceeds the recommended 300-line budget; consider progressive disclosure.",
        )

    for optional_dir in ("assets", "references", "scripts"):
        directory = resolved_skill / optional_dir
        if not os.path.lexists(directory):
            continue
        try:
            _contained_path(root, directory)
        except (OSError, ValueError) as exc:
            _issue(
                issues,
                "error",
                "skill-resource-path-escape",
                f"{relative_skill}/{optional_dir}",
                f"Resource directory {exc}.",
            )


def _is_loopback_host(host: str) -> bool:
    if host.casefold() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host.strip("[]")).is_loopback
    except ValueError:
        return False


def _validate_mcp_server(
    root: Path,
    name: str,
    server: Any,
    issues: list[dict[str, str]],
) -> None:
    path = f"mcp.json/mcpServers/{name}"
    if not isinstance(server, dict):
        return

    server_type = server.get("type")
    if server_type == "stdio":
        command = server.get("command")
        if isinstance(command, str):
            if PLUGIN_VARIABLE.search(command):
                _issue(
                    issues,
                    "error",
                    "mcp-command-variable-invalid",
                    path,
                    "PLUGIN_ROOT and PLUGIN_DATA are not expanded in command.",
                )
            if command != command.strip() or any(character.isspace() for character in command):
                _issue(
                    issues,
                    "error",
                    "mcp-command-not-one-token",
                    path,
                    "stdio command must be one executable token, not a shell command string.",
                )
            elif command.startswith("./"):
                relative_command = command[2:]
                command_parts = PurePosixPath(relative_command).parts
                if (
                    "\\" in command
                    or not relative_command
                    or any(
                        part in {"", ".", ".."}
                        for part in relative_command.split("/")
                    )
                    or PurePosixPath(relative_command).is_absolute()
                ):
                    _issue(
                        issues,
                        "error",
                        "mcp-command-not-portable",
                        path,
                        "plugin-relative command paths must use forward slashes.",
                    )
                else:
                    command_path = root.joinpath(*command_parts)
                    try:
                        resolved = _contained_path(root, command_path)
                        if not resolved.is_file():
                            raise ValueError("does not resolve to a regular file")
                    except (OSError, ValueError) as exc:
                        _issue(
                            issues,
                            "error",
                            "mcp-command-path-invalid",
                            path,
                            f"plugin-relative command {exc}.",
                        )
            elif "/" in command or "\\" in command:
                _issue(
                    issues,
                    "error",
                    "mcp-command-not-portable",
                    path,
                    "Executable paths must use a ./ plugin-relative path; otherwise command must be one bare token.",
                )

        cwd = server.get("cwd")
        if isinstance(cwd, str):
            if "\\" in cwd or any(part == ".." for part in cwd.split("/")):
                _issue(
                    issues,
                    "error",
                    "mcp-cwd-traversal",
                    path,
                    "cwd must use forward slashes and must not traverse above its allowed root.",
                )
            elif cwd.startswith("./"):
                suffix = cwd[2:]
                parts = PurePosixPath(suffix).parts
                if (
                    not suffix
                    or PurePosixPath(suffix).is_absolute()
                    or any(part in {"", ".", ".."} for part in suffix.split("/"))
                ):
                    _issue(
                        issues,
                        "error",
                        "mcp-cwd-path-invalid",
                        path,
                        "plugin-relative cwd must not contain empty, dot, or parent path segments.",
                    )
                else:
                    try:
                        resolved = _contained_path(root, root.joinpath(*parts))
                        if not resolved.is_dir():
                            raise ValueError("does not resolve to a directory")
                    except (OSError, ValueError) as exc:
                        _issue(
                            issues,
                            "error",
                            "mcp-cwd-path-invalid",
                            path,
                            f"plugin-relative cwd {exc}.",
                        )
            elif cwd == "${PLUGIN_ROOT}" or cwd.startswith("${PLUGIN_ROOT}/"):
                suffix = cwd[len("${PLUGIN_ROOT}") :]
                segments = suffix[1:].split("/") if suffix else []
                if suffix and any(part in {"", ".", ".."} for part in segments):
                    _issue(
                        issues,
                        "error",
                        "mcp-cwd-path-invalid",
                        path,
                        "PLUGIN_ROOT cwd suffix must not contain empty, dot, or parent path segments.",
                    )
                else:
                    cwd_path = root.joinpath(*segments) if segments else root
                    try:
                        resolved = _contained_path(root, cwd_path)
                        if not resolved.is_dir():
                            raise ValueError("does not resolve to a directory")
                    except (OSError, ValueError) as exc:
                        _issue(
                            issues,
                            "error",
                            "mcp-cwd-path-invalid",
                            path,
                            f"PLUGIN_ROOT cwd {exc}.",
                        )
            elif cwd == "${PLUGIN_DATA}" or cwd.startswith("${PLUGIN_DATA}/"):
                suffix = cwd[len("${PLUGIN_DATA}") :]
                segments = suffix[1:].split("/") if suffix else []
                if suffix and any(part in {"", ".", ".."} for part in segments):
                    _issue(
                        issues,
                        "error",
                        "mcp-data-cwd-invalid",
                        path,
                        "PLUGIN_DATA cwd suffix must not contain empty, dot, or parent path segments.",
                    )
            else:
                _issue(
                    issues,
                    "error",
                    "mcp-cwd-path-invalid",
                    path,
                    "cwd must be plugin-relative, ${PLUGIN_ROOT}-rooted, or ${PLUGIN_DATA}-rooted.",
                )

        environment = server.get("env", {})
        if isinstance(environment, dict):
            for key, value in environment.items():
                if isinstance(key, str) and key.casefold() in {"plugin_root", "plugin_data"}:
                    _issue(
                        issues,
                        "error",
                        "mcp-reserved-environment-name",
                        path,
                        "PLUGIN_ROOT and PLUGIN_DATA are reserved client-provided environment variables.",
                    )
                if (
                    isinstance(key, str)
                    and SENSITIVE_NAME.search(key)
                    and isinstance(value, str)
                ):
                    _issue(
                        issues,
                        "error",
                        "mcp-embedded-credential",
                        path,
                        "stdio environment appears to contain a credential; use client-managed authorization instead.",
                    )
    elif server_type in {"streamable-http", "sse"}:
        endpoint = server.get("url")
        if isinstance(endpoint, str):
            if PLUGIN_VARIABLE.search(endpoint):
                _issue(
                    issues,
                    "error",
                    "mcp-url-variable-invalid",
                    path,
                    "PLUGIN_ROOT and PLUGIN_DATA are not expanded in remote URLs.",
                )
            try:
                parsed = urlsplit(endpoint)
                host = parsed.hostname or ""
                _ = parsed.port
                if (
                    parsed.scheme not in {"http", "https"}
                    or not host
                    or parsed.username is not None
                    or parsed.password is not None
                    or parsed.fragment
                ):
                    raise ValueError("URL must be absolute HTTP(S), with no user information or fragment")
                if parsed.scheme == "http" and not _is_loopback_host(host):
                    raise ValueError("non-loopback MCP endpoints must use HTTPS")
                if any(
                    SENSITIVE_NAME.search(key)
                    for key, _ in parse_qsl(parsed.query, keep_blank_values=True)
                ):
                    raise ValueError("URL query appears to contain a credential")
            except ValueError as exc:
                _issue(
                    issues,
                    "error",
                    "mcp-http-url-invalid",
                    path,
                    str(exc),
                )

        headers = server.get("headers", {})
        if isinstance(headers, dict):
            normalized = [key.casefold() for key in headers if isinstance(key, str)]
            if len(normalized) != len(set(normalized)):
                _issue(
                    issues,
                    "error",
                    "mcp-duplicate-header",
                    path,
                    "HTTP header names must be unique without regard to case.",
                )
            for key, value in headers.items():
                if (
                    not isinstance(key, str)
                    or not HTTP_HEADER_NAME.fullmatch(key)
                    or not isinstance(value, str)
                    or INVALID_HTTP_HEADER_VALUE.search(value)
                ):
                    _issue(
                        issues,
                        "error",
                        "mcp-header-invalid",
                        path,
                        "HTTP headers must use valid token names and values without disallowed control characters.",
                    )
                if (
                    isinstance(key, str)
                    and isinstance(value, str)
                    and (
                        SENSITIVE_NAME.search(key)
                        or SENSITIVE_VALUE.search(value)
                        or PLUGIN_VARIABLE.search(key)
                        or PLUGIN_VARIABLE.search(value)
                    )
                ):
                    _issue(
                        issues,
                        "error",
                        "mcp-embedded-credential",
                        path,
                        "HTTP headers are package-visible and must not contain credentials or plugin-variable placeholders.",
                    )


def _registration_references(root: Path) -> list[str]:
    found: set[str] = set()
    current = root
    for depth in range(4):
        for relative in REGISTRATION_PATHS:
            candidate = current / Path(relative)
            if candidate.is_file():
                found.add(candidate.as_posix())
        if depth == 3 or current.parent == current:
            break
        current = current.parent
    return sorted(found, key=str.casefold)


def validate_package(package_root: str | Path) -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    requested_root = Path(package_root).expanduser().absolute()
    if not requested_root.is_dir():
        _issue(issues, "error", "plugin-root-missing", str(requested_root), "plugin root must be a directory.")
        return {"status": "FAIL", "root": str(requested_root), "issues": issues, "registrationReferences": []}
    if _is_link_or_reparse(requested_root):
        _issue(issues, "error", "plugin-root-reparse-point", str(requested_root), "plugin root must not be a symlink or reparse point.")
        return {"status": "FAIL", "root": str(requested_root), "issues": issues, "registrationReferences": []}

    root = requested_root.resolve(strict=True)
    _validate_package_tree(root, issues)
    plugin_file = root / "plugin.json"
    manifest: Any = None
    manifest_loaded = False
    try:
        _contained_path(root, plugin_file)
        if not plugin_file.is_file():
            raise ValueError("plugin.json must resolve to a regular file")
        manifest = _load_json(plugin_file)
        manifest_loaded = True
    except (OSError, UnicodeError, json.JSONDecodeError, DuplicateJsonKey, ValueError) as exc:
        _issue(issues, "error", "plugin-manifest-unreadable", "plugin.json", f"Cannot read valid plugin.json: {exc}")

    if manifest_loaded:
        try:
            plugin_schema = _schema(PLUGIN_SCHEMA_PATH)
            schema_manifest = manifest
            if isinstance(manifest, dict):
                schema_manifest = {}
                for key, value in manifest.items():
                    if key not in PLUGIN_MANIFEST_FIELDS:
                        _issue(
                            issues,
                            "warning",
                            "plugin-manifest-unknown-field",
                            f"plugin.json/{key}",
                            "Unknown top-level field is ignored by Agent Plugins v1.0.0.",
                        )
                        continue
                    if key == "extensions" and not isinstance(value, dict):
                        _issue(
                            issues,
                            "warning",
                            "plugin-extensions-not-object",
                            "plugin.json/extensions",
                            "Non-object extensions field is ignored by Agent Plugins v1.0.0.",
                        )
                        continue
                    schema_manifest[key] = value

            for path, message in _schema_issues(schema_manifest, plugin_schema, "plugin.json"):
                _issue(issues, "error", "plugin-manifest-schema", path, message)
            if isinstance(manifest, dict) and isinstance(manifest.get("extensions"), dict):
                for namespace in manifest["extensions"]:
                    if not isinstance(namespace, str) or not REVERSE_DOMAIN.fullmatch(namespace):
                        _issue(
                            issues,
                            "error",
                            "plugin-extension-namespace-invalid",
                            "plugin.json/extensions",
                            "extension keys must use reverse-domain namespaces.",
                        )
        except (OSError, ValueError, json.JSONDecodeError, DuplicateJsonKey, jsonschema.SchemaError) as exc:
            _issue(issues, "error", "plugin-schema-unavailable", str(PLUGIN_SCHEMA_PATH), f"Cannot load the vendored manifest schema: {exc}")
            plugin_schema = None
    else:
        plugin_schema = None

    skills_root = root / "skills"
    discovered_skills: list[str] = []
    if os.path.lexists(skills_root):
        try:
            resolved_skills_root = _contained_path(root, skills_root)
            if not resolved_skills_root.is_dir():
                raise ValueError("fixed skills/ location must be a directory")
            seen: dict[str, str] = {}
            for child in sorted(resolved_skills_root.iterdir(), key=lambda item: item.name.casefold()):
                if not child.is_dir():
                    _issue(
                        issues,
                        "warning",
                        "non-directory-in-skills-root",
                        _relative(child, root),
                        "Agent Plugins discovers skills only from immediate child directories; this entry is ignored.",
                    )
                    continue
                try:
                    _contained_path(root, child)
                except (OSError, ValueError) as exc:
                    _issue(
                        issues,
                        "error",
                        "skill-directory-escape",
                        _relative(child, root),
                        f"Skill directory {exc}.",
                    )
                    continue
                folded = child.name.casefold()
                previous = seen.get(folded)
                if previous is not None:
                    _issue(
                        issues,
                        "error",
                        "duplicate-skill-directory",
                        _relative(child, root),
                        f"Skill directory name conflicts with {previous!r} on case-insensitive filesystems.",
                    )
                    continue
                seen[folded] = child.name
                skill_file = child / "SKILL.md"
                if not os.path.lexists(skill_file):
                    _issue(
                        issues,
                        "warning",
                        "skill-not-discovered",
                        _relative(child, root),
                        "Immediate child directory has no SKILL.md and is not discovered as a skill.",
                    )
                    continue
                discovered_skills.append(child.name)
                _validate_skill(root, child, issues)
        except (OSError, ValueError) as exc:
            _issue(issues, "error", "skills-location-invalid", "skills", str(exc))

    mcp_file = root / "mcp.json"
    if os.path.lexists(mcp_file):
        mcp_config: Any = None
        mcp_loaded = False
        try:
            _contained_path(root, mcp_file)
            if not mcp_file.is_file():
                raise ValueError("mcp.json must resolve to a regular file")
            mcp_config = _load_json(mcp_file)
            mcp_loaded = True
        except (OSError, UnicodeError, json.JSONDecodeError, DuplicateJsonKey, ValueError) as exc:
            _issue(issues, "error", "mcp-config-unreadable", "mcp.json", f"MCP disabled: cannot read valid mcp.json: {exc}")

        if mcp_loaded:
            try:
                mcp_schema = _schema(MCP_SCHEMA_PATH)
                if (
                    isinstance(manifest, dict)
                    and isinstance(mcp_config, dict)
                    and manifest.get("$schema") != mcp_config.get("$schema")
                ):
                    _issue(
                        issues,
                        "error",
                        "mcp-plugin-version-mismatch",
                        "mcp.json/$schema",
                        "mcp.json and plugin.json must target the same Agent Plugins version.",
                    )
                root_config = dict(mcp_config) if isinstance(mcp_config, dict) else mcp_config
                if isinstance(root_config, dict) and isinstance(root_config.get("mcpServers"), dict):
                    root_config["mcpServers"] = {}
                root_errors = _schema_issues(root_config, mcp_schema, "mcp.json")
                for path, message in root_errors:
                    _issue(issues, "error", "mcp-config-schema", path, f"MCP disabled: {message}")

                if not root_errors and isinstance(mcp_config, dict):
                    servers = mcp_config.get("mcpServers")
                    if isinstance(servers, dict):
                        server_schema = {
                            "$schema": mcp_schema["$schema"],
                            "$defs": mcp_schema["$defs"],
                            "$ref": "#/$defs/server",
                        }
                        for name, server in servers.items():
                            server_path = f"mcp.json/mcpServers/{name}"
                            entry_issues = _schema_issues(server, server_schema, server_path)
                            if entry_issues:
                                for path, message in entry_issues:
                                    _issue(issues, "error", "mcp-server-invalid", path, f"Server entry ignored: {message}")
                            else:
                                _validate_mcp_server(root, name, server, issues)
            except (OSError, ValueError, json.JSONDecodeError, DuplicateJsonKey, jsonschema.SchemaError, KeyError, TypeError) as exc:
                _issue(issues, "error", "mcp-schema-unavailable", str(MCP_SCHEMA_PATH), f"MCP disabled: cannot validate the vendored MCP schema: {exc}")

    errors = sum(issue["severity"] == "error" for issue in issues)
    warnings = sum(issue["severity"] == "warning" for issue in issues)
    return {
        "status": "PASS" if errors == 0 else "FAIL",
        "root": str(root),
        "discoveredSkills": sorted(discovered_skills, key=str.casefold),
        "issues": issues,
        "summary": {"errors": errors, "warnings": warnings},
        "registrationReferences": _registration_references(root),
    }


def _init_plan(
    target: str | Path, name: str, description: str, author_name: str | None
) -> dict[str, Any]:
    requested = Path(target).expanduser().absolute()
    if not requested.name or requested.parent == requested:
        raise ValueError("target must be a new plugin directory, not a filesystem root")
    if not requested.parent.is_dir():
        raise ValueError("target parent must already exist; create it explicitly before initialization")
    parent = requested.parent.resolve(strict=True)
    resolved_target = parent / requested.name
    if os.path.lexists(resolved_target):
        raise ValueError("target already exists; initialization never overwrites an existing directory")
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", name) or "--" in name or ".." in name or len(name) > 64:
        raise ValueError("plugin name must follow Agent Plugins lowercase name constraints")
    if not description.strip():
        raise ValueError("plugin description must not be empty")

    manifest: dict[str, Any] = {
        "$schema": PLUGIN_SCHEMA_URL,
        "name": name,
        "version": "0.1.0",
        "description": description.strip(),
    }
    if author_name and author_name.strip():
        manifest["author"] = {"name": author_name.strip()}
    content = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    lines = content.splitlines(keepends=True)
    diff = "".join(
        difflib.unified_diff(
            [],
            lines,
            fromfile="/dev/null",
            tofile="plugin.json",
        )
    )
    plan_data = {
        "operation": "init",
        "target": str(resolved_target),
        "directories": ["skills"],
        "files": [{"path": "plugin.json", "content": content}],
    }
    plan_hash = hashlib.sha256(_canonical_json(plan_data).encode("utf-8")).hexdigest()
    return {
        **plan_data,
        "files": [{"path": "plugin.json", "content": content, "diff": diff}],
        "approvalHash": plan_hash,
    }


def _approval_directory(override: Path | None = None) -> Path:
    if override is not None:
        base = override
        base.mkdir(parents=True, exist_ok=True)
        if _is_link_or_reparse(base):
            raise ValueError("approval state directory must not be a symlink or reparse point")
        return base

    current = Path.home()
    for part in (".copilot", "agent-skill-maintainer", "approvals"):
        current = current / part
        if os.path.lexists(current):
            if _is_link_or_reparse(current) or not current.is_dir():
                raise ValueError("approval state path contains a non-directory, symlink, or reparse point")
        else:
            current.mkdir()
    return current


def _reserve_approval(plan_hash: str, override: Path | None = None) -> Path:
    state = _approval_directory(override)
    token_path = state / plan_hash
    try:
        descriptor = os.open(token_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("approval hash has already been consumed") from exc
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write("reserved\n")
    except OSError as write_error:
        try:
            token_path.unlink()
        except FileNotFoundError:
            pass
        except OSError as cleanup_error:
            raise OSError(
                f"approval reservation write failed and its state could not be cleared: {cleanup_error}"
            ) from write_error
        raise
    return token_path


def _validate_staged_package(stage: Path) -> None:
    result = validate_package(stage)
    if result["status"] != "PASS":
        details = "; ".join(
            f"{item['path']}: {item['message']}"
            for item in result["issues"]
            if item["severity"] == "error"
        )
        raise ValueError(f"staged package failed validation: {details}")


def _apply_init(
    target: str | Path,
    name: str,
    description: str,
    author_name: str | None,
    approval: str,
    approval_root: Path | None = None,
) -> dict[str, Any]:
    plan = _init_plan(target, name, description, author_name)
    if approval != plan["approvalHash"]:
        raise ValueError("approval hash does not match the current target and plan")
    reservation = _reserve_approval(approval, approval_root)

    target_path = Path(plan["target"])
    stage: Path | None = None
    created = False
    try:
        stage = Path(tempfile.mkdtemp(prefix=".agent-plugin-init-", dir=target_path.parent))
        (stage / "skills").mkdir()
        (stage / "plugin.json").write_text(
            plan["files"][0]["content"], encoding="utf-8", newline="\n"
        )
        _validate_staged_package(stage)
        if os.path.lexists(target_path):
            raise ValueError("target appeared after preview; no files were applied")
        os.rename(stage, target_path)
        created = True
    finally:
        cleanup_error: OSError | None = None
        if stage is not None and stage.exists():
            try:
                shutil.rmtree(stage)
            except OSError as exc:
                cleanup_error = exc
        if not created:
            try:
                reservation.unlink()
            except FileNotFoundError:
                pass
            except OSError as exc:
                cleanup_error = cleanup_error or exc
        if cleanup_error is not None:
            raise OSError(
                f"initialization cleanup failed: {cleanup_error}"
            ) from cleanup_error
    return {
        "status": "CREATED",
        "target": str(target_path),
        "approvalHash": approval,
        "files": ["plugin.json"],
        "directories": ["skills"],
        "validation": "PASS",
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Initialize or validate a skills-first Agent Plugin package."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for command in ("check", "validate"):
        subparser = subparsers.add_parser(command, help="Run read-only package checks.")
        subparser.add_argument("plugin_root", type=Path)

    init = subparsers.add_parser("init", help="Preview or initialize a new plugin package.")
    init.add_argument("plugin_root", type=Path)
    init.add_argument("--name", required=True)
    init.add_argument("--description", required=True)
    init.add_argument("--author-name")
    approval = init.add_mutually_exclusive_group(required=True)
    approval.add_argument("--dry-run", action="store_true")
    approval.add_argument("--approve")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command in {"check", "validate"}:
            result = validate_package(args.plugin_root)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["status"] == "PASS" else 2

        plan = _init_plan(
            args.plugin_root,
            args.name,
            args.description,
            args.author_name,
        )
        if args.dry_run:
            print(json.dumps({"status": "PLANNED", **plan}, ensure_ascii=False, indent=2))
            return 0
        result = _apply_init(
            args.plugin_root,
            args.name,
            args.description,
            args.author_name,
            args.approve,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
