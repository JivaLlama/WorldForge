# WorldForge Versioning

## Current Version
WorldForge follows [Semantic Versioning](https://semver.org/): MAJOR.MINOR.PATCH

## Version Bump Workflow

### Patch Release (Bug fixes)
```bash
bump2version patch
git push origin main --tags
```
Example: 1.0.0 → 1.0.1

### Minor Release (New features)
```bash
bump2version minor
git push origin main --tags
```
Example: 1.0.0 → 1.1.0

### Major Release (Breaking changes)
```bash
bump2version major
git push origin main --tags
```
Example: 1.0.0 → 2.0.0

## What bump2version Does

1. Updates version in `src/version.py`
2. Creates a git commit with message "Bump version: X.Y.Z → X.Y.Z"
3. Creates a git tag (e.g., v1.0.1)
4. You manually push: `git push origin main --tags`

## Version Display

Version is displayed in:
- Application title bar
- About dialog (Help > About)
- Available via `from version import __version__`

## Usage Examples

### Regular Development Workflow:
```bash
# 1. Make changes and commit
git add .
git commit -m "feat: add new character creation dialog"

# 2. Bump version (minor for new features)
bump2version minor

# 3. Push everything
git push origin main --tags
```

### Release Workflow:
```bash
# 1. Ensure all changes are committed
git status

# 2. Bump version
bump2version minor  # or major/patch

# 3. Push to GitHub (triggers release)
git push origin main --tags

# 4. Create GitHub Release from tag (manual on GitHub)
#    - Go to repository > Releases > Create new release
#    - Select the tag (e.g., v1.1.0)
#    - Add release notes
#    - Publish release
```

## Benefits

1. **Automated**: Single command bumps version everywhere
2. **Consistent**: Version always matches between code and git tags
3. **Traceable**: Git tags mark exact version points in history
4. **User-Friendly**: Version visible in application UI
5. **Developer-Friendly**: Simple workflow for version updates
