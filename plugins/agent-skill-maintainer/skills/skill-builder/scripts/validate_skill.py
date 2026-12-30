#!/usr/bin/env python3
"""validate_skill.py — lint an Agent Skill package against skill-builder rules.

Usage:
    python validate_skill.py <path-to-skill-dir>

Exit code 0 = clean, 1 = warnings only, 2 = errors.

Checks (static, no LLM):
  - SKILL.md exists at the root
  - YAML frontmatter present with `name` and `description`
  - `name` shape: 1-64 chars, [a-z0-9-], no leading/trailing/consecutive hyphens
  - `name` equals the parent directory name
  - `name` does not contain reserved words "anthropic" or "claude"
  - `description`: non-empty, <= 1024 chars, third-person (heuristic: no leading
    "I ", "I'll", "You ", "You'll"; no " I " / " you " tokens outside code)
  - Forbidden human-oriented files: README.md, CHANGELOG.md, INSTALLATION*.md
  - Layout depth: references/, scripts/, assets/ contain files at most one level
    deep
  - SKILL.md line budget: <=500 lines hard cap (error), <=300 recommended (warn)
  - For the skill-builder skill itself, self-budget is <=300 (error).

Stdlib only. Works on Python 3.8+.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import List, Tuple

FORBIDDEN_FILES = {"readme.md", "changelog.md"}
FORBIDDEN_PREFIXES = ("installation", "install_guide", "install-guide")
RESERVED_NAME_WORDS = ("anthropic", "claude")
NAME_RE = re.compile(r"^(?!-)(?!.*--)[a-z0-9-]{1,64}(?<!-)$")

Finding = Tuple[str, str]  # (severity, message) severity in {"ERROR","WARN","INFO"}


def parse_frontmatter(text: str) -> Tuple[dict, int]:
    """Return (fields, body_start_line). Minimal YAML: key: value or key: "value"."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, 0
    fields: dict = {}
    i = 1
    current_key = None
    while i < len(lines):
        line = lines[i]
        if line.strip() == "---":
            return fields, i + 1
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", line)
        if m:
            current_key = m.group(1)
            val = m.group(2).strip()
            if (val.startswith('"') and val.endswith('"')) or (
                val.startswith("'") and val.endswith("'")
            ):
                val = val[1:-1]
            fields[current_key] = val
        elif current_key and line.startswith((" ", "\t")):
            fields[current_key] = (fields[current_key] + " " + line.strip()).strip()
        i += 1
    return fields, i


def check_name(name: str, dir_name: str) -> List[Finding]:
    out: List[Finding] = []
    if not name:
        out.append(("ERROR", "frontmatter `name` is missing or empty"))
        return out
    if not NAME_RE.match(name):
        out.append(
            (
                "ERROR",
                f"`name` '{name}' violates shape rule "
                "(1-64 chars, [a-z0-9-], no leading/trailing/consecutive hyphens)",
            )
        )
    if name != dir_name:
        out.append(
            (
                "ERROR",
                f"`name` '{name}' must equal parent directory name '{dir_name}'",
            )
        )
    for word in RESERVED_NAME_WORDS:
        if word in name.lower():
            out.append(("ERROR", f"`name` contains reserved word '{word}'"))
    return out


def check_description(desc: str) -> List[Finding]:
    out: List[Finding] = []
    if not desc:
        out.append(("ERROR", "frontmatter `description` is missing or empty"))
        return out
    if len(desc) > 1024:
        out.append(("ERROR", f"`description` is {len(desc)} chars, max 1024"))
    # third-person heuristic (very rough)
    lowered = " " + desc.lower() + " "
    first_second = [" i ", " i'll", " i've", " i'd ", " you ", " you'll", " your "]
    if any(tok in lowered for tok in first_second):
        out.append(
            (
                "WARN",
                "`description` looks like it uses first/second person — "
                "rewrite in third person (e.g. 'Extracts…', 'Use when…')",
            )
        )
    if "use when" not in lowered:
        out.append(
            ("WARN", "`description` has no 'Use when …' positive trigger phrase")
        )
    if "do not use" not in lowered and "don't use" not in lowered:
        out.append(
            (
                "WARN",
                "`description` has no 'Do NOT use for …' negative trigger — "
                "add one to prevent misrouting",
            )
        )
    return out


