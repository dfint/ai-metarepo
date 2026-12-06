# Workspace instructions

- Use the [repository map](README.md#repository-map) to identify the project
  that owns the requested change.
- Run `mise run clone` from the workspace root if a required checkout is missing.
  Run `mise -E extras run clone` to clone optional repositories only when the
  user explicitly requests cloning them.
- Before editing a project under `repos/`, read its README and any applicable
  contributor or agent instructions.
- Make changes and run the documented checks from the owning repository.
  For cross-repository work, verify each affected project and report the results.
