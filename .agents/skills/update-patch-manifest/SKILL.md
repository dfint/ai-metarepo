---
name: update-patch-manifest
description: Update patcher asset URLs in `repos/update-data/automation/patcher_manifest_config.toml`, validate the manifest update locally with `patcher_manifest_update.py`, and commit and push the config change so CI publishes the updated manifest and binaries. Use when the user asks to update the patcher manifest or `update-data` after a `df-translation-library` release.
---

# Update Patcher Manifest in `update-data`

Follow this procedure after a new `df-translation-library` release is published on GitHub.

## Steps

1. Check repository state:
   - Run `git -C repos/update-data status -sb`.
   - If there are uncommitted changes, stop and ask the user how to proceed.
2. Switch to `main` and update:
   ```bash
   git -C repos/update-data checkout main && git -C repos/update-data pull
   ```
3. Determine the target version `<X.Y.Z>`:
   - If not specified by the user, automatically get the tag of the latest published release of `dfint/df-translation-library` (for example, `gh release view --repo dfint/df-translation-library --json tagName --jq .tagName`).
   - If the latest release is still a draft or no published release exists, stop and report it to the user.
4. Update `repos/update-data/automation/patcher_manifest_config.toml`:
   - Replace the version in all asset `url` entries with `<X.Y.Z>`.
5. Validate locally by running the manifest generator:
   ```bash
   cd repos/update-data && python automation/patcher_manifest_update.py
   ```
   - Inspect `git -C repos/update-data status -sb` and `git -C repos/update-data diff metadata/patcher.json` to verify all assets downloaded and checksums updated cleanly.
   - If the script fails (for example, HTTP 404 because the release is still a draft, or a CRC32 mismatch), stop and report without committing.
6. Clean up locally generated manifest and asset files so they do not conflict with the CI commit:
   ```bash
   git -C repos/update-data checkout -- metadata/patcher.json
   rm -rf repos/update-data/store/patcher/<X.Y.Z>_*
   ```
7. Commit and push only `automation/patcher_manifest_config.toml`:
   ```bash
   git -C repos/update-data add automation/patcher_manifest_config.toml && git -C repos/update-data commit -m "chore: update patcher manifest config to <X.Y.Z>" && git -C repos/update-data push
   ```
   - Pushing `automation/patcher_manifest_config.toml` triggers `.github/workflows/update-patcher-manifest.yml` on GitHub Actions, which commits `metadata/patcher.json` and `store/patcher/`.
