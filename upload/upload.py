"""Uploads a .rbxm file as the Roblox package that package.json describes.

Usage: ROBLOX_API_KEY=... ROBLOX_GROUP_ID=... python upload.py package.json Membership.rbxm

With roblox.assetId it adds a version to that package. Without it, it creates a package for the group in
ROBLOX_GROUP_ID, named like the file.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "https://apis.roblox.com/assets/v1"
POLL_SECONDS = 3
POLLS = 60


class UploadError(Exception):
    pass


def describe(package, name, group_id):
    """Return the HTTP method, the path and the request that upload this package."""
    asset_id = package.get("roblox", {}).get("assetId")
    if asset_id:
        asset_id = str(asset_id)
        return "PATCH", f"/assets/{asset_id}", {"assetType": "Model", "assetId": asset_id}
    if not group_id.isdigit():
        raise UploadError("Set the variable ROBLOX_GROUP_ID of this repository to the number of the Roblox group.")
    return "POST", "/assets", {
        "assetType": "Model",
        "displayName": name,
        "description": package["description"],
        "creationContext": {"creator": {"groupId": group_id}},
    }


def encode_form(request, file_name, model):
    """Return the content type and body of a form with the request and the file."""
    boundary = uuid.uuid4().hex
    body = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="request"\r\n\r\n{json.dumps(request)}\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="fileContent"; filename="{file_name}"\r\n'
        "Content-Type: model/x-rbxm\r\n\r\n"
    ).encode()
    return f"multipart/form-data; boundary={boundary}", body + model + f"\r\n--{boundary}--\r\n".encode()


def call(method, path, key, content_type=None, body=None):
    headers = {"x-api-key": key}
    if content_type:
        headers["Content-Type"] = content_type
    request = urllib.request.Request(API + path, body, headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise UploadError(f"Roblox answered HTTP {error.code}: {error.read().decode(errors='replace')}") from error


def wait_for(operation, key):
    """Return the asset once Roblox has finished with it."""
    path = "/" + (operation.get("path") or f"operations/{operation['operationId']}")
    for _ in range(POLLS):
        if operation.get("done"):
            if "response" not in operation:
                raise UploadError(f"Roblox refused the package: {json.dumps(operation.get('error', operation))}")
            return operation["response"]
        time.sleep(POLL_SECONDS)
        try:
            operation = call("GET", path, key)
        except (OSError, UploadError) as error:
            print(f"Could not read the state of the upload, trying again: {error}")
    raise UploadError(f"Roblox did not finish in time ({path}). Look for the package on Roblox before a new try.")


def report(name, asset, is_new):
    asset_id = asset["assetId"]
    revision = asset.get("revisionId", "?")
    lines = [f"{name} is Roblox asset {asset_id}, revision {revision}."]
    if is_new:
        lines.append(f'Add `"assetId": "{asset_id}"` to `roblox` in `package.json` before the next version.')
    print("\n".join(lines))
    for variable, text in (("GITHUB_STEP_SUMMARY", "\n\n".join(lines)), ("GITHUB_OUTPUT", f"asset-id={asset_id}")):
        if os.environ.get(variable):
            with open(os.environ[variable], "a") as file:
                file.write(text + "\n")


def main(package_path, model_path):
    key = os.environ.get("ROBLOX_API_KEY", "").strip()
    if not key:
        raise UploadError("The secret ROBLOX_API_KEY is not set in this repository.")
    with open(package_path) as file:
        package = json.load(file)
    model = Path(model_path)

    method, path, request = describe(package, model.stem, os.environ.get("ROBLOX_GROUP_ID", "").strip())
    operation = call(method, path, key, *encode_form(request, model.name, model.read_bytes()))
    report(model.stem, wait_for(operation, key), is_new=method == "POST")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, UploadError) as error:
        sys.exit(f"::error::{error}")
