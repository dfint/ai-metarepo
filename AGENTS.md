# Workspace instructions

- Use the [repository map](README.md#repository-map) to identify the project
  that owns the requested change.
- If a checkout is missing, clone only the repositories needed for the current
  task when possible. Use the URL and destination from `mise.toml` or
  `mise.extras.toml` and run `git clone <url> <destination>` from the workspace
  root. Use `mise run clone` when the task requires the full default set.
  Clone optional repositories only when the user explicitly requests them.
- When working in a cloned repository under `repos/`, read its `AGENTS.md`
  and any applicable nested `AGENTS.md` before starting. Before editing,
  also read its README and applicable contributor instructions.
- If a repository under `repos/` is on a branch other than its main branch
  (`main` or `master`), ask the user before making changes whether to switch
  to the main branch and update it or commit on the current branch. If the user
  asks for a new branch, ask whether to create it from the updated main branch
  or from the current branch.
- Make changes and run the documented checks from the owning repository.
  For cross-repository work, verify each affected project and report the results.
- When adding or updating repositories in the metarepo, keep `README.md`,
  `mise.toml` / `mise.extras.toml`, and `ai-metarepo.code-workspace` in sync.

## Translation backups and generated files

- Do not edit translation files in `repos/translations-backup`. The next sync
  from Transifex will overwrite manual edits.
- Do not manually edit generated files in automated repositories such as
  `repos/autobuild` and `repos/update-data`. You may save or commit the output
  after regenerating it with the scripts from the repository that owns it.

## Local game installations

- Read `game-installations.local.toml` for local game directories. Each
  `[[installation]]` has a `channel` and an absolute `path`. Fixed builds may
  also have `platform` and `version`. Keep this machine-specific file ignored.
- A Steam directory can change platform or version. Determine both from the
  installed executable before testing. If using a `.bak`, also verify that its
  build matches the installed game.
