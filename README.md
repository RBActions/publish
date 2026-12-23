# publish

GitHub Actions steps that publish the RB packages to Roblox. Every package repository uses the same ones.

This repository is public because GitHub shares a private workflow only inside its own organization, and the
packages are in several. Keep keys and package code out of it.

## What it does

| Shared workflow | When | What happens |
|---|---|---|
| `check.yml` | Pull request, push to the default branch | Builds the package with Rojo and checks the formatting with StyLua and the files in `.github/universe/` |
| `tag.yml` | A pull request from a `release/` branch is merged | Creates the tag `v{version}`, unless it exists, and starts `publish.yml` |
| `publish.yml` | Started by `tag.yml`, or by hand for a tag | Creates a GitHub release with the built file, such as `AuraMarket.rbxm`, then uploads it to Roblox. Skips what exists |

The upload to Roblox waits until the repository has the variable `ROBLOX_GROUP_ID`. Until then a release has only the file.
The upload does not put the package on the Creator Store. It appears among the packages of the group that owns it.

## Use it in a package

1. Add three files to `.github/workflows/`.

   `check.yml`:

   ```yaml
   name: Check

   on:
     pull_request:
     push:
       branches: [master]

   jobs:
     check:
       uses: RBActions/publish/.github/workflows/check.yml@master
       permissions:
         contents: read
   ```

   `tag.yml`:

   ```yaml
   name: Tag

   on:
     pull_request:
       types: [closed]

   jobs:
     tag:
       uses: RBActions/publish/.github/workflows/tag.yml@master
       permissions:
         actions: write
         contents: write
   ```

   `publish.yml`:

   ```yaml
   name: Publish

   on:
     workflow_dispatch:
       inputs:
         tag:
           description: The tag to publish, such as v1.2.0
           required: true

   jobs:
     publish:
       uses: RBActions/publish/.github/workflows/publish.yml@master
       permissions:
         contents: write
       with:
         tag: ${{ inputs.tag }}
         group-id: ${{ vars.ROBLOX_GROUP_ID }}
       secrets:
         ROBLOX_API_KEY: ${{ secrets.ROBLOX_API_KEY }}
   ```

2. Add `package.json`:

   ```json
   {
     "version": "0.3.0",
     "description": "What the package does, shown on Roblox"
   }
   ```

3. Pin the tools in `aftman.toml`:

   ```toml
   [tools]
   rojo = "rojo-rbx/rojo@7.8.0"
   stylua = "JohnnyMorganz/StyLua@2.7.0"
   ```

4. Make `default.project.json` build one object. Its `name` is the name of the file and of the Roblox package.
5. Write the release notes of each version in `wiki/logs/{major}/{minor}/{patch}/CHANGELOG.md`.

## Say in which places a package goes

Each game is one file, `.github/universe/{universe_name}.json`, in the repository of the package:

```json
{
  "universe-id": "1234567890",
  "place-id": ["2345678901", "3456789012"]
}
```

The file name is only for people. An empty id is skipped, so a file can wait for its ids.

## Upload to Roblox

1. Add the repository secret `ROBLOX_API_KEY`: an Open Cloud key with `asset:read` and `asset:write` for the group.
2. Add the repository variable `ROBLOX_GROUP_ID`: the number of the group that will own the package. Roblox can't move
   a package to another owner, so check it first.

   [`RBEngine/tools`](https://github.com/RBEngine/tools) sets both in every repository, with the same group. For a
   package of another group, change the variable in that repository, under **Settings** > **Secrets and variables** >
   **Actions** > **Variables**.

3. On the Actions page, run **Publish** for the newest tag. It uploads only what is not on Roblox yet.
4. Copy the asset id from the run's summary to `package.json`. The next version stops with an error until it is there,
   because it would become a second package.

   ```json
   "roblox": { "assetId": "1234567890" }
   ```

## Tests

```sh
python3 -m unittest discover tests
```
