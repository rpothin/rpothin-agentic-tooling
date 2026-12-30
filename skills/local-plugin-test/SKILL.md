---
name: local-plugin-test
description: "Makes an in-progress Agent Plugin in a Git worktree available for user-level Copilot CLI testing through a local marketplace. Use when testing a worktree plugin across sessions or refreshing its local marketplace catalog. Do NOT use for publishing a marketplace, installing a remote release, or removing a local test registration."
metadata:
  client: copilot-only
  version: "1.0.0"
---

# Test a worktree plugin locally

Register the intended worktree as a local marketplace so Copilot CLI loads the plugin from its source directory.

## Resolve and validate the target

1. Run `git rev-parse --show-toplevel` in the intended worktree. Confirm it is the test checkout, not the main checkout, and use its absolute path as `$worktreeRoot`.
2. Use the first existing catalog at the worktree root in [Copilot CLI discovery order](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference#file-locations): `marketplace.json`, `.plugin/marketplace.json`, `.github/plugin/marketplace.json`, `.claude-plugin/marketplace.json`. Stop if that catalog is missing, invalid, or not the intended one; do not bypass it by picking a lower-priority file.
3. Read the catalog's `name` as `$marketplaceName` and find exactly one `plugins` entry for the requested plugin. Its `source` must be a relative directory string. Resolve it against `$worktreeRoot`, not the catalog's directory. Check the real path, including symlinks, to make sure it stays inside the worktree (or is the root itself) and contains the Agent Plugin's `plugin.json`. Require its `name` to match the entry and use the qualified `plugin-name@marketplace-name` as `$pluginId`. Do not assume a plugin manifest exists at the worktree root.
4. Run the repository's documented validation for the marketplace and plugin. Stop on failure. Do not put credentials or connection details in either manifest.

## Register and verify

Stop on any command failure or source mismatch. Report what changed before the failure.

1. Inspect `copilot plugin marketplace list --json` and `copilot plugin list --json` in the intended user configuration. Reuse a registration only if its name resolves to the same local worktree. If that name points elsewhere, an existing `$pluginId` resolves to a different source, the target is managed, or ownership or source is unclear, stop. Do not repoint or remove an existing entry.
2. Confirm the user authorized the persistent changes to that configuration. If the marketplace is not already registered, add the **worktree root**:

   ```powershell
   copilot plugin marketplace add "$worktreeRoot"
   ```

3. If the catalog changed after registration, validate it again and refresh only that marketplace:

   ```powershell
   copilot plugin marketplace update "$marketplaceName"
   ```

4. Confirm the registered path and use `copilot plugin marketplace browse` with `$marketplaceName` to verify the intended plugin is offered. If `$pluginId` is absent from the installed list, install it:

   ```powershell
   copilot plugin install "$pluginId"
   ```

5. Recheck both lists. Verify the qualified plugin is enabled and resolves to the selected worktree, not a copy or another source. Report the worktree and qualified plugin ID, validation result, and which entries this test created versus reused so `local-plugin-cleanup` can identify them later.

For ordinary edits to live, path-sourced plugin files, start a new Copilot CLI session or run `/restart` in the interactive CLI. Do not reinstall for routine edits. A different worktree path is a different source, even if the catalog name is unchanged.
