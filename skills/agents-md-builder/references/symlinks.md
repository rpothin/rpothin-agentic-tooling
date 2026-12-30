# Cross-tool compatibility for AGENTS.md

Keep one authoritative instruction file. Add a host-specific file only when the target client needs one and the user approves the change.

## Check native support first

- Check [AGENTS.md](https://agents.md/) for supported clients and confirm the target version's lookup and scoping rules.
- Check the [GitHub Copilot support matrix](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions#repository-custom-instructions-across-clients-and-surfaces) before adding `.github/copilot-instructions.md`. Some surfaces read both files.
- Check [Claude Code's instruction-file documentation](https://code.claude.com/docs/en/memory#agents-md) before adding `CLAUDE.md`. Some versions can use `AGENTS.md` directly.

If the client already reads `AGENTS.md`, do not add an alias just to duplicate it. For a client that supports file imports, prefer its documented import syntax. A plain prose pointer is a navigation hint, not an import; it depends on the client following it.

## Opt-in symlinks

Use a relative symlink only if the target client follows symlinks and the team's checkout platforms support them. Do not replace an existing host-specific file or convert it to a symlink without reconciling unique content and getting approval.

From the repository root, for hosts that expect `CLAUDE.md` but cannot read `AGENTS.md` natively:

```bash
ln -s AGENTS.md CLAUDE.md
```

On Windows, symlink creation may require Developer Mode or elevated permissions. A relative link can be created from a Windows Command Prompt when symlink creation is already allowed:

```cmd
mklink CLAUDE.md AGENTS.md
```

Run `git ls-files --stage -- CLAUDE.md` after staging the alias. Mode `120000` confirms that Git tracks a link rather than a copy; it does not prove the host will load it. Check a fresh checkout and the target client before depending on the alias. Do not change global Git settings or enable Developer Mode as part of this task.
