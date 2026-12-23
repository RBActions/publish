# Release files

**Status:** done

## Goal

A merged release of a package has a tag and a file that Roblox Studio can open, without waiting for Roblox.

## Objective

Merging a `release/` branch creates the tag, then a GitHub release with `{Name}.rbxm`. The upload to Roblox is a
separate step that can run later for the same tag.

## Decisions

- The owner asked for the tag and the publishing in two files, and for the name of the package as the file name.
- `.rbxm` over `.rbxmx`: it is the smaller, binary form of the same file, and nobody needs to read it in Git.
- The owner has no Roblox group yet, so publishing without `roblox.groupId` succeeds with only the GitHub release.
- The ids of Roblox are read from the default branch, so they can be added after the tag exists.
- The name of the package has one home, `name` in `default.project.json`.

## Tasks

| # | Title | Scope | Branch | Files / areas | PR |
|---|---|---|---|---|---|
| 1 | Plan the release files | This record | `plan/release-files` | `.agents/memory/tasks/release-files.md` | #5 |
| 2 | Build a package under its own name | A build step, and an upload that takes the file | `feat/named-build` | `build/`, `upload/`, `tests/` | #6 |
| 3 | Check, tag and publish in three workflows | One shared workflow for each job, in place of `package.yml` | `ci/release-tag` | `.github/workflows/`, `README.md`, `AGENTS.md` | #7 |
| 4 | Release 0.2.0 | Release notes, close the record. Minor below 1.0: the workflow to call has changed | `release/0.2.0` | `wiki/logs/0/2/0/CHANGELOG.md` | #8 |

## Progress

### Task 1 — plan/release-files

- Landed: this record, written before the work.
- Left: every other task.

### Task 2 — feat/named-build

- Landed: `build/`, which installs the pinned tools and builds `{name}.rbxm`, and an `upload/` that names the Roblox package like the file.
- Left: a run on GitHub.

### Task 3 — ci/release-tag

- Landed: `check.yml`, `tag.yml` and `publish.yml` in place of `package.yml`. The step that decides about the upload was run by itself in 5 cases.
- Left: a run from a package repository.

### Task 4 — release/0.2.0

- Landed: the release notes, the PR column above, and this closing entry.
- Left: nothing. The first run is recorded in the package that makes it.
