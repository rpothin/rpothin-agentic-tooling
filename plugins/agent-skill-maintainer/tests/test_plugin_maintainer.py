from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
SCRIPT = (
    PLUGIN_ROOT
    / "skills"
    / "agent-plugin-maintainer"
    / "scripts"
    / "plugin_maintainer.py"
)
SPEC = importlib.util.spec_from_file_location("plugin_maintainer", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
plugin_maintainer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plugin_maintainer)


def write_package(root: Path, *, skill_name: str = "example-skill") -> None:
    (root / "skills" / skill_name).mkdir(parents=True)
    manifest = {
        "$schema": plugin_maintainer.PLUGIN_SCHEMA_URL,
        "name": "example-plugin",
        "version": "1.0.0",
        "description": "Example plugin.",
    }
    (root / "plugin.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (root / "skills" / skill_name / "SKILL.md").write_text(
        "---\n"
        f"name: {skill_name}\n"
        "description: A useful example skill. Use when testing package validation.\n"
        "metadata:\n"
        "  author: test\n"
        "---\n\n"
        "# Example\n",
        encoding="utf-8",
    )


class PluginValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "plugin"
        self.root.mkdir()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_valid_skills_only_package_passes(self) -> None:
        write_package(self.root)
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(["example-skill"], result["discoveredSkills"])
        self.assertEqual([], result["issues"])

    def test_missing_optional_skills_directory_is_valid(self) -> None:
        manifest = {
            "$schema": plugin_maintainer.PLUGIN_SCHEMA_URL,
            "name": "example-plugin",
            "version": "1.0.0",
            "description": "Example plugin.",
        }
        (self.root / "plugin.json").write_text(json.dumps(manifest), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual("PASS", result["status"])
        self.assertEqual([], result["discoveredSkills"])

    def test_unknown_manifest_field_is_reported_but_ignored(self) -> None:
        write_package(self.root)
        manifest_path = self.root / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["skills"] = ["example-skill"]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual("PASS", result["status"])
        self.assertIn(
            "plugin-manifest-unknown-field",
            {issue["code"] for issue in result["issues"]},
        )

    def test_non_object_extensions_field_is_reported_but_ignored(self) -> None:
        write_package(self.root)
        manifest_path = self.root / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["extensions"] = ["not-an-object"]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual("PASS", result["status"])
        self.assertIn(
            "plugin-extensions-not-object",
            {issue["code"] for issue in result["issues"]},
        )

    def test_non_object_manifest_is_rejected(self) -> None:
        (self.root / "plugin.json").write_text("null", encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual("FAIL", result["status"])
        self.assertIn(
            "plugin-manifest-schema",
            {issue["code"] for issue in result["issues"]},
        )

    def test_extension_namespace_must_be_reverse_domain(self) -> None:
        write_package(self.root)
        manifest_path = self.root / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["extensions"] = {"Copilot": {"someSetting": True}}
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "plugin-extension-namespace-invalid",
            {issue["code"] for issue in result["issues"]},
        )

    def test_reverse_domain_extension_namespace_passes(self) -> None:
        write_package(self.root)
        manifest_path = self.root / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["extensions"] = {"com.github.copilot": {"enabled": True}}
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual("PASS", result["status"])

    def test_duplicate_manifest_json_key_is_rejected(self) -> None:
        write_package(self.root)
        (self.root / "plugin.json").write_text(
            '{"$schema":"x","name":"first","name":"second"}',
            encoding="utf-8",
        )
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "plugin-manifest-unreadable",
            {issue["code"] for issue in result["issues"]},
        )

    def test_invalid_skill_does_not_hide_valid_sibling(self) -> None:
        write_package(self.root)
        bad_skill = self.root / "skills" / "bad-skill"
        bad_skill.mkdir()
        (bad_skill / "SKILL.md").write_text(
            "---\nname: wrong-name\ndescription: broken\n---\n",
            encoding="utf-8",
        )
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual(["bad-skill", "example-skill"], result["discoveredSkills"])
        self.assertIn(
            "skill-name-directory-mismatch",
            {issue["code"] for issue in result["issues"]},
        )

    def test_reserved_skill_name_is_rejected(self) -> None:
        write_package(self.root, skill_name="claude-skill")
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "invalid-skill-name",
            {issue["code"] for issue in result["issues"]},
        )

    def test_duplicate_skill_frontmatter_keys_are_rejected(self) -> None:
        write_package(self.root)
        skill_file = self.root / "skills" / "example-skill" / "SKILL.md"
        skill_file.write_text(
            "---\n"
            "name: example-skill\n"
            "name: duplicate\n"
            "description: A duplicate-key skill.\n"
            "---\n",
            encoding="utf-8",
        )
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "invalid-skill-frontmatter",
            {issue["code"] for issue in result["issues"]},
        )

    def test_nested_skill_is_not_discovered(self) -> None:
        write_package(self.root)
        nested = self.root / "skills" / "group" / "nested"
        nested.mkdir(parents=True)
        (nested / "SKILL.md").write_text(
            "---\nname: nested\ndescription: Nested skill.\n---\n",
            encoding="utf-8",
        )
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual(["example-skill"], result["discoveredSkills"])
        self.assertIn(
            "skill-not-discovered",
            {issue["code"] for issue in result["issues"]},
        )

    def test_mcp_server_errors_are_isolated(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": plugin_maintainer.MCP_SCHEMA_URL,
            "mcpServers": {
                "good": {
                    "type": "stdio",
                    "command": "python",
                    "cwd": "${PLUGIN_ROOT}",
                },
                "bad": {"type": "unsupported"},
            },
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual(["example-skill"], result["discoveredSkills"])
        self.assertIn(
            "mcp-server-invalid",
            {issue["code"] for issue in result["issues"]},
        )
        self.assertNotIn(
            "mcp-cwd-path-invalid",
            {issue["code"] for issue in result["issues"]},
        )

    def test_invalid_mcp_root_disables_all_server_entries(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": plugin_maintainer.MCP_SCHEMA_URL,
            "unsupportedRootField": True,
            "mcpServers": {"bad": {"type": "unsupported"}},
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        codes = {issue["code"] for issue in result["issues"]}
        self.assertIn("mcp-config-schema", codes)
        self.assertNotIn("mcp-server-invalid", codes)
        self.assertEqual(["example-skill"], result["discoveredSkills"])

    def test_mcp_version_mismatch_disables_mcp_only(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": "https://agent-plugins.org/schemas/2.0.0/mcp.schema.json",
            "mcpServers": {},
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        codes = {issue["code"] for issue in result["issues"]}
        self.assertIn("mcp-plugin-version-mismatch", codes)
        self.assertIn("mcp-config-schema", codes)
        self.assertEqual(["example-skill"], result["discoveredSkills"])

    def test_client_reserved_environment_names_are_case_insensitive(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": plugin_maintainer.MCP_SCHEMA_URL,
            "mcpServers": {
                "server": {
                    "type": "stdio",
                    "command": "python",
                    "env": {"plugin_root": "overridden"},
                }
            },
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "mcp-reserved-environment-name",
            {issue["code"] for issue in result["issues"]},
        )

    def test_non_loopback_http_mcp_requires_tls(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": plugin_maintainer.MCP_SCHEMA_URL,
            "mcpServers": {
                "remote": {
                    "type": "streamable-http",
                    "url": "http://example.com/mcp",
                }
            },
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "mcp-http-url-invalid",
            {issue["code"] for issue in result["issues"]},
        )

    def test_malformed_mcp_url_port_is_rejected(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": plugin_maintainer.MCP_SCHEMA_URL,
            "mcpServers": {
                "remote": {
                    "type": "streamable-http",
                    "url": "https://example.com:not-a-port/mcp",
                }
            },
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "mcp-http-url-invalid",
            {issue["code"] for issue in result["issues"]},
        )

    def test_mcp_credentials_are_rejected_in_headers_and_url_queries(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": plugin_maintainer.MCP_SCHEMA_URL,
            "mcpServers": {
                "header": {
                    "type": "streamable-http",
                    "url": "https://example.com/mcp",
                    "headers": {"Authorization": "${PLUGIN_DATA}/token"},
                },
                "query": {
                    "type": "sse",
                    "url": "https://example.com/mcp?token=not-empty",
                },
            },
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertGreaterEqual(
            sum(issue["code"] == "mcp-embedded-credential" for issue in result["issues"]),
            1,
        )
        self.assertIn(
            "mcp-http-url-invalid",
            {issue["code"] for issue in result["issues"]},
        )

    def test_invalid_http_header_fields_are_rejected(self) -> None:
        write_package(self.root)
        mcp = {
            "$schema": plugin_maintainer.MCP_SCHEMA_URL,
            "mcpServers": {
                "server": {
                    "type": "streamable-http",
                    "url": "https://example.com/mcp",
                    "headers": {"Bad Header": "value\ninjected"},
                }
            },
        }
        (self.root / "mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "mcp-header-invalid",
            {issue["code"] for issue in result["issues"]},
        )

    def test_bad_mcp_does_not_hide_skills(self) -> None:
        write_package(self.root)
        (self.root / "mcp.json").write_text("{", encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual(["example-skill"], result["discoveredSkills"])
        self.assertIn(
            "mcp-config-unreadable",
            {issue["code"] for issue in result["issues"]},
        )

    def test_non_object_mcp_config_disables_mcp_and_preserves_skills(self) -> None:
        write_package(self.root)
        (self.root / "mcp.json").write_text("null", encoding="utf-8")
        result = plugin_maintainer.validate_package(self.root)
        self.assertEqual(["example-skill"], result["discoveredSkills"])
        self.assertIn(
            "mcp-config-schema",
            {issue["code"] for issue in result["issues"]},
        )

    def test_skill_path_escape_is_rejected(self) -> None:
        write_package(self.root)
        outside = Path(self.temporary.name) / "outside"
        outside.mkdir()
        (outside / "SKILL.md").write_text(
            "---\nname: outside\ndescription: Outside.\n---\n",
            encoding="utf-8",
        )
        link = self.root / "skills" / "outside-skill"
        try:
            os.symlink(outside, link, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symbolic link creation is unavailable on this platform")
        result = plugin_maintainer.validate_package(self.root)
        self.assertIn(
            "skill-directory-escape",
            {issue["code"] for issue in result["issues"]},
        )

    def test_reparse_attribute_is_detected(self) -> None:
        candidate = self.root / "candidate"
        candidate.mkdir()
        reparse_metadata = SimpleNamespace(
            st_mode=stat.S_IFDIR | 0o755,
            st_file_attributes=plugin_maintainer.REPARSE_POINT,
        )
        with patch.object(Path, "lstat", return_value=reparse_metadata):
            self.assertTrue(plugin_maintainer._is_link_or_reparse(candidate))


class PluginInitializationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.target = self.base / "new-plugin"
        self.approvals = self.base / "approvals"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_dry_run_has_no_target_or_approval_writes(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = plugin_maintainer.main(
                [
                    "init",
                    str(self.target),
                    "--name",
                    "new-plugin",
                    "--description",
                    "A new plugin.",
                    "--dry-run",
                ]
            )
        preview = json.loads(stdout.getvalue())
        self.assertEqual(0, code)
        self.assertEqual("PLANNED", preview["status"])
        self.assertIn("+  \"name\": \"new-plugin\",", preview["files"][0]["diff"])
        self.assertFalse(self.target.exists())
        self.assertFalse(self.approvals.exists())

    def test_approval_is_bound_to_plan_and_cannot_be_replayed(self) -> None:
        plan = plugin_maintainer._init_plan(
            self.target, "new-plugin", "A new plugin.", None
        )
        with self.assertRaisesRegex(ValueError, "does not match"):
            plugin_maintainer._apply_init(
                self.target,
                "new-plugin",
                "Changed description.",
                None,
                plan["approvalHash"],
                self.approvals,
            )
        result = plugin_maintainer._apply_init(
            self.target,
            "new-plugin",
            "A new plugin.",
            None,
            plan["approvalHash"],
            self.approvals,
        )
        self.assertEqual("CREATED", result["status"])
        self.assertEqual("PASS", plugin_maintainer.validate_package(self.target)["status"])
        shutil.rmtree(self.target)
        with self.assertRaisesRegex(ValueError, "already been consumed"):
            plugin_maintainer._apply_init(
                self.target,
                "new-plugin",
                "A new plugin.",
                None,
                plan["approvalHash"],
                self.approvals,
            )

    def test_failed_staging_releases_approval_and_leaves_target_unchanged(self) -> None:
        plan = plugin_maintainer._init_plan(
            self.target, "new-plugin", "A new plugin.", None
        )
        with patch.object(plugin_maintainer.tempfile, "mkdtemp", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                plugin_maintainer._apply_init(
                    self.target,
                    "new-plugin",
                    "A new plugin.",
                    None,
                    plan["approvalHash"],
                    self.approvals,
                )
        self.assertFalse(self.target.exists())
        self.assertEqual([], list(self.approvals.iterdir()))
        result = plugin_maintainer._apply_init(
            self.target,
            "new-plugin",
            "A new plugin.",
            None,
            plan["approvalHash"],
            self.approvals,
        )
        self.assertEqual("CREATED", result["status"])

    def test_existing_target_and_authored_files_are_preserved(self) -> None:
        self.target.mkdir()
        marker = self.target / "authored.txt"
        marker.write_text("preserve me", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "already exists"):
            plugin_maintainer._init_plan(
                self.target, "new-plugin", "A new plugin.", None
            )
        self.assertEqual("preserve me", marker.read_text(encoding="utf-8"))

    def test_initialization_requires_existing_parent(self) -> None:
        with self.assertRaisesRegex(ValueError, "parent must already exist"):
            plugin_maintainer._init_plan(
                self.base / "missing-parent" / "new-plugin",
                "new-plugin",
                "A new plugin.",
                None,
            )


if __name__ == "__main__":
    unittest.main()
