# Release Plan — Unfamiliar

> **Audience:** Solo developer, first open source release, no prior experience with PyPI or open source workflows.
>
> **Goal:** Get Unfamiliar published on GitHub and PyPI, monetized with a tip jar, and set up for regular versioned releases through v1.0 and beyond.

---

## How to use this document

Work through the stages in order. Each stage has a checklist. The repository workflow setup (Stage 0) must happen first — it defines where public files live. Stages 1–4 happen before the first public release. Stage 5 is the release itself. Stage 6 is ongoing.

Some of this can be done now while Phase 19–20 are still being finished. The items marked **"Do now"** don't require the code to be complete.

---

## Stage 0: Repository architecture — private dev + public release (Do now)

### The problem

All development work lives in a private repo, including `_planning/`, `.claude/`, and other files that are valuable internally but should never be public. The goal is to keep everything in one place while publishing a clean subset to the public repo.

### The solution: two remotes + `export-ignore`

Git has a built-in mechanism for this. Files and directories marked with `export-ignore` in `.gitattributes` are automatically excluded when you run `git archive`. A small script uses `git archive` to create a clean snapshot and pushes it to a second remote (the public repo).

Your local clone has two remotes:
- `origin` → private GitHub repo (all commits go here as normal)
- `public` → public GitHub repo (only gets clean release snapshots)

The public repo will have **one commit per release**, tagged with the version number. This is clean and professional — users see a CHANGELOG for what changed between versions. Your granular development history stays in the private repo.

### One-time setup

**Step 1: Rename the private repo and update your local remote**

Your private repo is currently named `unfamiliar` on GitHub. The public repo needs that clean name, so rename the private one first.

- [x] On GitHub, go to your private repo → Settings → General → Repository name
- [x] Rename it from `unfamiliar` to `unfamiliar-dev`
- [x] Update your local clone to point at the new URL:
```bash
git remote set-url origin git@github.com:YOUR-USERNAME/unfamiliar-dev.git
```
- [x] Verify the rename took effect:
```bash
git remote -v
# origin   git@github.com:YOUR-USERNAME/unfamiliar-dev.git (fetch)
# origin   git@github.com:YOUR-USERNAME/unfamiliar-dev.git (push)
```

> **Note:** GitHub automatically redirects the old URL for a period after a rename, but don't rely on that — update your local remote immediately.

