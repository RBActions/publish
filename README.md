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
| `deploy.yml` | Any merged pull request, or by hand | Puts the package in [its places](#put-a-package-in-its-places) |

The upload to Roblox waits until the repository has the variable `ROBLOX_GROUP_ID`. Until then a release has only the file.
The upload does not put the package on the Creator Store. It appears among the packages of the group that owns it.

## Use it in a package

1. Add four files to `.github/workflows/`.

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

   `deploy.yml`:

   ```yaml
   name: Deploy

   on:
     pull_request:
       types: [closed]
     workflow_dispatch:

   jobs:
     deploy:
       uses: RBActions/publish/.github/workflows/deploy.yml@master
       permissions:
         contents: read
       secrets:
         ROBLOX_API_KEY: ${{ secrets.ROBLOX_API_KEY }}
         UNIVERSE_TEST_ID: ${{ secrets.UNIVERSE_TEST_ID }}
         PLACE_TEST_ID: ${{ secrets.PLACE_TEST_ID }}
         PLACE_TEST_GLOBAL_ID: ${{ secrets.PLACE_TEST_GLOBAL_ID }}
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

The file name is only for people, except `-test` at its end: see below. An empty id is skipped, so a file can wait for its ids.

## Put a package in its places

| What happened | Where the package goes |
|---|---|
| A `release/` branch was merged | Every game in `.github/universe/`. A game with a test universe gets it only there |
| **Run workflow** on a tag, such as `v0.3.0` | Every game, without the test universes |
| Any other merge, or **Run workflow** on a branch | The test places from the secrets |

A game is `{universe_name}.json`, and its test universe is `{universe_name}-test.json` beside it, with the same fields.
A test universe has player data of its own, so try the update from the old version there. Then bring it to the game:

1. Open **Actions** > **Deploy** in the repository of the package and choose **Run workflow**.
2. Under **Use workflow from**, choose **Tags** and the version.
3. Press **Run workflow**. An older version works the same way, to go back.

The object in `ServerScriptService` with the name of the package is replaced, or added. Nothing else in the place
changes, except that extra copies of the player scripts of Roblox go, which each run would add again. The place is then saved and published, so new servers run the new version. Servers that are already running
keep the old one until they restart.

Set this up once:

1. Give the key in `ROBLOX_API_KEY` the permission **luau-execution-sessions** with **write**, for every universe
   that gets packages. The key must belong to a person, not to a group.
2. Turn on **Allow place to be updated using Save Place API** in the settings of every place.
3. Add the repository secrets for the test places. [`RBEngine/tools`](https://github.com/RBEngine/tools) sets them
   in every repository.

   | Secret | Value |
   |---|---|
   | `UNIVERSE_TEST_ID` | The universe of the test places. Without it, a merge that is no release changes no place |
   | `PLACE_TEST_ID` | The test place of this package, or several with commas between them |
   | `PLACE_TEST_GLOBAL_ID` | Optional. A test place that every package goes to |

Good to know:

* It starts from the newest saved version of the place and publishes the result. Changes that someone saved in Studio
  without publishing go live with it.
* Roblox refuses to save while someone edits the place with Team Create. Close Studio and run the job again.
* A script can save a place of up to 8 MB. A bigger one fails with "Form data is null", and the message names what is
  in the place most often.
* Two packages can go to one place at the same time. The second one waits and starts from the new version.
* A place that failed does not stop the others. **Re-run jobs** on the Actions page tries again.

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
