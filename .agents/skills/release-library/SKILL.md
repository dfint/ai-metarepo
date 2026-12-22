---
name: release-library
description: Release a new version of `repos/df-translation-library` by updating `main`, bumping `.version` in `build.zig.zon`, running the repository checks, pushing, and triggering `release.yml`. Use when the user asks to release `df-translation-library` or `library` or bump its version and create a release.
---

# Release `df-translation-library`

Follow this procedure when releasing a new version of `repos/df-translation-library`.

## Steps

1. Check repository state:
   - Run `git -C repos/df-translation-library status -sb`.
   - If there are uncommitted changes, stop and ask the user how to proceed.
2. Switch to `main` and update:
   ```bash
   git -C repos/df-translation-library checkout main && git -C repos/df-translation-library pull
   ```
3. Update the version:
   - Read the current `.version` from `repos/df-translation-library/build.zig.zon`.
   - If the user did not specify the target version `<X.Y.Z>`, show the current version and ask what the new version should be before editing.
   - Update `.version = "<X.Y.Z>"` in `repos/df-translation-library/build.zig.zon`.
4. Run all checks required by `repos/df-translation-library/AGENTS.md`:
   ```bash
   cd repos/df-translation-library && zig fmt . && zig build test && zlint . --deny-warnings && cd cli && zig build
   ```
   - Stop and report if any check fails.
5. Commit and push:
   - Verify with `git -C repos/df-translation-library status -sb` and `git diff` that only `build.zig.zon` changed.
   - Commit and push to `origin/main`:
     ```bash
     git -C repos/df-translation-library add build.zig.zon && git -C repos/df-translation-library commit -m "chore: bump version to <X.Y.Z>" && git -C repos/df-translation-library push
     ```
6. Trigger the release workflow:
   ```bash
   cd repos/df-translation-library && gh workflow run release.yml --ref main
   ```
7. Report the commit hash and workflow run URL to the user. Remind the user that `release.yml` creates a **draft** release (`draft: true`), which must be published on GitHub before running `update-patch-manifest`.
