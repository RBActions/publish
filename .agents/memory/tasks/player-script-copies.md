# Copies of player scripts

**Status:** done

## Goal

A place takes a package however often one went there before.

## Objective

- The shared test place takes packages again. Since 2026-12-23 15:09 UTC every save there failed with "Form data is null".
- A place no longer grows with every run.
- Nothing of the game itself is removed.

## Decisions

- **The cause is the size.** Each run of a script in a place adds the player scripts of Roblox to its copy, and the save keeps them. Others measured 150 KB for each save, and a script can save 8 MB at most. The shared place had over fifty saves in a day.
- **Remove only what no game uses.** A `PlayerModule` directly in `StarterPlayer` is never read. Of `RbxCharacterSounds` the first one stays, because a game may have its own.
- **Not chosen: go back to an old version of the place.** It would fill up again.
- **The failure names what is most often in the place,** so the next cause is visible without opening Studio.

## Tasks

| # | Title | Scope | Branch | Files / areas | PR |
|---|---|---|---|---|---|
| 1 | Plan the copies of player scripts | This record | `plan/player-script-copies` | `.agents/memory/tasks/player-script-copies.md` | #22 |
| 2 | Keep places small enough to save | Remove the copies that each run adds, and say why a save fails | `fix/script-copies` | `deploy/`, `README.md`, `AGENTS.md` | #23 |
| 3 | Release 0.5.1 | Release notes, close the record. Patch: a fix | `release/0.5.1` | `wiki/logs/0/5/1/CHANGELOG.md` | #24 |

## Progress

### Task 1 — plan/player-script-copies

- Landed: this record, written before the work.
- Left: every other task.

### Task 2 — fix/script-copies

- Landed: removal of the copies, and a clear message.
- Left: a run on the shared test place, after the merge.

### Task 3 — release/0.5.1

- Landed: the release notes, the PR column above, and this closing entry.
- Left: nothing.
