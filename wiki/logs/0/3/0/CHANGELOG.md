# 0.3.0

Each repository sets the Roblox group of its package, without a commit.

## Added

- `publish.yml` takes `group-id`. Add `group-id: ${{ vars.ROBLOX_GROUP_ID }}` under `with` in the package.

## Removed

- `roblox.groupId` in `package.json`. Use the variable `ROBLOX_GROUP_ID` of the repository.
