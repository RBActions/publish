# Roblox group id

**Status:** done

## Goal

Each package repository says which Roblox group owns its package, without a commit.

## Objective

`publish.yml` creates the Roblox package for the group in the variable `ROBLOX_GROUP_ID` of the repository that calls it.

## Decisions

- It is an Actions variable, not a secret: the number is public on Roblox, and a person can read and change it on the
  settings page.
- The package passes it in, like the key. GitHub does not document whose variables a shared workflow sees.
- It replaces `roblox.groupId` in `package.json`, so the group is in one place only. No package used that field yet.
- `roblox.assetId` stays in `package.json`: it belongs to one package and never changes.

## Tasks

| # | Title | Scope | Branch | Files / areas | PR |
|---|---|---|---|---|---|
| 1 | Plan the Roblox group id | This record | `plan/group-id` | `.agents/memory/tasks/group-id.md` | #12 |
| 2 | Read the Roblox group from the repository | Publish workflow, upload step, docs | `feat/group-id` | `.github/workflows/publish.yml`, `upload/`, `tests/`, `README.md` | #13 |
| 3 | Release 0.3.0 | Release notes, close the record. Minor: the group moved out of `package.json` | `release/0.3.0` | `wiki/logs/0/3/0/CHANGELOG.md` | #14 |

## Progress

### Task 1 — plan/group-id

- Landed: this record, written before the work.
- Left: every other task.

### Task 2 — feat/group-id

- Landed: `publish.yml` takes `group-id`, and the upload reads it from `ROBLOX_GROUP_ID`. The tests pass, and the step that decides was run by itself in five cases.
- Left: the packages have to pass the variable in their own `publish.yml`.

### Task 3 — release/0.3.0

- Landed: the release notes, the PR column above, and this closing entry.
- Left: nothing.
