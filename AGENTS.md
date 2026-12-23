# Publish — Agent Guide

This file covers this repository only.

## What this repository is

The shared GitHub Actions steps that check a Roblox package, put it in places, upload it to Roblox and tag its version.
[`README.md`](README.md) says how a package uses them.

## Layout

| Path | Its one job |
|---|---|
| `.github/workflows/check.yml` | Shared: checks a pull request |
| `.github/workflows/tag.yml` | Shared: tags a merged release and starts the publishing |
| `.github/workflows/publish.yml` | Shared: creates the GitHub release with the file, then uploads to Roblox |
| `.github/workflows/deploy.yml` | Shared: puts a merged package in its places |
| `.github/workflows/test.yml` | Runs the tests of this repository |
| `build/action.yml` | Installs the pinned tools and builds `{name}.rbxm` |
| `upload/action.yml` | Makes `upload.py` a step |
| `upload/upload.py` | Sends one file to Roblox Open Cloud and waits for the result |
| `deploy/universes.py` | Reads and checks the universe files of a package |
| `deploy/check/action.yml` | Makes that check a step |
| `deploy/action.yml` | Makes `deploy.py` a step |
| `deploy/deploy.py` | Runs `install.luau` in every place and waits for the result |
| `deploy/install.luau` | Runs inside a place: replaces the package and saves the place |
| `tests/` | Tests, run with `python3 -m unittest discover tests` |
| `wiki/logs/` | Release notes, one folder per version |
| `.agents/memory/tasks/` | Task records |

## Rules

* **This repository is public.** Never write a key, package code or the name of a private place in it.
* **`master` is live.** Every package runs the workflows from `master`, so a merged change reaches all of them at
  once. A change to `package.json` fields, the secret or the variable needs a change in every package.
* **Only the steps that call Roblox get the key.** The job that runs downloaded tools never sees it.
* **No ids here.** Which places a package goes to is in the private repository of the package, or in its secrets.
* **A place is more than its packages.** Change only the object of the package, and never upload a whole place. The one
  exception is in `install.luau`: the copies of the player scripts of Roblox that its own run adds.
* **The published files can be made again.** `publish.yml` may run many times for one tag and does only what is missing.
* **A workflow does not start another one by pushing a tag.** GitHub blocks that, so `tag.yml` starts `publish.yml` by
  name. Keep that file name in the packages.
* **Never create a package twice.** A new version without `roblox.assetId` must stop. An upload is not sent again
  by itself, because Roblox may have accepted the first one.
* **No third-party actions.** Use the ones GitHub makes, or a step here.
* **Tests use no network.** They run against a local server.
