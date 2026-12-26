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

## Code review and pull requests

- Run local formatting, tests, linters, and builds first, then run local
  CodeRabbit review via the `code-review` skill before pushing or opening a PR.
  GitHub PR CodeRabbit reviews have a strict hourly rate limit and long
  cooldown, so only push once local review reports no actionable `critical`,
  `major`, or `minor` issues.
- For branch review before pushing, run `coderabbit review --agent --fresh
  --base <main-branch> --committed --dir <repo>` (use `--uncommitted` for
  unstaged/staged local edits). Always pass `--fresh` after making fixes,
  run with sufficient timeout (600+ seconds), and wait for completion rather
  than interrupting on heartbeats.
- Triage findings carefully: fix real `critical`, `major`, and `minor` defects,
  verify `Question` items against the code rather than adding unnecessary
  complexity, and cap local fix-and-re-review cycles at 1–2 passes once real
  defects are resolved.
- When inspecting GitHub PR feedback, check both inline review comments and
  `Additional comments` in the review body. If the PR reviewer is rate-limited,
  batch all fixes, verify them with local tests and local `code-review`, and
  push once instead of pushing small incremental commits.
