# Package publishing

**Status:** done

## Goal

Publish every RB package to Roblox from GitHub, as a private Roblox package, with one set of steps.

## Objective

A package repository calls one workflow. A pull request is checked. A new version is uploaded and tagged.

## Decisions

- The workflow is public and holds no key, because GitHub shares a private workflow only inside one organization.
- A version is new when the push changed `version` in `package.json` and no tag has it. The push that adds the file
  releases nothing.
- The asset id is written to `package.json` by a person or an agent after the first upload. The workflow never
  commits to a package.

## Tasks

| # | Title | Scope | Branch | Files / areas | PR |
|---|---|---|---|---|---|
| 1 | Plan the shared publishing steps | This record | `plan/package-publishing` | `.agents/memory/tasks/package-publishing.md` | #1 |
| 2 | Upload a package to Roblox | The upload step and its tests | `feat/roblox-upload` | `upload/`, `tests/`, `.github/workflows/test.yml`, `README.md`, `AGENTS.md` | #2 |
| 3 | Check, upload and tag a package | The workflow the packages call | `ci/package-workflow` | `.github/workflows/package.yml`, `README.md`, `AGENTS.md` | #3 |
| 4 | Release 0.1.0 | Release notes, close the record. Minor: the first version | `release/0.1.0` | `wiki/logs/0/1/0/CHANGELOG.md` | #4 |

## Progress

### Task 1 — plan/package-publishing

- Landed: this record, written before the work.
- Left: every other task.

### Task 2 — feat/roblox-upload

- Landed: `upload/`, which creates a package for a group or adds a version to it. 5 tests pass against a local server.
- Left: an upload to Roblox itself.

### Task 3 — ci/package-workflow

- Landed: `.github/workflows/package.yml`. The step that decides whether a version is new was run by itself in 12 cases.
- Left: a run from a package repository, and an upload to Roblox.

### Task 4 — release/0.1.0

- Landed: the release notes, the PR column above, and this closing entry.
- Left: nothing. The first real upload is recorded in the package that makes it.
