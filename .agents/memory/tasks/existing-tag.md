# Existing tag

**Status:** done

## Goal

Running the tag or publish workflow again for the same version is safe and does not fail.

## Objective

A tag that exists is left alone. So is a GitHub release that already has the file.

## Decisions

- When the tag exists, publishing still starts. It does only what is missing, so a run that stopped after the tag
  can be finished by running it again.
- A published file is never replaced. A change needs a new version.

## Tasks

| # | Title | Scope | Branch | Files / areas | PR |
|---|---|---|---|---|---|
| 1 | Plan the skip of an existing tag | This record | `plan/existing-tag` | `.agents/memory/tasks/existing-tag.md` | #9 |
| 2 | Skip a tag and a release that exist | Tag and publish workflows | `fix/existing-tag` | `.github/workflows/`, `README.md` | #10 |
| 3 | Release 0.2.1 | Release notes, close the record. Patch: a run that failed now passes | `release/0.2.1` | `wiki/logs/0/2/1/CHANGELOG.md` | #11 |

## Progress

### Task 1 — plan/existing-tag

- Landed: this record, written before the work.
- Left: every other task.

### Task 2 — fix/existing-tag

- Landed: `tag.yml` and `publish.yml` skip what exists. Both steps were run by themselves with and without it.
- Left: nothing.

### Task 3 — release/0.2.1

- Landed: the release notes, the PR column above, and this closing entry.
- Left: nothing.
