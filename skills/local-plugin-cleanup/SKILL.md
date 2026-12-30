---
name: local-plugin-cleanup
description: "Removes a temporary user-level Copilot CLI plugin installation and, when unused, its worktree-backed marketplace registration. Use when ending a local plugin test or retiring its stale registration. Do NOT use for deleting Git worktrees, changing repository files, or removing shared or managed marketplaces."
metadata:
  client: copilot-only
  version: "1.0.0"
---

# Clean up a local plugin test

Remove only the entries created for the test. Leave the Git worktree, repository files, and other Copilot configurations untouched.

## Verify the target

1. In the user configuration used for the test, inspect `copilot plugin marketplace list --json` and `copilot plugin list --json`. Match the marketplace name, its absolute local source path, and the plugin's qualified `plugin-name@marketplace-name` ID to the test record. Confirm which entries the test created rather than reused. If neither target remains, report that cleanup is already complete.
2. If the worktree still exists, corroborate the identity against the catalog selected by [Copilot CLI discovery order](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference#file-locations), including `.github/plugin/marketplace.json`. If the worktree is gone, require a prior test record that matches the surviving registration and any installed target; a similar name alone is not evidence.
3. Stop if a listing fails, the source or ownership cannot be verified, or the target is managed or remote. Confirm authorization for the exact entries to be removed. Leave pre-existing or reused entries alone.

## Remove and verify

Stop on any command failure, including an access-denied uninstall, and report the remaining state. Do not force removal, change permissions, or edit configuration files to bypass the CLI.

1. If the plugin installed for the test is still present, set `$pluginId` to its qualified ID and uninstall it:

   ```powershell
   copilot plugin uninstall "$pluginId"
   ```

2. Recheck both lists. Remove the registration only if the test created it, it still points to the verified local source, and no installed plugin from that marketplace remains. If any of these conditions is not met, leave the registration in place and report why. Otherwise, set `$marketplaceName` to its verified name and run:

   ```powershell
   copilot plugin marketplace remove "$marketplaceName"
   ```

3. Recheck both lists. Report what was removed, already absent, or retained.
