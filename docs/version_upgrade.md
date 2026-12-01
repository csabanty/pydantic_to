# Version Upgrades

How to ship new `pydantic-to` versions after its first PyPI release.

## Choose the Next Version

Follow Semantic Versioning from the current PyPI version:

| Bump | When | | --- | --- | | Patch (`x.y.Z`) | Bugfixes, docs, internal-only changes with no API break | | Minor (`x.Y.0`) |
Backward-compatible features | | Major (`X.0.0`) | Breaking API or behavior changes |

Write the decision into `CHANGELOG.md` before you tag.

## 1. Land the Code on `main`

1. Open a PR with the behavior change
1. Keep CI green (`uv run nox` locally; GitHub Actions on the PR)
1. Merge to `main`

Do not tag from a dirty or unpushed tree.

## 2. Update the Changelog

In `CHANGELOG.md`:

1. Add a new section `## [X.Y.Z] - YYYY-MM-DD` under `[Unreleased]`
1. Move the relevant notes out of `[Unreleased]`
1. Leave an empty `[Unreleased]` heading for the next cycle
1. Link comparisons at the bottom if you maintain them

Commit on `main` (or include the changelog in the release PR).

## 3. Bump the Package Version

Set `version` in `pyproject.toml` to `X.Y.Z` (no leading `v`) and commit.

Refresh the lock when dependency pins change:

```bash
uv lock
uv sync --locked
```

## 4. Validate Before Tagging

```bash
uv run pre-commit run --all-files
uv run nox
```

Confirm the built artifacts advertise the new version:

```bash
uv run nox -s build
ls dist/
# expect pydantic-to-X.Y.Z-*.whl and a matching .tar.gz
```

## 5. Tag and Publish

```bash
git pull origin main
git tag -a "vX.Y.Z" -m "Release X.Y.Z."
git push origin "vX.Y.Z"
```

The `Release` workflow builds wheel + sdist and publishes to PyPI through the `pypi` GitHub Environment (Trusted Publishing). Wait
for it to finish before announcing.

## 6. Verify and Notify Consumers

```bash
pip install --upgrade pydantic-to==X.Y.Z
python -c "import pydantic_to, typing_utils"
```

Then:

1. Check `https://pypi.org/project/pydantic-to/X.Y.Z/`
1. Bump pins in downstream lockfiles
1. Run downstream tests / codegen that depend on this library

## Safety Checklist

- Tag matches `pyproject.toml` (`vX.Y.Z` ↔ `X.Y.Z`)
- Changelog section exists for `X.Y.Z`
- `main` CI is green at the tagged commit
- You did not retag or reuse an existing PyPI version (PyPI versions are immutable; yank + new version if you must fix a bad
  release)
- Trusted Publisher / `pypi` environment still matches `.github/workflows/release.yml`

## Hotfix / Bad Release

1. Ship a new patch version with the fix (preferred)
1. Yank the bad version on PyPI only if it is actively harmful; yanking does not delete the version string—you still need a new
   version for the fix
1. Document the yank and the replacement version in `CHANGELOG.md`
