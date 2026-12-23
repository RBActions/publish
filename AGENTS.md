# Publish — Agent Guide

This file covers this repository only.

## What this repository is

The shared GitHub Actions steps that check a Roblox package, upload it to Roblox and tag its version.
[`README.md`](README.md) says how a package uses them.

## Layout

| Path | Its one job |
|---|---|
| `.github/workflows/package.yml` | The steps a package repository calls: check, build, decide, upload, tag |
| `.github/workflows/test.yml` | Runs the tests of this repository |
| `upload/action.yml` | Makes `upload.py` a step |
| `upload/upload.py` | Sends one file to Roblox Open Cloud and waits for the result |
| `tests/` | Tests, run with `python3 -m unittest discover tests` |
| `wiki/logs/` | Release notes, one folder per version |
| `.agents/memory/tasks/` | Task records |

## Rules

* **This repository is public.** Never write a key, package code or the name of a private place in it.
* **`master` is live.** Every package runs the workflow from `master`, so a merged change reaches all of them at
  once. A change to `package.json` fields or to the secret needs a change in every package.
* **Only the `upload` job gets the key.** The job that runs downloaded tools never sees it.
* **Never create a package twice.** A new version without `roblox.assetId` must stop. An upload is not sent again
  by itself, because Roblox may have accepted the first one.
* **No third-party actions.** Use the ones GitHub makes, or a step here.
* **Tests use no network.** They run against a local server.