def check_forbidden_files(root: Path) -> List[Finding]:
    out: List[Finding] = []
    for entry in root.iterdir():
        if entry.is_file():
            lname = entry.name.lower()
            if lname in FORBIDDEN_FILES or any(
                lname.startswith(p) for p in FORBIDDEN_PREFIXES
            ):
                out.append(
                    (
                        "ERROR",
                        f"forbidden human-oriented file: {entry.name} "
                        "(skills are for agents, not humans)",
                    )
                )
    return out


def check_layout_depth(root: Path) -> List[Finding]:
    out: List[Finding] = []
    for sub in ("references", "assets"):
        d = root / sub
        if not d.is_dir():
            continue
        for entry in d.rglob("*"):
            if entry.is_file():
                rel_parts = entry.relative_to(d).parts
                if len(rel_parts) > 1:
                    out.append(
                        (
                            "ERROR",
                            f"nested file '{entry.relative_to(root).as_posix()}' — "
                            f"{sub}/ must be flat (one level deep)",
                        )
                    )
    # Keep scripts flat as required by the skill layout contract.
    scripts = root / "scripts"
    if scripts.is_dir():
        for entry in scripts.rglob("*"):
            if entry.is_file():
                rel_parts = entry.relative_to(scripts).parts
                if len(rel_parts) > 1:
                    out.append(
                        (
                            "ERROR",
                            f"nested file '{entry.relative_to(root).as_posix()}' — "
                            "scripts/ must be flat (one level deep)",
                        )
                    )
    return out


def check_line_budget(skill_md: Path, is_skill_builder: bool) -> List[Finding]:
    out: List[Finding] = []
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    n = len(lines)
    hard = 300 if is_skill_builder else 500
    soft = 300
    if n > hard:
        out.append(
            (
                "ERROR",
                f"SKILL.md is {n} lines, exceeds "
                f"{'self-budget' if is_skill_builder else 'hard cap'} of {hard} — "
                "split content into references/",
            )
        )
    elif n > soft and not is_skill_builder:
        out.append(
            (
                "WARN",
                f"SKILL.md is {n} lines, above recommended {soft} — "
                "consider extracting rarely-used sections into references/",
            )
        )
    return out


def validate(skill_dir: Path) -> List[Finding]:
    findings: List[Finding] = []
    if not skill_dir.is_dir():
        return [("ERROR", f"not a directory: {skill_dir}")]

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [("ERROR", f"missing SKILL.md at {skill_md}")]

    text = skill_md.read_text(encoding="utf-8")
    fields, _ = parse_frontmatter(text)
    if not fields:
        findings.append(("ERROR", "SKILL.md has no YAML frontmatter (--- delimited)"))
        return findings

    dir_name = skill_dir.resolve().name
    is_skill_builder = dir_name == "skill-builder"

    findings += check_name(fields.get("name", ""), dir_name)
    findings += check_description(fields.get("description", ""))
    findings += check_forbidden_files(skill_dir)
    findings += check_layout_depth(skill_dir)
    findings += check_line_budget(skill_md, is_skill_builder)

    return findings


def main(argv: List[str]) -> int:
    if len(argv) != 2:
        print("usage: validate_skill.py <path-to-skill-dir>", file=sys.stderr)
        return 2
    findings = validate(Path(argv[1]))
    errors = [f for f in findings if f[0] == "ERROR"]
    warns = [f for f in findings if f[0] == "WARN"]
    for sev, msg in findings:
        print(f"[{sev}] {msg}")
    if not findings:
        print("[OK] skill passes all checks")
    print(f"\nsummary: {len(errors)} error(s), {len(warns)} warning(s)")
    if errors:
        return 2
    if warns:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
