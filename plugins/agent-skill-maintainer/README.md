# Agent Skill Maintainer

`agent-skill-maintainer` is a skills-first Agent Plugin for authoring Agent
Skills, maintaining Agent Plugin packages, and making explicit quality,
security, host, and release decisions. It keeps static conformance separate
from optional behavioral evidence and client-specific runtime checks.

## Three focused skills

| Skill | Responsibility |
| --- | --- |
| `skill-builder` | Elicits real expertise, scopes and authors skills, previews files, applies progressive disclosure, validates, and refines from a fresh execution trace. |
| `agent-plugin-maintainer` | Initializes a minimal skills-first package and performs read-only Agent Plugins v1 package checks. |
| `skill-release-gate` | Reviews structural, behavioral, security, host, and provenance evidence and reports release readiness without changing the candidate. |

The package validator uses the published Agent Plugins v1.0.0 schemas and a
real YAML parser. Its pinned runtime dependencies are in `requirements.txt`.
Install them explicitly only when running the validator:

```powershell
python -m pip install --requirement "<plugin-root>/requirements.txt"
```

## Package initialization and validation

Preview a new package first. Its parent directory must already exist:

```powershell
python "<plugin-root>/skills/agent-plugin-maintainer/scripts/plugin_maintainer.py" `
  init "<existing-parent>/<plugin-name>" `
  --name "<plugin-name>" `
  --description "<purpose>" `
  --dry-run
```

Review the target, generated manifest diff, and `approvalHash`. Apply only the
unchanged plan using the same arguments and `--approve "<approvalHash>"` in
place of `--dry-run`. Initialization refuses existing targets, stages and
validates the new package, and creates only `plugin.json` and `skills/`.
Author each skill with `skill-builder`.

Check or validate an existing package without modifying it:

```powershell
python "<plugin-root>/skills/agent-plugin-maintainer/scripts/plugin_maintainer.py" `
  validate "<target-plugin-root>"
```

Both `check` and `validate` emit structured JSON; exit code `0` means no
blocking finding, `2` means package conformance errors, and `1` means the
operation was blocked. Marketplace and client-discovery references are
reported for separate review and are never rewritten by these commands.

## Suggested workflow

1. **Author:** use `skill-builder` with a real task, artifact, gotcha, or
   correction. Resolve skill scope and installation location, then preview.
2. **Package:** use `agent-plugin-maintainer` for a new package skeleton or
   read-only validation. Keep skills at immediate child directories of
   `skills/`; keep optional MCP configuration at root `mcp.json`.
3. **Validate:** run the bundled skill validator, package validator, and
   deterministic tests relevant to the change. From the plugin root, with
   `pytest` and the runtime dependencies installed, run
   `python -B -m pytest -p no:cacheprovider tests`.
4. **Review evidence:** use `skill-release-gate` to distinguish structural
   results from optional manual behavior and host checks. Report unrun checks
   honestly; static conformance is not proof of runtime behavior.
5. **Release:** verify the exact candidate, required repository checks,
   security controls, host assumptions, and artifact provenance. The release
   skill never edits, publishes, tags, or pushes on the user's behalf.

## Install from the GitHub Copilot CLI marketplace

Once the plugin is available on the marketplace's default branch, register
the marketplace and install the plugin:

```powershell
copilot plugin marketplace add rpothin/rpothin-agentic-tooling
copilot plugin install agent-skill-maintainer@rpothin-agentic-tooling
copilot plugin list
```

Start a fresh Copilot CLI session and run `/skills list` to check discovery.
The skills do not require Copilot tools; these installation commands apply
only to GitHub Copilot CLI.
