# Test universes for a game

**Status:** done

## Goal

A game can try a release with player data of its own before its players get it.

## Objective

- A game with a file `{universe_name}-test.json` gets a release only in that test universe.
- One button brings a released version to the games.
- A game without that file gets releases as before.

## Decisions

- **The end of the file name,** as the owner proposed: `-test` needs no new field. A field for test ids in the same file would mix two universes in one list.
- **A run by hand on a tag** brings a version to the games. It needs no change in the packages, and a tag is always a released version. A field to choose in the form would need a change in every package.
- **A test file holds its game back even without ids.** A file that waits for its ids must not let a release through by surprise.
- **The universe files come from the default branch** in a run on a tag, because a game can be added after the release.

## Tasks

| # | Title | Scope | Branch | Files / areas | PR |
|---|---|---|---|---|---|
| 1 | Plan the test universes for a game | This record | `plan/test-universe` | `.agents/memory/tasks/test-universe.md` | #19 |
| 2 | Send a release to the test universe of a game first | Which places a release and a run on a tag go to | `feat/test-universe` | `deploy/`, `.github/workflows/deploy.yml`, `README.md` | #20 |
| 3 | Release 0.5.0 | Release notes, close the record. Minor: a new file name with a meaning | `release/0.5.0` | `wiki/logs/0/5/0/CHANGELOG.md` | #21 |

## Progress

### Task 1 — plan/test-universe

- Landed: this record, written before the work.
- Left: every other task.

### Task 2 — feat/test-universe

- Landed: `-test` files, the kind `games`, and runs on a tag.
- Left: a run on a real game: there is no file with ids yet.

### Task 3 — release/0.5.0

- Landed: the release notes, the PR column above, and this closing entry.
- Left: nothing.
