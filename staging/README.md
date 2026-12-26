# Development-only asset hosting

This is a separate staging channel under `staging/`; the root `patch_manifest.json` is intentionally unchanged.

## Usage

1. Add **only assets you created or have redistribution permission for** under `staging/assets/`.
2. Run `python3 scripts/build_staging_manifest.py --repo z1392m/servertest --tag dev-test-v1` to generate `staging/patch_manifest.json`.
3. On the default branch, run **Actions → Publish development-only assets → Run workflow**.
4. The workflow creates a prerelease, publishes the fixture files, and commits the generated staging manifest.

Manifest URL:
`https://raw.githubusercontent.com/z1392m/servertest/main/staging/patch_manifest.json`

This manifest uses a development-specific schema (`assets`). It is not designed to replace the production game's expected `apk`, `obbs`, or `hot_patches` fields, and it does not disable anti-cheat or circumvent publisher update checks.

**Release file size:** This pipeline limits individual files to under 2,000,000,000 bytes to stay within GitHub Release asset limits.
