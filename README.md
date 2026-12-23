# publish

GitHub Actions steps that publish the RB packages to Roblox. Every package repository uses the same ones.

This repository is public because GitHub shares a private workflow only inside its own organization, and the
packages are in several. Keep keys and package code out of it.

## What it does

| When | What happens |
|---|---|
| Pull request | Checks the formatting with StyLua and builds the package with Rojo |
| Push to the default branch | The same checks. If the version in `package.json` changed, uploads the package to Roblox and creates the tag `v{version}` |
| **Run workflow** on the Actions page | Uploads the current version if it has no tag yet. Use it when an upload failed |

The upload does not put the package on the Creator Store. It appears among the packages of the group that owns it.

## Use it in a package

1. Add `.github/workflows/ci.yml`:

   ```yaml
   name: CI

   on:
     pull_request:
     push:
       branches: [master]
     workflow_dispatch:

   jobs:
     package:
       uses: RBActions/publish/.github/workflows/package.yml@master
       permissions:
         contents: write
       secrets:
         ROBLOX_API_KEY: ${{ secrets.ROBLOX_API_KEY }}
   ```

2. Add `package.json`:

   ```json
   {
     "name": "Membership",
     "version": "0.3.0",
     "description": "What the package does, shown on Roblox",
     "roblox": {
       "groupId": "The Roblox group that owns the package"
     }
   }
   ```

3. Pin the tools in `aftman.toml`:

   ```toml
   [tools]
   rojo = "rojo-rbx/rojo@7.8.0"
   stylua = "JohnnyMorganz/StyLua@2.7.0"
   ```

4. Make `default.project.json` build one object.
5. Add the repository secret `ROBLOX_API_KEY`: an Open Cloud key with `asset:read` and `asset:write` for the group.
   [`RBEngine/tools`](https://github.com/RBEngine/tools) can set it in every repository.
6. After the first upload, copy the asset id from the run's summary to `roblox.assetId` in `package.json`. The next
   version stops with an error until it is there, because it would become a second package.

Roblox can't move a package to another owner, so check `groupId` before the first upload.

## Tests

```sh
python3 -m unittest discover tests
```
