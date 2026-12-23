# Deploy into places

**Status:** done

## Goal

A merged package reaches the places that use it, without anyone opening Studio.

## Objective

- A merged `release/` branch goes to the places that the package lists. Any other merge goes to the test places.
- The rest of a place stays as it is.
- Without ids nothing happens, and nothing fails.

## Decisions

- **How to change a place:** a script that Roblox runs inside the place replaces one object and saves. Uploading a place file would replace the whole place, with everything that was built in it.
- **Where the places are listed:** one file per universe in `.github/universe/`, as the owner asked, because the name of the file says which game it is. The test ids are secrets, since they differ per package and are not part of it.
- **Two packages at once:** each version of a place can be saved over once. A task that comes too late starts again from the new version. Without this the slower one would undo the faster one.
- **The file travels inside the script,** as text. The packages are far below the limit of 4 MB, and it saves an upload with its own limit of five per minute.
- **A failed save** can be in the log only, so the script reads the log while it saves.
- **Checking it:** a small server that answers like Roblox, and the script in a simulated engine. A real place needs a key, which only the owner has.

## Tasks

| # | Title | Scope | Branch | Files / areas | PR |
|---|---|---|---|---|---|
| 1 | Plan the deploy into places | This record | `plan/place-deploy` | `.agents/memory/tasks/place-deploy.md` | #15 |
| 2 | Read the places of a package from files | The files in `.github/universe/` and their check on every pull request | `feat/universe-files` | `deploy/universes.py`, `deploy/check/`, `check.yml` | #16 |
| 3 | Put a merged package in its places | The script that runs in a place, what starts it, and the workflow | `feat/place-deploy` | `deploy/`, `.github/workflows/deploy.yml` | #17 |
| 4 | Release 0.4.0 | Release notes, close the record. Minor: a new shared workflow | `release/0.4.0` | `wiki/logs/0/4/0/CHANGELOG.md` | #18 |

## Progress

### Task 1 — plan/place-deploy

- Landed: this record, written before the work.
- Left: every other task.

### Task 2 — feat/universe-files

- Landed: the reader with its tests, and the check in `check.yml`, which packages without such files skip.
- Left: nothing.

### Task 3 — feat/place-deploy

- Landed: `install.luau`, `deploy.py` with its tests, the action, and the shared workflow. The script ran in a simulated engine: new, replace, too late, a failed save.
- Left: a first run in a real place, which needs the key of the owner.

### Task 4 — release/0.4.0

- Landed: the release notes, the PR column above, and this closing entry.
- Left: nothing.
