# Repository integration

Load this reference when a repository materializes plugins or maintains a
separate marketplace or discovery catalog.

- Treat the assembled package as the served artifact. Keep build-only
  composition metadata in the repository's build inputs, not in the core
  manifest. When a build shares extension files across packages, materialize
  them under the matching namespace within each served package; never rely
  on links to source files outside that package.
- Compare each registration entry with the package's name, description, and
  repository-relative source path. Follow the client and repository format
  instead of assuming there is a portable marketplace schema.
- Use the repository's documented build and validation sequence. Inspect
  generated catalog diffs for stale or mismatched paths. Include generated
  files only when repository policy tracks them.
- Review and report any registration changes needed. The bundled validator
  does not make those changes or publish a package.