**Step 2: Create the public GitHub repo**
- [x] Go to GitHub and create a new **public** repository named `unfamiliar` (the name is now available after the rename)
- [x] Do NOT initialize it with a README, license, or .gitignore (you'll push to it)

**Step 3: Add the public remote to your local clone**
```bash
git remote add public git@github.com:YOUR-USERNAME/unfamiliar.git
```

Verify both remotes are set:
```bash
git remote -v
# origin   git@github.com:YOUR-USERNAME/unfamiliar-dev.git (fetch)
# origin   git@github.com:YOUR-USERNAME/unfamiliar-dev.git (push)
# public   git@github.com:YOUR-USERNAME/unfamiliar.git (fetch)
# public   git@github.com:YOUR-USERNAME/unfamiliar.git (push)
```

**Step 4: Create `.gitattributes`**

This file marks which paths are excluded from public releases. It lives in the root of the private repo and will also appear in the public repo — but its entries are harmless there since those paths don't exist.

Create `.gitattributes` with this content:

```
# Private development files — excluded from public releases via git archive
_planning/          export-ignore
.claude/            export-ignore
scripts/            export-ignore
mutmut_output/      export-ignore
mutants/            export-ignore
icloud=true         export-ignore
```

> **Note:** `.github/` is NOT export-ignored. The CI workflow and issue templates need to be in the public repo.

**Step 5: Create `scripts/push-public.sh`**

Create the `scripts/` directory and add this file. Make it executable (`chmod +x scripts/push-public.sh` on the host machine before committing).

```bash
#!/usr/bin/env bash
# Push a clean release snapshot to the public GitHub repo.
#
# Usage:
#   scripts/push-public.sh v0.2.0    # release a specific tag
#   scripts/push-public.sh           # snapshot of HEAD (for testing)
#
# Files marked 'export-ignore' in .gitattributes are excluded automatically.
# Requires the 'public' git remote to be configured:
#   git remote add public git@github.com:YOUR-USERNAME/unfamiliar.git

set -euo pipefail

REF="${1:-HEAD}"
PUBLIC_REMOTE="${PUBLIC_REMOTE:-public}"
BRANCH="main"

# Capture public remote URL now, before we change directories
PUBLIC_URL=$(git remote get-url "$PUBLIC_REMOTE")

# Resolve a tag name if the ref is an exact tag
if TAG=$(git describe --exact-match "$REF" 2>/dev/null); then
    COMMIT_MSG="Release $TAG"
else
    TAG=""
    SHORT_SHA=$(git rev-parse --short "$REF")
    COMMIT_MSG="Snapshot $SHORT_SHA"
fi

echo "→ Preparing: $COMMIT_MSG"

# Create a temp directory; clean it up on exit regardless of success/failure
TMPDIR=$(mktemp -d)
trap 'rm -rf "$TMPDIR"' EXIT

# git archive respects export-ignore entries in .gitattributes
git archive "$REF" | tar -x -C "$TMPDIR"

cd "$TMPDIR"
git init -b "$BRANCH"
git add .
git commit -m "$COMMIT_MSG"

# Tag the commit if we have a version tag
if [ -n "$TAG" ]; then
    git tag "$TAG"
fi

git remote add public "$PUBLIC_URL"
git push public "$BRANCH" --force

if [ -n "$TAG" ]; then
    git push public "$TAG"
fi

echo "✓ Published $COMMIT_MSG to public repo"
```

> **Note:** `scripts/` is in `.gitattributes` as `export-ignore`, so this script never appears in the public repo.

**Step 6: Commit and push to private repo**
```bash
git add .gitattributes scripts/push-public.sh
git commit -m "Add public release workflow"
git push origin main
```

**Step 7: Test the script before your first real release**

Run the script without a tag to verify it works:
```bash
scripts/push-public.sh HEAD
```

Then check your public repo on GitHub — you should see a single commit with the expected files and none of the private ones. Verify that `_planning/`, `.claude/`, and `scripts/` are absent. If something is wrong, the public repo only has one test commit; just run the script again after fixing.

### How daily development changes (it doesn't)

Your normal workflow is completely unchanged:
```bash
git add . && git commit -m "..."
git push origin main       # private repo, as always
```

The push-public script only runs at release time. See the updated release checklist in Stage 4.

### What the public repo history looks like

```
v0.2.0  Release v0.2.0    ← clean, no private files
v0.1.1  Release v0.1.1
v0.1.0  Release v0.1.0
```

One commit per release, each tagged. Clean and professional. The interesting "what changed" story is told by the CHANGELOG, not the commit log.

---

## Stage 1: Name and identity (Do now)

Before building community or promotion around anything, lock down the name.

### 1.1 Check PyPI name availability

- [x] Go to https://pypi.org/project/unfamiliar/ — if it 404s, the name is free
- [x] If taken, decide on an alternative (e.g., `unfamiliar-tool`, `unfamiliar-dev`, `codebase-unfamiliar`)
- [x] Update `pyproject.toml` `name =` field to match your final choice
- [x] Update any documentation that references the install command

### 1.2 Confirm your GitHub repo name matches

- [x] Your GitHub repo should be `unfamiliar` (or whatever you chose above)
- [x] Public repository, not private

### 1.3 Fix the README (Do now — this is your entire storefront)

Your current README is a placeholder. On both GitHub and PyPI, the README *is* the product page. Nobody installs something with a thin README.

A good README for a tool like this needs:

1. **Hook** — one or two sentences that make someone feel the problem. "You've been dropped into a 50k-line codebase with no onboarding. Unfamiliar gives you a structured investigation campaign to reach competence without burning out."
2. **Demo** — a screenshot or GIF of the TUI. This is the single most important thing for a terminal UI tool. People need to see it to want it. Tools: `vhs` (https://github.com/charmbracelet/vhs) records terminal sessions as GIF/MP4; or just take a screenshot and drop it in an `assets/` folder.
3. **Requirements** — what the user needs before installing (Python 3.11+, an LLM API key, which providers are supported)
4. **Installation** — the `pip install unfamiliar` one-liner, plus how to set the API key environment variable
5. **Quick start** — 3 commands: install, set key, run on a repo
6. **What it does** — the investigation categories, what a campaign looks like, what the TUI does
7. **Configuration** — what environment variables or config options exist
8. **License and support** — MIT + link to GitHub Sponsors (once set up)

> **Note:** The current README says "Python 3.10+" but `pyproject.toml` requires 3.11+. Fix this before publishing.

---

## Stage 2: Repository scaffolding (Do now)

These files are expected by the open source community. Missing them creates friction and signals "not serious."

### 2.1 Files to create

**`CHANGELOG.md`** — Track every release in human-readable form. Use the Keep a Changelog format (https://keepachangelog.com). Start with an `[Unreleased]` section now and fill it as you finish Phase 19–20.

Minimal structure:
```markdown
# Changelog

All notable changes to this project will be documented here.
Format: [Keep a Changelog](https://keepachangelog.com) — Versioning: [Semantic Versioning](https://semver.org)

## [Unreleased]

### Added
- ...

## [0.1.0] - YYYY-MM-DD
### Added
- Initial release ...
```

**`CONTRIBUTING.md`** — You're a solo dev with no intention of accepting PRs right now, and that's fine. But you still need this file, because people will ask. Keep it short:

```markdown
# Contributing

Thanks for your interest! At this stage, the project is in early development and I'm not yet
accepting pull requests for new features. The best way to contribute is:

- **Bug reports** — open an issue using the bug report template
- **Feature requests** — open an issue using the feature request template
- **Feedback** — star the repo and let me know what you think

I'll update this document as the project matures.
```

**`SECURITY.md`** — Security reports should not be filed as public issues. Minimal file:

```markdown
# Security Policy

To report a security vulnerability, please email [your-email] rather than opening a public issue.
I'll respond within 72 hours.
```

**`.github/ISSUE_TEMPLATE/bug_report.md`** — GitHub issue templates reduce noise dramatically. Create the `.github/ISSUE_TEMPLATE/` directory and add two files.

Bug report template:
```markdown
---
name: Bug report
about: Something isn't working
labels: bug
---

**What happened?**

**What did you expect to happen?**

**Steps to reproduce**

**Environment**
- OS:
- Python version:
- Unfamiliar version:
- LLM provider and model:

**Relevant output or error message**
```

Feature request template:
```markdown
---
name: Feature request
about: Suggest something new
labels: enhancement
---

**What problem would this solve?**

**Describe the solution you'd like**

**Is this related to something in the existing roadmap?**
```

### 2.2 Set up branch protection (Do now)

In your GitHub repo settings → Branches → Add rule for `main`:
- [x] Require pull request before merging (even as a solo dev, this forces you to think before merging)
- [x] Do NOT require reviews (you're solo — you'd be blocked by your own rule)
- [x] Require status checks to pass (CI must pass before merge — set this up after Stage 2)

---

## Stage 3: CI/CD with GitHub Actions (Do before first release)

GitHub Actions automates your tests on every push and publishes to PyPI on every release tag.

### 3.1 CI workflow (test on every push)

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12"]

    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install dependencies
        run: pip install -e ".[dev]"
      - name: Run tests
        run: pytest
      - name: Lint
        run: ruff check .
```

### 3.2 Publish workflow (release to PyPI on tag)

This uses **Trusted Publisher** — the modern approach. No secrets stored in GitHub. You authorize your GitHub repo in PyPI's settings instead.

Create `.github/workflows/publish.yml`:

```yaml
name: Publish to PyPI

on:
  push:
    tags:
      - "v*"

permissions:
  id-token: write  # Required for OIDC trusted publisher

jobs:
  publish:
    runs-on: ubuntu-latest
    environment: pypi  # Optional: adds a manual approval gate in GitHub

    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Build package
        run: |
          pip install build
          python -m build
      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
```

### 3.3 Set up PyPI Trusted Publisher

Do this once, before your first release tag:

- [ ] Create an account at https://pypi.org
- [ ] Create an account at https://test.pypi.org (for testing)
- [ ] On PyPI, go to your account → Publishing → "Add a new pending publisher"
  - PyPI project name: `unfamiliar` (or your chosen name)
  - GitHub owner: your GitHub username
  - Repository: `unfamiliar`
  - Workflow filename: `publish.yml`
  - Environment: `pypi` (if you added the environment gate above)
- [ ] Do the same on TestPyPI first for a dry run

### 3.4 Test publish on TestPyPI before going live

Modify the publish step to point at TestPyPI first:
```yaml
      - name: Publish to TestPyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          repository-url: https://test.pypi.org/legacy/
```

Tag a test release (e.g., `v0.1.0-rc1`), verify the workflow succeeds and the package appears on TestPyPI, then switch back to the production PyPI action for your real release.

---

## Stage 4: Monetization (Do alongside Stage 3)

### 4.1 Ko-fi — set up immediately

Ko-fi is a tip jar. It takes 5 minutes and is available immediately. Do this first.

- [ ] Create an account at https://ko-fi.com
- [ ] Set up your page (name, description, link it to "Unfamiliar")
- [ ] Copy your Ko-fi URL (e.g., `https://ko-fi.com/yourname`)

### 4.2 GitHub Sponsors — apply now, it takes weeks

GitHub Sponsors is better for long-term visibility because the "Sponsor" button appears on your GitHub profile and on the repo. But it requires approval, which historically takes 2–6 weeks.

- [ ] Go to https://github.com/sponsors and click "Get sponsored"
- [ ] Complete the application (bank/payout info required)
- [ ] While waiting, use Ko-fi

### 4.3 Wire up FUNDING.yml (Do now — takes 5 minutes)

This is what puts the "Sponsor this project" button on your GitHub repo.

Create `.github/FUNDING.yml`:

```yaml
github: your-github-username       # GitHub Sponsors — shows once approved
ko_fi: your-ko-fi-username         # Shows immediately
```

GitHub will show whichever options are active. Ko-fi appears immediately; Sponsors appears once approved.

### 4.4 Add the Ko-fi badge to your README

Add this near the top of `README.md`, after your project description:

```markdown
[![Support on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/yourname)
```

Once GitHub Sponsors is approved, you can add a GitHub Sponsors badge as well.

---

## Stage 5: Your first release

### 5.1 Versioning strategy

Use **Semantic Versioning**: `MAJOR.MINOR.PATCH`

- **PATCH** (0.1.1): Bug fixes, no new features
- **MINOR** (0.2.0): New features, backwards compatible
- **MAJOR** (1.0.0): Stable, complete, intentionally committing to the public API

**Start at `0.1.0`, not `1.0.0`.** In open source convention, `0.x` signals "this works but the API/behavior may change." It sets honest expectations for early adopters and gives you room to iterate without the pressure of SemVer's stability guarantee. The progression here looks like:

| Version | Milestone |
|---|---|
| `0.1.0` | MVP — Phase 20 complete, all deferred items resolved, published to PyPI |
| `0.2.0` | v1.1 features (mode/character selection, annotation, staleness detection) |
| `0.3.0` | Additional themes, quality-of-life improvements |
| `1.0.0` | Feature-stable, polished, documented, test coverage strong, no known critical bugs |

### 5.2 The release checklist (do this every release)

**In the private repo:**
- [ ] All planned features for this version are merged to `main`
- [ ] All tests pass on CI
- [ ] Update `src/unfamiliar/__init__.py` version number (e.g., `__version__ = "0.1.0"`)
- [ ] Update `CHANGELOG.md` — move items from `[Unreleased]` to `[0.1.0] - YYYY-MM-DD`
- [ ] Commit: `git commit -m "Release v0.1.0"`
- [ ] Tag: `git tag v0.1.0`
- [ ] Push to private: `git push origin main && git push origin v0.1.0`

**Push to public repo (triggers PyPI publish):**
- [ ] Run: `scripts/push-public.sh v0.1.0`
  - This creates a clean snapshot (private files excluded), commits it, tags it, and force-pushes to the public remote
  - The tag push triggers `.github/workflows/publish.yml` on the public repo, which publishes to PyPI
- [ ] Verify the package appears on PyPI (takes a few minutes)

**Create the GitHub Release:**
- [ ] Create a GitHub Release (see below)

### 5.3 GitHub Releases

GitHub Releases are separate from tags. They're the human-friendly announcement of a new version.

- Go to your repo → Releases → "Draft a new release"
- Select your tag (`v0.1.0`)
- Title: `v0.1.0 — Initial Release`
- Body: paste the relevant section from your CHANGELOG
- For pre-1.0 releases, check "Pre-release" if you want to signal it's early-stage

This creates a page that users and tooling (Dependabot, release watchers) can follow.

---

## Stage 6: Ongoing release cadence

### 6.1 How to think about when to release

As a solo dev, you don't need a fixed schedule. A few practical guidelines:

- **Release when a coherent set of features is done**, not when a single feature is done and not on an arbitrary calendar
- **Never release on a Friday** — if something breaks, you don't want to be debugging over the weekend
- **Ship fixes quickly** — a patch release (0.1.1) for a real bug is worth doing within days
- **Batch features** — new features can accumulate in `[Unreleased]` for weeks and ship together

### 6.2 The development loop

```
main branch (always releasable)
  └── feature/branch-name  (your work)
       └── merge to main when done
            └── tag + release when enough is accumulated
```

For a solo dev, you don't need a `develop` branch or complex git flow. Work on feature branches, merge to `main`, release when ready.

### 6.3 Maintaining CHANGELOG discipline

Every meaningful commit that changes behavior for users should have a CHANGELOG entry. Add it in the same commit as the code change, not later. Categories:

- **Added** — new features
- **Changed** — behavior changes to existing features
- **Deprecated** — features being phased out
- **Removed** — features that are gone
- **Fixed** — bug fixes
- **Security** — security patches

### 6.4 The path to v1.0

`1.0.0` is a signal, not a feature set. It means: "I'm committed to this API. If I break something, I'll bump the major version." For a tool like Unfamiliar, `1.0` makes sense when:

- No known critical bugs
- Configuration and CLI interface are stable (you won't rename commands or change env var names)
- Documentation is complete (README, CHANGELOG, any user-facing guides)
- Test coverage is strong
- v1.1 features are shipped or explicitly scoped to `1.x`

There's no rush. Staying on `0.x` is completely acceptable and honest.

---

## Appendix: Files to create before first release

Files marked **private only** live in the private repo and are excluded from the public release via `.gitattributes`. All others appear in both repos.

| File | Repo | Status | Priority |
|---|---|---|---|
| `.gitattributes` | Both | Missing | **Critical** (enables the release workflow) |
| `scripts/push-public.sh` | Private only | Missing | **Critical** (the release mechanism) |
| `README.md` | Both | Exists, rewritten | Done |
| `CHANGELOG.md` | Both | Missing | **Critical** |
| `CONTRIBUTING.md` | Both | Missing | High |
| `SECURITY.md` | Both | Missing | High |
| `.github/FUNDING.yml` | Both | Missing | High (monetization) |
| `.github/ISSUE_TEMPLATE/bug_report.md` | Both | Missing | Medium |
| `.github/ISSUE_TEMPLATE/feature_request.md` | Both | Missing | Medium |
| `.github/workflows/ci.yml` | Both | Missing | **Critical** |
| `.github/workflows/publish.yml` | Both | Missing | **Critical** |
| `assets/screenshot.png` or `demo.gif` | Both | Missing | High (for README) |

---

## Appendix: Things to NOT do (common first-timer mistakes)

- **Don't put your API keys anywhere in the repo** — not in code, not in `.env` files that get committed. Unfamiliar already handles this correctly (env vars only), but double-check before publishing.
- **Don't start a `1.0.0`** — it sets expectations you can't meet yet. Start at `0.1.0`.
- **Don't promise a roadmap you're not committed to** — if you list v1.1 features publicly, people will open issues asking when they're coming. Link to v1.1 requirements only if you're comfortable with that.
- **Don't accept every feature request** — "Won't fix / Won't add" is a complete answer. You don't owe anyone a reason.
- **Don't obsess over GitHub stars** — they come from word of mouth, relevant communities (Reddit r/programming, HN "Show HN", relevant Discord servers), and time. A tool like this is a slow burn.
- **Don't forget to handle the license header question** — MIT license means you don't need per-file headers. The `LICENSE` file in the repo root is sufficient.
