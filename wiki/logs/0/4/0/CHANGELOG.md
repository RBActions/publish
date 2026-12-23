# 0.4.0

A merged package goes to its places in Roblox.

## Added

- `deploy.yml` puts the package in places after a merge. A `release/` branch goes to the places in
  `.github/universe/`, any other merge to the test places. The rest of a place stays as it is.
- `check.yml` stops a pull request with a universe file that can't be used.

## To do in every package

- Add `.github/workflows/deploy.yml`, as the readme shows.
