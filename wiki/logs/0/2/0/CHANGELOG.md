# 0.2.0

A merged release of a package gets a tag and a GitHub release with its `.rbxm` file.

## Added

- `check.yml`, `tag.yml` and `publish.yml`, one shared workflow for each job.
- `build/`: the step that builds `{Name}.rbxm`.

## Changed

- The upload to Roblox waits until `package.json` has `roblox.groupId`, and can run later for the same tag.
- The name of the package comes from `default.project.json`. `package.json` no longer has it.

## Removed

- `package.yml`.
